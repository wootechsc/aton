# ADR-0002: Segurança, Multi-tenancy, Níveis de Risco e LGPD

- **Status:** Aceito (G0)
- **Data:** 2026-12-26

## Decisão
1. **Tenant Isolation (Default-Deny):** Todo objeto organizacional exige `tenant_id`. PostgreSQL RLS default-deny + role de app sem bypass. Filtros de ACL aplicados *antes* da busca vetorial (pgvector).
2. **Classificação de Risco (`L0`–`L4`):**
   - `L0`: leitura não sensível (permitido automaticamente).
   - `L1`: ação reversível pré-autorizada (ex.: agenda interna, luz dentro de limite).
   - `L2`: impacto moderado com limite/política e aprovação quando requerido (ex.: mensagens externas, orçamento).
   - `L3`: ação financeira, acesso físico, dado sensível, deploy prod — exige aprovação humana específica + MFA e janela curta.
   - `L4`: ilegal, perigosa ou decisão profissional reservada — bloqueado/encaminhado.
3. **Regra mais restritiva vence.** Autoaprovação é estritamente proibida.
4. **Auditoria append-only com hash-chain (SHA-256)** sem PII excessiva, biometria bruta ou segredos.
5. **LGPD (Lei 13.709/2018):** Dados de saúde/biometria segregados, nunca enviados a modelos externos ou logs por padrão.
