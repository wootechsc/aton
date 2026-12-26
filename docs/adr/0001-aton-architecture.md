# ADR-0001: Arquitetura Modular ATON sobre OpenJarvis

- **Status:** Aceito (G0)
- **Data:** 2026-12-26

## Contexto
Transformar o OpenJarvis (`Apache-2.0`) em uma plataforma comercial multi-tenant, pessoal, empresarial e ambiental em PT-BR (**ATON Autonomous Intelligence OS**, powered by WooTech), mantendo capacidade de atualização upstream via PRs e preservando a licença original.

## Decisão
Adotar um **monólito modular FastAPI** (`aton/api`) com workers separados e frontend React/TypeScript/PWA (`apps/web-pwa`), inspirado em orquestração estilo **Muse/Gertrudes**:
1. **Planeja → Autoriza → Delega → Verifica → Aprende.**
2. **Gateway único:** `API Gateway TLS/OIDC -> Tenant Context -> ATON Core -> Policy Engine -> Workforce/Temporal -> OpenJarvis Adapter -> Tool Gateway -> Connectors/Bridge`.
3. **Execução comprovada:** Nenhum resultado textual é prova. Cada tarefa passa pelo estado `VERIFYING` com supervisor independente antes de `SUCCEEDED`.
4. **Idempotência e estado `UNKNOWN`:** POSTs de efeito exigem `Idempotency-Key`. Efeitos ambíguos entram em `UNKNOWN` e são reconciliados antes de retry.
5. **Isolamento de contexto:** Pessoal, Empresarial e Ambiental operam sob identidades e políticas separadas; troca explícita obrigatória.

## Consequências
- Facilita auditoria, testes automatizados e evolução gradual para microserviços.
- Não altera `src/openjarvis/` diretamente, minimizando conflitos com upstream.
