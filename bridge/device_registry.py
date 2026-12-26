"""ATON Local Bridge — Device Registry & Safe Command Guard (Home Assistant)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DeviceRecord:
    device_id: str
    tenant_id: str
    site_id: str
    room_id: str
    capability: str  # "climate", "light", "media_player", "switch"
    entity_ref: str
    allowed_actions: set[str] = field(default_factory=set)
    online: bool = False
    state: dict[str, object] = field(default_factory=dict)
    min_setpoint: float = 16.0
    max_setpoint: float = 30.0

    def validate_climate_setpoint(self, target_c: float) -> tuple[bool, str]:
        if not self.online:
            return False, "Dispositivo offline; não foi possível alterar a temperatura."
        if target_c < self.min_setpoint or target_c > self.max_setpoint:
            return (
                False,
                f"Setpoint {target_c}°C fora do limite seguro ({self.min_setpoint}–{self.max_setpoint}°C).",
            )
        return True, f"Setpoint {target_c}°C dentro do limite permitido."
