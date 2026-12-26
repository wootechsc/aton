"""FreeLLM adapter and model router for https://free.wootech.com.br/v1."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx

DEFAULT_FREELLM_BASE_URL = "https://free.wootech.com.br/v1"


class QuotaExhaustedError(RuntimeError):
    """Raised when FreeLLM quota is exhausted; execution pauses without migrating to Muse."""


@dataclass
class FreeLLMLedgerEntry:
    provider: str
    model: str
    endpoint: str
    reserved_tokens: int
    used_tokens: int
    confidentiality: str


class FreeLLMRouter:
    """Routes execution through FreeLLM pool first. Never silently migrates to Muse."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        available: bool | None = None,
        quota_tokens: int = 0,
        timeout_s: float = 60.0,
    ) -> None:
        self.base_url = (base_url or os.getenv("FREELLM_BASE_URL") or DEFAULT_FREELLM_BASE_URL).rstrip("/")
        self.api_key = api_key if api_key is not None else os.getenv("FREELLM_API_KEY", "")
        self.available = bool(self.api_key) if available is None else available
        self.quota_tokens = quota_tokens
        self.timeout_s = timeout_s
        self.used_tokens = 0
        self.ledger: list[FreeLLMLedgerEntry] = []

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def endpoint(self, path: str) -> str:
        clean = path.lstrip("/")
        if clean.startswith("v1/"):
            clean = clean[3:]
        return f"{self.base_url}/{clean}"

    def reserve_and_record(
        self,
        *,
        provider: str,
        model: str,
        tokens: int,
        endpoint: str = "/v1/chat/completions",
        confidentiality: str = "internal",
        is_sensitive_health_or_biometric: bool = False,
    ) -> FreeLLMLedgerEntry:
        if is_sensitive_health_or_biometric and provider != "local":
            raise PermissionError(
                "Dados biométricos ou de saúde não podem ser enviados a modelos externos."
            )
        if not self.available:
            raise QuotaExhaustedError(
                "FreeLLM indisponível ou FREELLM_API_KEY não configurada. Execução pausada (não migra para Muse)."
            )
        if self.quota_tokens > 0 and self.used_tokens + tokens > self.quota_tokens:
            raise QuotaExhaustedError(
                "Quota FreeLLM esgotada. Execução pausada para aprovação/escalonamento."
            )
        self.used_tokens += tokens
        entry = FreeLLMLedgerEntry(
            provider=provider,
            model=model,
            endpoint=endpoint,
            reserved_tokens=tokens,
            used_tokens=tokens,
            confidentiality=confidentiality,
        )
        self.ledger.append(entry)
        return entry

    def chat_completions(self, payload: dict[str, Any], *, estimated_tokens: int = 256) -> dict[str, Any]:
        self.reserve_and_record(
            provider="freellm",
            model=str(payload.get("model", "auto")),
            tokens=estimated_tokens,
            endpoint="/v1/chat/completions",
        )
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(self.endpoint("/v1/chat/completions"), json=payload, headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    def responses(self, payload: dict[str, Any], *, estimated_tokens: int = 256) -> dict[str, Any]:
        self.reserve_and_record(
            provider="freellm",
            model=str(payload.get("model", "auto")),
            tokens=estimated_tokens,
            endpoint="/v1/responses",
        )
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(self.endpoint("/v1/responses"), json=payload, headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    def messages(self, payload: dict[str, Any], *, estimated_tokens: int = 256) -> dict[str, Any]:
        """Anthropic/Claude-compatible Messages API."""
        self.reserve_and_record(
            provider="freellm",
            model=str(payload.get("model", "auto")),
            tokens=estimated_tokens,
            endpoint="/v1/messages",
        )
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(self.endpoint("/v1/messages"), json=payload, headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    def embeddings(self, input_text: str | list[str], *, model: str = "auto") -> dict[str, Any]:
        self.reserve_and_record(
            provider="freellm",
            model=model,
            tokens=64,
            endpoint="/v1/embeddings",
        )
        payload = {"model": model, "input": input_text}
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(self.endpoint("/v1/embeddings"), json=payload, headers=self._headers())
            resp.raise_for_status()
            return resp.json()
