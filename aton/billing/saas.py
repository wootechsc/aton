"""SaaS plans, entitlements, quotas (50/80/100%) and reseller isolation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class PlanTier(str, Enum):
    PERSONAL = "personal"
    HOME = "home"
    BUSINESS = "business"
    DEVELOPER = "developer"
    ENTERPRISE = "enterprise"
    ON_PREMISE = "on_premise"
    SUPREME = "supreme"
    WHITE_LABEL = "white_label"


@dataclass(frozen=True)
class QuotaStatus:
    used: int
    limit: int

    @property
    def pct(self) -> float:
        if self.limit <= 0:
            return 100.0
        return round((100.0 * self.used) / self.limit, 1)

    @property
    def alert_level(self) -> int:
        if self.pct >= 100.0:
            return 100
        if self.pct >= 80.0:
            return 80
        if self.pct >= 50.0:
            return 50
        return 0
