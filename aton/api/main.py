"""ATON Autonomous Intelligence OS — FastAPI Gateway (/api/v1)."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from aton.academy.rules import GovernedRule
from aton.audit.ledger import AuditLedger
from aton.billing.saas import PlanTier
from aton.core.models import RiskLevel
from aton.policy.engine import PolicyEngine
from aton.voice.pipeline import parse_ptbr_command
from aton.workforce.engine import DEV_SQUADS_74, VERTICAL_TEMPLATES, total_dev_agents

app = FastAPI(
    title="ATON Autonomous Intelligence OS",
    version="1.0.0",
    description="Plataforma original WooTech sobre OpenJarvis — voz PT-BR, equipes digitais, IoT e governança.",
)

policy_engine = PolicyEngine()
audit_ledger = AuditLedger()
idempotency_cache: dict[tuple[str, str], dict[str, Any]] = {}


class CommandRequest(BaseModel):
    tenant_id: str = Field(..., min_length=1)
    workspace_id: str = Field(default="default")
    actor_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    modality: str = Field(default="text")
    risk_level: RiskLevel = Field(default=RiskLevel.L0)


class RuleSimulationRequest(BaseModel):
    tenant_id: str
    title: str
    instruction_pt_br: str
    threshold: float = 5000.0
    operator: str = ">"
    test_values: list[float] = Field(default_factory=lambda: [4999.0, 5000.0, 5001.0])


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "brand": "ATON powered by WooTech",
        "version": "1.0.0",
        "global_pause": policy_engine.global_pause,
        "audit_integrity": audit_ledger.verify_integrity(),
    }


@app.post("/api/v1/commands")
def submit_command(
    req: CommandRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> dict[str, Any]:
    if not idempotency_key:
        raise HTTPException(
            status_code=400,
            detail="Cabeçalho Idempotency-Key obrigatório para comandos com efeito.",
        )
    cache_key = (req.tenant_id, idempotency_key)
    if cache_key in idempotency_cache:
        return idempotency_cache[cache_key]

    decision = policy_engine.evaluate(
        tenant_id=req.tenant_id,
        actor_id=req.actor_id,
        risk_level=req.risk_level,
    )
    parsed = parse_ptbr_command(req.text)
    trace_id = str(uuid4())
    status = (
        "WAIT_APPROVAL"
        if decision.requires_approval
        else ("READY" if decision.allowed else "FAILED")
    )

    audit_ledger.append(
        tenant_id=req.tenant_id,
        actor_id=req.actor_id,
        action=f"command.{parsed.intent}",
        details={"status": status, "risk_level": req.risk_level.value, "trace_id": trace_id},
    )

    response = {
        "command_id": str(uuid4()),
        "trace_id": trace_id,
        "tenant_id": req.tenant_id,
        "workspace_id": req.workspace_id,
        "intent": parsed.intent,
        "context_type": parsed.context_type,
        "status": status,
        "policy": {
            "allowed": decision.allowed,
            "requires_approval": decision.requires_approval,
            "requires_mfa": decision.requires_mfa,
            "reason_pt_br": decision.reason_pt_br,
        },
        "response_pt_br": parsed.response_pt_br,
        "requires_readback": parsed.requires_readback,
    }
    idempotency_cache[cache_key] = response
    return response


@app.get("/api/v1/workforce/squads")
def list_dev_squads() -> dict[str, Any]:
    return {
        "orchestrator": "Gertrudes (Muse)",
        "total_agents": total_dev_agents(),
        "squads": DEV_SQUADS_74,
    }


@app.get("/api/v1/workforce/verticals")
def list_verticals() -> dict[str, Any]:
    return {"verticals": VERTICAL_TEMPLATES}


@app.post("/api/v1/academy/rules/simulate")
def simulate_rule(req: RuleSimulationRequest) -> dict[str, Any]:
    rule = GovernedRule(
        tenant_id=req.tenant_id,
        title=req.title,
        instruction_pt_br=req.instruction_pt_br,
        condition_field="valor",
        operator=req.operator,
        threshold=req.threshold,
        action="solicitar_revisao_financeiro",
        taught_by="owner",
    )
    results = rule.simulate(req.test_values)
    return {
        "rule_id": rule.rule_id,
        "status": rule.status.value,
        "results": results,
    }


@app.get("/api/v1/plans")
def list_plans() -> dict[str, Any]:
    return {"plans": [p.value for p in PlanTier]}


@app.post("/api/v1/policy/pause")
def toggle_global_pause(paused: bool = True) -> dict[str, Any]:
    policy_engine.pause_global(paused)
    audit_ledger.append("platform", "admin", "policy.global_pause", {"paused": paused})
    return {"global_pause": policy_engine.global_pause}
