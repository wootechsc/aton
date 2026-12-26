"""ATON Workforce Engine — 74-agent dev blueprint & client vertical teams."""

from __future__ import annotations

from dataclasses import dataclass

# Exatamente 74 agentes de desenvolvimento WooTech (excluindo Gertrudes / Muse).
DEV_SQUADS_74: list[dict[str, object]] = [
    {"squad": "Auditoria upstream e arquitetura", "count": 6, "delivery": "Baseline, licenças, ADR, contratos"},
    {"squad": "Core, runtime, orchestration e workforce", "count": 10, "delivery": "Planner, Temporal, adapters, supervisão"},
    {"squad": "Dados, Academy e avaliação RAG", "count": 8, "delivery": "RLS, conhecimento, memória, testes"},
    {"squad": "Voz, multimodal e identidade biométrica", "count": 8, "delivery": "STT/TTS, WebRTC, visão, MFA"},
    {"squad": "Frontend, desktop e PWA", "count": 10, "delivery": "Design system, UI, instaladores e mobile"},
    {"squad": "Bridge, IoT e multimídia", "count": 7, "delivery": "HA, dispositivos, música e segurança física"},
    {"squad": "Integrações e verticais", "count": 8, "delivery": "Tech, Clinic, Auto, Marketing, WooTech"},
    {"squad": "SaaS, billing, reseller", "count": 5, "delivery": "Provisionamento e entitlements"},
    {"squad": "DevSecOps/SRE", "count": 6, "delivery": "Compose, CI, segurança, backup, observabilidade"},
    {"squad": "QA independente e documentação", "count": 6, "delivery": "E2E, red team, manuais e homologação"},
]

VERTICAL_TEMPLATES: dict[str, dict[str, object]] = {
    "tech": {
        "name": "Tech / Software",
        "roles": ["Gerente de Produto", "Arquiteto", "Backend", "Frontend", "Dados", "QA", "Segurança", "DevOps", "Documentação", "Suporte"],
        "requires_human_approval": ["Deploy em produção", "Mudança de permissão/IAM"],
        "notes": "Gera tickets, branches, PRs, testes e deploy staging.",
    },
    "marketing": {
        "name": "Marketing",
        "roles": ["CMO", "Pesquisa", "Conteúdo", "Design", "SEO", "Mídia", "CRM", "Analytics"],
        "requires_human_approval": ["Publicação em canal pago", "Aumento de orçamento"],
        "notes": "Campanhas, revisão, consentimento e limites.",
    },
    "clinic": {
        "name": "Clinic (Administrativo)",
        "roles": ["Recepção", "Agenda", "Confirmação", "Cadastro", "Faturamento Administrativo", "Convênios", "Compras", "Relatórios"],
        "requires_human_approval": ["Qualquer decisão clínica (BLOQUEADO L4)", "Exclusão de prontuário"],
        "notes": "Sem diagnóstico, prescrição ou decisão clínica. Dados de saúde segregados.",
    },
    "auto": {
        "name": "Auto / Concessionárias",
        "roles": ["SDR", "Estoque", "Captação", "Qualificação", "Propostas Indicativas", "Test-Drive", "Repasse Vendedor"],
        "requires_human_approval": ["Crédito e contrato final"],
        "notes": "Documentos somente por upload seguro e consentimento.",
    },
}


@dataclass(frozen=True)
class AutonomyMetrics:
    total_observed: int
    eligible: int
    eligible_succeeded_no_human: int
    unauthorized_critical_actions: int
    data_leaks: int

    @property
    def autonomy_pct(self) -> float:
        if self.eligible == 0:
            return 0.0
        return round((100.0 * self.eligible_succeeded_no_human) / self.eligible, 2)

    @property
    def coverage_pct(self) -> float:
        if self.total_observed == 0:
            return 0.0
        return round((100.0 * self.eligible) / self.total_observed, 2)

    @property
    def meets_pilot_gate(self) -> bool:
        return (
            self.eligible >= 200
            and self.autonomy_pct >= 95.0
            and self.unauthorized_critical_actions == 0
            and self.data_leaks == 0
        )


def total_dev_agents() -> int:
    return sum(int(s["count"]) for s in DEV_SQUADS_74)
