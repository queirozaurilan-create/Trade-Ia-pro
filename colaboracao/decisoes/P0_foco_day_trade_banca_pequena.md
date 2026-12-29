# Decisão do dono · foco e banca · 29/12/2026

**Palavras de Aurilan:** não manter o H1/H4, porque não dá tanta entrada no day trade. Não criar conta de US$ 10 mil: o robô tem que trabalhar com margem baixa, com pelo menos US$ 200 a 300, e alavancando.

| Ponto | Decisão |
|---|---|
| P0-1 | **Só day trade.** Impulso H1 e Pontuação H4 deixam de ser o produto. Ficam guardados, não apagados |
| P0-2 | **Recusada a demo de US$ 10 mil.** A pesquisa passa a usar banca de US$ 200 e US$ 300 |
| T025 (corrigir leitura do histórico) | **Sem resposta.** Continua sem autorização |
| Risco por operação | **1% autorizado** nos testes do day trade, só simulação e demo ("Pronto, beleza, pode ser") |
| Grid | O dono perguntou se seria com grid aberto. Medido na T026: não melhora. **Segue desligado** pela regra dele de esperar uma base aprovada, salvo nova ordem |

"Alavancando" foi entendido como usar a margem baixa da corretora, **não** como aumentar o risco nem usar martingale ou grid. Interpretação informada ao dono.
O H1/H4 como leitura de contexto do day trade continua previsto, porque foi pedido na auditoria.

## O que cabe na banca pequena
Risco do lote mínimo, stop de 2 ATR, preços da Exness de junho a novembro de 2026. Percentual da banca na operação mediana.

| Ativo e tempo | Risco | US$ 200 | US$ 300 | Sinais que cabem em 1% com US$ 300 |
|---|---:|---:|---:|---:|
| ETH M5 | US$ 0,77 | 0,38% | 0,26% | 100% |
| BTC M5 | US$ 2,06 | 1,03% | 0,69% | 78% |
| ETH M15 | US$ 1,45 | 0,72% | 0,48% | 96% |
| BTC M15 | US$ 3,82 | 1,91% | 1,27% | 31% |
| Ouro M1 | US$ 3,91 | 1,96% | 1,30% | 22% |
| Ouro M5 | US$ 9,11 | 4,56% | 3,04% | 0% |

A alavancagem reduz a margem presa. Não reduz o risco do stop.
