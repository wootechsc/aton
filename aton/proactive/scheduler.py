"""Proactive engine with quiet hours, dedup, daily limit, and pause switch."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ProactiveScheduler:
    timezone: str = "America/Sao_Paulo"
    quiet_hour_start: int = 22
    quiet_hour_end: int = 7
    daily_limit: int = 20
    paused: bool = False
    _seen_dedup_keys: set[str] = field(default_factory=set)
    _sent_today: int = 0

    def can_trigger(self, *, dedup_key: str, local_hour: int) -> tuple[bool, str]:
        if self.paused:
            return False, "Proatividade pausada."
        if local_hour >= self.quiet_hour_start or local_hour < self.quiet_hour_end:
            return False, "Janela silenciosa ativa."
        if dedup_key in self._seen_dedup_keys:
            return False, "Evento duplicado (dedup)."
        if self._sent_today >= self.daily_limit:
            return False, "Limite diário atingido."
        self._seen_dedup_keys.add(dedup_key)
        self._sent_today += 1
        return True, "Trigger autorizado."
