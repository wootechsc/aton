"""Core domain contracts for ATON Autonomous Intelligence OS."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ContextType(str, Enum):
    PESSOAL = "pessoal"
    EMPRESARIAL = "empresarial"
    AMBIENTAL = "ambiental"


class Modality(str, Enum):
    TEXT = "text"
    VOICE = "voice"
    IMAGE = "image"
    DOCUMENT = "document"
    EVENT = "event"


class RiskLevel(str, Enum):
    L0 = "L0"  # Leitura não sensível
    L1 = "L1"  # Ação reversível pré-autorizada
    L2 = "L2"  # Impacto moderado / aprovação quando requerido
    L3 = "L3"  # Financeiro, acesso físico, dado sensível, deploy prod (MFA)
    L4 = "L4"  # Ilegal, perigoso ou decisão profissional reservada (bloquear)


class RunState(str, Enum):
    RECEIVED = "RECEIVED"
    PLANNED = "PLANNED"
    POLICY_CHECK = "POLICY_CHECK"
    WAIT_APPROVAL = "WAIT_APPROVAL"
    READY = "READY"
    RUNNING = "RUNNING"
    VERIFYING = "VERIFYING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"
    CANCELED = "CANCELED"
    COMPENSATED = "COMPENSATED"


@dataclass(frozen=True)
class Command:
    tenant_id: str
    workspace_id: str
    actor_id: str
    session_id: str
    intent: str
    modality: Modality = Modality.TEXT
    context_type: ContextType = ContextType.EMPRESARIAL
    parameters: dict[str, Any] = field(default_factory=dict)
    policy_version: str = "1.0.0"
    idempotency_key: str = field(default_factory=lambda: str(uuid4()))
    command_id: str = field(default_factory=lambda: str(uuid4()))
    trace_id: str = field(default_factory=lambda: str(uuid4()))
    created_at_utc: str = field(default_factory=utc_now_iso)


@dataclass
class AgentSpec:
    agent_id: str
    tenant_id: str
    role: str
    goal: str
    tools_allowlist: list[str]
    data_scope: str
    model_policy: str
    budget_brl: float
    timeout_s: int
    escalation_to: str
    supervisor_id: str
    version: str = "1.0.0"


@dataclass
class Task:
    run_id: str
    objective: str
    acceptance: str
    tenant_id: str
    task_id: str = field(default_factory=lambda: str(uuid4()))
    parent_id: str | None = None
    dependencies: list[str] = field(default_factory=list)
    input_refs: list[str] = field(default_factory=list)
    output_refs: list[str] = field(default_factory=list)
    evidence_refs: list[str] = field(default_factory=list)
    status: RunState = RunState.RECEIVED
    max_attempts: int = 3
    attempts: int = 0
    deadline_utc: str | None = None
    cost_limit_brl: float = 1.0
    cost_used_brl: float = 0.0
    risk_level: RiskLevel = RiskLevel.L0
    assigned_agent_id: str | None = None


@dataclass(frozen=True)
class EventEnvelope:
    event_type: str
    tenant_id: str
    correlation_id: str
    payload_ref: dict[str, Any]
    event_id: str = field(default_factory=lambda: str(uuid4()))
    version: str = "1.0.0"
    occurred_at_utc: str = field(default_factory=utc_now_iso)


@dataclass(frozen=True)
class AgentReturnContract:
    ticket: str
    status: str
    files: list[str]
    commit: str
    tests_run: list[str]
    exit_codes: dict[str, int]
    evidence_links: list[str]
    limitations: list[str]
    risk: RiskLevel
    next_step: str
    tokens: int
    cost_brl: float

    @property
    def is_verified_success(self) -> bool:
        """Falha de teste = não concluído. Texto não é prova."""
        if self.status != RunState.SUCCEEDED.value:
            return False
        if not self.evidence_links:
            return False
        return all(code == 0 for code in self.exit_codes.values())
