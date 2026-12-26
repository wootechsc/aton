# G0 — Auditoria Inicial e Baseline OpenJarvis → ATON

**Data:** 2026-12-26  
**Versão:** 1.0  
**Commit base (upstream):** `d5ec4b29e72056fb3f965e0697651de50f9911b4`  
**Remote:** `origin https://github.com/open-jarvis/openjarvis`  
**Licença upstream:** Apache-2.0 (preservada em `LICENSE`)

## 1. Inventário Real do Upstream
- **Runtime Python:** `>=3.11,<3.14` (classificador Alpha).
- **Módulos em `src/openjarvis/`:**
  - `a2a`, `agents`, `analytics`, `bench`, `channels`, `cli`, `connectors`, `core`, `daemon`, `engine`, `evals`, `intelligence`, `learning`, `mcp`, `memory`, `mining`, `operators`, `prompt`, `recipes`, `sandbox`, `scheduler`, `security`, `server`, `sessions`, `skills`, `speech`, `system`, `telemetry`, `templates`, `tools`, `traces`, `workflow`, `sdk.py`, `_rust_bridge.py`.
- **Frontend existente (`frontend/`):** React + TypeScript + Vite + Tauri (`src-tauri/`).
- **Desktop (`desktop/`):** `src-tauri/` presente.
- **Deploy (`deploy/`):** `docker`, `launchd`, `posthog`, `systemd`, `windows`.

## 2. Estratégia de Preservação e Extensão
1. **Preservar `src/openjarvis/` e `LICENSE`** sem renomeação maciça de imports internos.
2. **Camada ATON dedicada** em `aton/`:
   - `aton/core`: Contratos de domínio (`Command`, `AgentSpec`, `Task`, `RunState`), máquina de estados, orquestrador e adaptador OpenJarvis.
   - `aton/identity`: Resolução server-side de tenant/workspace/actor, hierarquia RBAC+ABAC, suporte a passkeys/WebAuthn e MFA.
   - `aton/policy`: Engine determinístico de risco (`L0`–`L4`), avaliação mais restritiva vence, prevenção de autoaprovação e kill switch.
   - `aton/workforce`: Onboarding de empresas, templates de verticais (Tech, Clinic, Auto, Marketing), catálogo dos 74 agentes de desenvolvimento (separados das equipes de cliente), execução DAG e verificação independente.
   - `aton/voice`: Pipeline PT-BR (VAD → STT faster-whisper → intenção → policy → workflow → TTS Kokoro), confirmação de valores críticos e localização `pt-BR`.
   - `aton/vision`: Contrato seguro de OCR/visão com marcação de fonte, confiança e tratamento de conteúdo visual como input não confiável.
   - `aton/academy`: Aprendizado governado em 4 níveis (persona, RAG com ACL, regras/SOP versionadas com simulação `4999/5000/5001`, LoRA opcional) e ciclo completo de aprovação/rollback.
   - `aton/integrations`: Router FreeLLM/local/cloud com reserva atômica de orçamento, circuit breaker e registro de ledger.
   - `aton/billing`: Planos SaaS (`Personal`, `Home`, `Business`, `Developer`, `Enterprise`, `On-Premise`, `Supreme`, `White-label`), entitlements, quotas 50/80/100% e revendedores.
   - `aton/proactive`: Triggers `schedule/event/threshold`, janela silenciosa, dedup, limite diário e pausa global/por escopo.
   - `aton/audit`: Log append-only com hash-chain (SHA-256), sem PII excessiva.
   - `aton/api`: Gateway FastAPI `/api/v1` com todos os endpoints especificados.
3. **Telemetria externa desabilitada por padrão** na camada ATON (opt-in explícito).
4. **Riscos conhecidos e lacunas (não simulados):**
   - FreeLLM: contrato/endpoint/credenciais reais não fornecidos no ambiente; implementado via interface/adapter `FreeLLMAdapter` que pausa e escala quando não configurado ou sem quota.
   - PostgreSQL + pgvector, Temporal, LiveKit e Home Assistant: infraestrutura provisionada em `infra/docker-compose.yml` e contratos prontos; modo in-memory isolado disponível apenas para testes unitários e demonstração local.
   - Execução local de `python.exe`: o sandbox Windows reportou restrição de acesso ao executável global `python.exe` (verificado durante G0).
