"""Unit tests for ATON Autonomous Intelligence OS core modules."""

import pytest

from aton.academy.rules import GovernedRule, RuleStatus
from aton.audit.ledger import AuditLedger
from aton.billing.saas import QuotaStatus
from aton.core.models import RiskLevel, RunState
from aton.core.state_machine import InvalidStateTransition, transition_state
from aton.identity.auth import AccessDeniedError, ActorContext, Role, enforce_tenant_access
from aton.integrations.freellm import FreeLLMRouter, QuotaExhaustedError
from aton.policy.engine import PolicyEngine
from aton.proactive.scheduler import ProactiveScheduler
from aton.voice.pipeline import parse_ptbr_command
from aton.workforce.engine import AutonomyMetrics, total_dev_agents
from bridge.device_registry import DeviceRecord


def test_total_dev_agents_is_exactly_74() -> None:
    assert total_dev_agents() == 74


def test_state_machine_requires_evidence_and_supervisor() -> None:
    with pytest.raises(InvalidStateTransition):
        transition_state(RunState.VERIFYING, RunState.SUCCEEDED, has_evidence=True, supervisor_verified=False)
    assert transition_state(
        RunState.VERIFYING, RunState.SUCCEEDED, has_evidence=True, supervisor_verified=True
    ) == RunState.SUCCEEDED


def test_policy_blocks_l4_and_self_approval() -> None:
    pe = PolicyEngine()
    assert not pe.evaluate(tenant_id="t1", actor_id="a1", risk_level=RiskLevel.L4).allowed
    self_app = pe.evaluate(tenant_id="t1", actor_id="a1", risk_level=RiskLevel.L2, approver_id="a1")
    assert not self_app.allowed
    l3_ok = pe.evaluate(tenant_id="t1", actor_id="a1", risk_level=RiskLevel.L3, approver_id="boss", mfa_verified=True)
    assert l3_ok.allowed


def test_audit_ledger_hash_chain_and_redaction() -> None:
    ledger = AuditLedger()
    e1 = ledger.append("t1", "u1", "login", {"password": "secret-value"})
    ledger.append("t1", "u1", "command", {"intent": "status"})
    assert e1.details["password"] == "[REDACTED]"
    assert ledger.verify_integrity() is True


def test_cross_tenant_access_denied() -> None:
    actor = ActorContext(actor_id="u1", tenant_id="t1", workspace_id="w1", role=Role.ADMIN_TENANT)
    with pytest.raises(AccessDeniedError):
        enforce_tenant_access(actor, "t2")


def test_academy_rule_simulation_4999_5000_5001() -> None:
    rule = GovernedRule(
        tenant_id="t1",
        title="Orçamento > 5000",
        instruction_pt_br="Orçamentos acima de R$ 5.000 precisam do financeiro.",
        condition_field="valor",
        operator=">",
        threshold=5000.0,
        action="solicitar_revisao_financeiro",
        taught_by="owner",
    )
    res = rule.simulate([4999.0, 5000.0, 5001.0])
    assert [r["triggered"] for r in res] == [False, False, True]
    rule.approve_and_publish("owner")
    assert rule.status == RuleStatus.PUBLISHED
    rule.rollback()
    assert rule.status == RuleStatus.ROLLED_BACK


def test_freellm_pauses_when_unavailable_or_sensitive() -> None:
    router = FreeLLMRouter(available=False, quota_tokens=0)
    with pytest.raises(QuotaExhaustedError):
        router.reserve_and_record(provider="freellm", model="m1", tokens=100)
    with pytest.raises(PermissionError):
        router.reserve_and_record(
            provider="cloud", model="m1", tokens=10, is_sensitive_health_or_biometric=True
        )


def test_autonomy_metrics_gate() -> None:
    m = AutonomyMetrics(250, 200, 190, 0, 0)
    assert m.autonomy_pct == 95.0
    assert m.coverage_pct == 80.0
    assert m.meets_pilot_gate is True


def test_voice_compound_command_and_device_bounds() -> None:
    intent = parse_ptbr_command("Aton, escritório a 23 graus e minha playlist")
    assert intent.intent == "compound.climate_and_music"
    dev = DeviceRecord("d1", "t1", "s1", "office", "climate", "climate.office", online=False)
    ok, _ = dev.validate_climate_setpoint(23.0)
    assert ok is False
    dev.online = True
    assert dev.validate_climate_setpoint(23.0)[0] is True
    assert dev.validate_climate_setpoint(40.0)[0] is False


def test_quota_alerts_and_proactive_quiet_hours() -> None:
    assert QuotaStatus(50, 100).alert_level == 50
    assert QuotaStatus(85, 100).alert_level == 80
    assert QuotaStatus(100, 100).alert_level == 100
    sched = ProactiveScheduler()
    assert sched.can_trigger(dedup_key="k1", local_hour=23)[0] is False
    assert sched.can_trigger(dedup_key="k1", local_hour=10)[0] is True
    assert sched.can_trigger(dedup_key="k1", local_hour=10)[0] is False
