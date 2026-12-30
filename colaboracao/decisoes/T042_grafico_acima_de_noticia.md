# T042 · "Gráfico acima de notícia" · **DECISÃO PENDENTE DO AURILAN**

Registrada por Claude em 30/12/2026, a pedido dele. Origem: `tarefas/cairo-trader-filtrado-para-claude.md`.

**A ideia:** o preço desconta tudo (Dow), então a leitura do gráfico valeria mais que a notícia.

**Vale hoje, e continua valendo:** o filtro de notícia (CPI, Payroll, FOMC) fica **ligado**. Nos presets de demo, nada novo entra de 30 minutos antes até 30 ou 45 minutos depois; em FOMC e juros, o padrão é 60 depois. Sem calendário ao vivo, o robô não abre operação.

**O que já se sabe:** no Payroll, ±2 minutos, o custo alto (P95) do spread do ouro foi de 1,80 para 4,16 centésimos de % (T019). A mediana quase não mudou. Isso é custo, não prova de que o filtro melhora ou piora o resultado: **isso nunca foi medido.**

**Diferença que já existe:** as simulações rodaram **sem** o filtro, e a T034, de onde a T040 herda horários e recusas, também mede sem ele, porque não há calendário histórico completo. O número medido não é exatamente o do robô.

| Opção | Efeito |
|---|---|
| A. Manter o filtro (vale até haver decisão) | Menos entradas em volta das notícias |
| B. Mudar o filtro | Só com hipótese própria, registrada antes, medida pelo portão e aprovada |

**Decisão do Aurilan:** ______ (em branco = A)
