"""Append-only SHA-256 hash-chain audit ledger (no raw PII/secrets)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from aton.core.models import utc_now_iso

GENESIS_HASH = "0" * 64
REDACTED_KEYS = {"password", "secret", "token", "api_key", "biometric_raw", "cpf"}


def _redact(data: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {}
    for k, v in data.items():
        if k.lower() in REDACTED_KEYS:
            clean[k] = "[REDACTED]"
        elif isinstance(v, dict):
            clean[k] = _redact(v)
        else:
            clean[k] = v
    return clean


@dataclass(frozen=True)
class AuditEntry:
    seq: int
    tenant_id: str
    actor_id: str
    action: str
    details: dict[str, Any]
    occurred_at_utc: str
    prev_hash: str
    entry_hash: str


class AuditLedger:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    def append(
        self,
        tenant_id: str,
        actor_id: str,
        action: str,
        details: dict[str, Any] | None = None,
    ) -> AuditEntry:
        prev_hash = self._entries[-1].entry_hash if self._entries else GENESIS_HASH
        seq = len(self._entries) + 1
        now = utc_now_iso()
        safe_details = _redact(details or {})
        payload = json.dumps(
            {
                "seq": seq,
                "tenant_id": tenant_id,
                "actor_id": actor_id,
                "action": action,
                "details": safe_details,
                "occurred_at_utc": now,
                "prev_hash": prev_hash,
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        entry_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        entry = AuditEntry(
            seq=seq,
            tenant_id=tenant_id,
            actor_id=actor_id,
            action=action,
            details=safe_details,
            occurred_at_utc=now,
            prev_hash=prev_hash,
            entry_hash=entry_hash,
        )
        self._entries.append(entry)
        return entry

    def verify_integrity(self) -> bool:
        expected_prev = GENESIS_HASH
        for entry in self._entries:
            if entry.prev_hash != expected_prev:
                return False
            payload = json.dumps(
                {
                    "seq": entry.seq,
                    "tenant_id": entry.tenant_id,
                    "actor_id": entry.actor_id,
                    "action": entry.action,
                    "details": entry.details,
                    "occurred_at_utc": entry.occurred_at_utc,
                    "prev_hash": entry.prev_hash,
                },
                sort_keys=True,
                ensure_ascii=False,
            )
            if hashlib.sha256(payload.encode("utf-8")).hexdigest() != entry.entry_hash:
                return False
            expected_prev = entry.entry_hash
        return True

    def list_for_tenant(self, tenant_id: str) -> list[AuditEntry]:
        return [e for e in self._entries if e.tenant_id == tenant_id]
