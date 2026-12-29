# T002: auditoria da V1.40 e do módulo Day trade M15/M5

**Responsável:** Codex. **Commit a auditar:** `51b3701` (finalistas registrados em `da18376`). **Saída:** `colaboracao/revisoes/T002_codex.md`

1. `SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/DayTrade.mqh` faz o que `docs/V140_RESULTADO.md`, seção 7, descreve? Usa alguma vela aberta?
2. `pesquisa/32` a `40`: há olhar para o futuro, custo esquecido ou erro na fila de operações?
3. A lista de finalistas foi mesmo fechada antes da prova? Compare os commits.
4. O critério de aprovação (t acima de 2,9 na média das 18 saídas e lucro nos dois custos) é adequado? O módulo deve ficar em demo ou sair?
5. Proponha no máximo 2 regras alternativas para M5 a M30, com hipótese e critério de reprovação definidos **antes** do teste.

**Aceite:** cada achado com arquivo, linha e forma de reproduzir.
