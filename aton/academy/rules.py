"""ATON Academy — 4-level governed learning with rule simulation & rollback."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4


class RuleStatus(str, Enum):
    DRAFT = "draft"
    SIMULATED = "simulated"
    APPROVED = "approved"
    PUBLISHED = "published"
    ROLLED_BACK = "rolled_back"


@dataclass
class GovernedRule:
    tenant_id: str
    title: str
    instruction_pt_br: str
    condition_field: str
    operator: str  # ">", ">=", "<", "<="
    threshold: float
    action: str
    taught_by: str
    rule_id: str = field(default_factory=lambda: str(uuid4()))
    version: int = 1
    status: RuleStatus = RuleStatus.DRAFT
    approved_by: str | None = None

    def matches(self, value: float) -> bool:
        if self.operator == ">":
            return value > self.threshold
        if self.operator == ">=":
            return value >= self.threshold
        if self.operator == "<":
            return value < self.threshold
        if self.operator == "<=":
            return value <= self.threshold
        raise ValueError(f"Operador não suportado: {self.operator}")

    def simulate(self, test_values: list[float]) -> list[dict[str, object]]:
        results = [
            {
                "value": v,
                "triggered": self.matches(v),
                "action": self.action if self.matches(v) else "seguir_fluxo_padrao",
            }
            for v in test_values
        ]
        if self.status == RuleStatus.DRAFT:
            self.status = RuleStatus.SIMULATED
        return results

    def approve_and_publish(self, approver_id: str) -> None:
        if self.status != RuleStatus.SIMULATED:
            raise ValueError("Regra deve ser simulada antes de aprovar.")
        if not approver_id:
            raise ValueError("Aprovador obrigatório.")
        self.approved_by = approver_id
        self.status = RuleStatus.PUBLISHED

    def rollback(self) -> None:
        self.status = RuleStatus.ROLLED_BACK
