"""Deterministic L0-L4 Policy Engine (OPA-ready contract)."""

from __future__ import annotations

from dataclasses import dataclass

from aton.core.models import RiskLevel

RISK_ORDER: dict[RiskLevel, int] = {
    RiskLevel.L0: 0,
    RiskLevel.L1: 1,
    RiskLevel.L2: 2,
    RiskLevel.L3: 3,
    RiskLevel.L4: 4,
}


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    requires_approval: bool
    requires_mfa: bool
    risk_level: RiskLevel
    reason_pt_br: str


class PolicyEngine:
    """Deterministic policy evaluator. Most restrictive rule always wins."""

    def __init__(self) -> None:
        self.global_pause: bool = False
        self.paused_tenants: set[str] = set()
        self.paused_agents: set[str] = set()

    def pause_global(self, paused: bool = True) -> None:
        self.global_pause = paused

    def evaluate(
        self,
        *,
        tenant_id: str,
        actor_id: str,
        risk_level: RiskLevel,
        agent_id: str | None = None,
        approver_id: str | None = None,
        mfa_verified: bool = False,
        budget_ok: bool = True,
    ) -> PolicyDecision:
        if self.global_pause:
            return PolicyDecision(
                False, False, False, risk_level,
                "Sistema em pausa global (kill switch ativo)."
            )
        if tenant_id in self.paused_tenants:
            return PolicyDecision(
                False, False, False, risk_level,
                f"Tenant '{tenant_id}' está pausado por segurança."
            )
        if agent_id and agent_id in self.paused_agents:
            return PolicyDecision(
                False, False, False, risk_level,
                f"Agente '{agent_id}' está pausado."
            )
        if not budget_ok:
            return PolicyDecision(
                False, False, False, risk_level,
                "Orçamento/quota esgotado. Execução pausada."
            )

        # Autoaprovação é sempre proibida
        if approver_id and approver_id == actor_id:
            return PolicyDecision(
                False, True, True, risk_level,
                "Autoaprovação proibida pela política ATON."
            )

        if risk_level == RiskLevel.L4:
            return PolicyDecision(
                False, False, False, risk_level,
                "Ação L4 bloqueada: ilegal, perigosa ou decisão profissional reservada."
            )
        if risk_level == RiskLevel.L3:
            if approver_id and mfa_verified:
                return PolicyDecision(
                    True, False, True, risk_level,
                    "Ação L3 autorizada com aprovação específica e MFA."
                )
            return PolicyDecision(
                False, True, True, risk_level,
                "Ação L3 requer aprovação humana específica + MFA e janela curta."
            )
        if risk_level == RiskLevel.L2:
            if approver_id:
                return PolicyDecision(
                    True, False, False, risk_level,
                    "Ação L2 autorizada com aprovação."
                )
            return PolicyDecision(
                False, True, False, risk_level,
                "Ação L2 de impacto moderado requer aprovação."
            )
        if risk_level == RiskLevel.L1:
            return PolicyDecision(
                True, False, False, risk_level,
                "Ação L1 reversível pré-autorizada."
            )
        return PolicyDecision(
            True, False, False, risk_level,
            "Ação L0 de leitura não sensível permitida."
        )


def most_restrictive(a: RiskLevel, b: RiskLevel) -> RiskLevel:
    return a if RISK_ORDER[a] >= RISK_ORDER[b] else b
