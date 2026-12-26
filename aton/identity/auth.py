"""Hierarchical RBAC + ABAC identity and tenant isolation for ATON."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Role(str, Enum):
    MEGA_ADMIN_WOOTECH = "mega_admin_wootech"
    SUPER_ADMIN_RESELLER = "super_admin_reseller"
    ADMIN_TENANT = "admin_tenant"
    MANAGER = "manager"
    OPERATOR = "operator"
    AUDITOR = "auditor"
    PERSONAL_USER = "personal_user"
    SERVICE_AGENT = "service_agent"


@dataclass(frozen=True)
class ActorContext:
    actor_id: str
    tenant_id: str
    workspace_id: str
    role: Role
    reseller_id: str | None = None
    allowed_tenants: frozenset[str] = frozenset()
    mfa_verified: bool = False


class AccessDeniedError(PermissionError):
    """Raised on cross-tenant or unauthorized access attempts."""


def enforce_tenant_access(actor: ActorContext, target_tenant_id: str) -> None:
    """Default-deny tenant boundary. Hierarchy never grants indiscriminate read."""
    if actor.tenant_id == target_tenant_id:
        return
    if actor.role == Role.SUPER_ADMIN_RESELLER and target_tenant_id in actor.allowed_tenants:
        return
    raise AccessDeniedError(
        f"Acesso cross-tenant negado para ator '{actor.actor_id}' no tenant '{target_tenant_id}'."
    )
