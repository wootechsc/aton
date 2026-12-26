"""PT-BR Voice pipeline contract & critical action confirmation helper."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceCommandIntent:
    raw_text: str
    intent: str
    context_type: str
    requires_readback: bool
    confirmation_hash: str
    response_pt_br: str


def build_confirmation_hash(action: str, target: str, value: str) -> str:
    payload = f"{action}|{target}|{value}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:12]


def parse_ptbr_command(text: str) -> VoiceCommandIntent:
    normalized = text.strip().lower()
    if "escritório" in normalized and ("graus" in normalized or "°c" in normalized):
        if "playlist" in normalized or "música" in normalized:
            return VoiceCommandIntent(
                raw_text=text,
                intent="compound.climate_and_music",
                context_type="ambiental",
                requires_readback=False,
                confirmation_hash=build_confirmation_hash("climate_music", "escritorio", "23C"),
                response_pt_br="Comando composto reconhecido: verificar ar-condicionado do escritório e player autorizado.",
            )
    if "orçamento" in normalized or "financeiro" in normalized:
        return VoiceCommandIntent(
            raw_text=text,
            intent="academy.propose_rule",
            context_type="empresarial",
            requires_readback=True,
            confirmation_hash=build_confirmation_hash("propose_rule", "orcamento", normalized),
            response_pt_br="Proposta de regra detectada. Vou simular em sandbox antes de pedir aprovação.",
        )
    if "trocar empresa" in normalized:
        return VoiceCommandIntent(
            raw_text=text,
            intent="workspace.switch",
            context_type="empresarial",
            requires_readback=True,
            confirmation_hash=build_confirmation_hash("workspace.switch", "tenant", normalized),
            response_pt_br="Troca explícita de empresa solicitada. Confirme o workspace de destino.",
        )
    return VoiceCommandIntent(
        raw_text=text,
        intent="assistant.general",
        context_type="pessoal",
        requires_readback=False,
        confirmation_hash=build_confirmation_hash("general", "assistant", normalized),
        response_pt_br="Comando recebido em PT-BR e encaminhado ao ATON Core.",
    )
