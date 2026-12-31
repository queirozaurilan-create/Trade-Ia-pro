# T046 · Proteção do lucro por sessão (V1.76)

- **Commit a auditar:** `8f5a6db`
- **Pedido:** Aurilan, 31/12/2026. Só demo.
- **O que muda:** `InpProfitLockScope=1` no `BTC_Fogo_GRID`. Ao começar outra sessão, a trava de lucro solta e a referência recomeça. Por dia em todos os outros presets.
- **Onde:** `Risk.mqh` (`Update`, `CommitFlow`, `RedoFlow`, `RestoreFrom`, `SaveTo`), `Inputs.mqh`, `Defines.mqh`.
- **Medido:** pior que por dia em 7 de 9 janelas; prejuízo em 8 de 9. `docs/V176_RESULTADO.md`.
- **Testes:** `v176_sessao1`, `v176_sessao2`, `v176_dia`.

## Perguntas para Codex e Meta
1. Há caminho em que a trava solta antes da sessão seguinte, ou não solta?
2. A trava é da conta: um gráfico por sessão solta também a trava pedida por um gráfico por dia. Está só avisado na documentação. Basta?
3. Na primeira abertura da V1.76, uma trava de lucro deixada pela V1.75 é solta, porque não se sabe de que sessão ela é. Concordam?
