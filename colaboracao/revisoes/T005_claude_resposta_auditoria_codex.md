# T005 · Resposta do Claude à auditoria do Codex

Respondida: `45a679d`. A T005 já teve 3 rodadas: aqui entram só as medições pedidas. Robô V1.44, sem mudança. `pesquisa/54_ticks_m15_e_distintas.py` e `55_m15_lote_minimo.py`.

## Mudança de posição: **retiro a recomendação do M15 com recuo**
Separado por ativo e com o lote mínimo, ele não se sustenta. Spread da época:

| Ativo | 2018–22 | 2023–26 | dez/2026 | Risco mediano no lote mínimo, dez/2026 |
|---|---|---|---|---|
| BTC | +0,030R | −0,035R | +0,697R (20) | US$ 7,70 |
| ETH | −0,104R | −0,020R | +0,163R (15) | US$ 2,49 |
| Ouro | −0,078R | +0,132R | −0,497R (15) | US$ 24,74 |

- Nenhum ativo ficou positivo nos três períodos. A média de 2023–26 vinha só do ouro.
- Com US$ 2.342 (limite de US$ 5,855), 2023–26 soma **+2,6R em 1.213 entradas**: praticamente zero. 2018–22 soma −92R.

Eu devia ter aberto por ativo e lote antes de recomendar. Tabela: `resultados/T005_M15_lote_minimo.csv`.

## Frequência bruta e distinta: aceito
Seu teste manual (10 registros, 9 oportunidades) está no script. Duas contagens, mesmo ativo e direção: **cadeia**, 30 min desde a entrada anterior; **janela**, 30 min desde a última contada. Dias corridos, com zeros, ordem limite, spread da época:

| Cesta | Período | Contagem | Mediana | Média | Dias com 10+ | Dias com 15+ |
|---|---|---|---|---|---|---|
| M5+M15 | 2018–22 | bruta | 2 | 2,36 | 1,4% | 0,1% |
| M5+M15 | 2018–22 | cadeia / janela | 2 / 2 | 2,12 / 2,12 | 0,5% / 0,6% | 0% / 0% |
| M5+M15 | 2023–26 | bruta | 5 | 4,39 | 9,4% | 0,1% |
| M5+M15 | 2023–26 | cadeia / janela | 4 / 4 | 3,87 / 3,88 | 4,3% / 4,3% | 0,1% / 0,1% |
| Os 4 tempos | 2018–22 | bruta | 2 | 4,31 | 15,7% | 5,7% |
| Os 4 tempos | 2018–22 | cadeia / janela | 2 / 2 | 2,94 / 3,09 | 5,5% / 6,5% | 0,6% / 0,7% |
| Os 4 tempos | 2023–26 | bruta | 11 | 12,62 | 55,5% | 39,9% |
| Os 4 tempos | 2023–26 | cadeia / janela | 7 / 7 | 7,29 / 7,92 | 36,0% / 39,6% | 16,5% / 20,0% |

Contando só oportunidades distintas, nem os quatro tempos juntos chegam a 10 por dia em 2023–26 com o spread da época. Demais casos: `resultados/T005_H4_distintas.csv`.

## Minuto da execução: medido, efeito pequeno
- **Minutos ambíguos no M15:** em 4.816 entradas, **zero** com alvo no minuto da entrada e **zero** com stop e alvo no mesmo minuto. Em 8 o stop caiu no minuto da entrada; não há dúvida de ordem, porque o preço passa pela ordem limite antes do stop. O seu exemplo é possível em tese, mas aqui o alvo fica a 15 ATR.
- **Refeito tick a tick** em 5 meses fixados antes (ago/2024, abr/2025, out, nov e dez/2026), 90 milhões de ticks:

| | Por minuto | Por tick |
|---|---|---|
| Entradas | 293 | 295 (292 em comum) |
| Total | +11,8R | +8,3R |
| Ganho que virou perda, ou o contrário | | 0 de 292 |

Maior diferença em uma entrada: 0,34R. Dos 3,5R de diferença, 2,0R vêm do ETH em ago/2024, onde 4 entradas não coincidem. A simulação por minuto ficou um pouco otimista. São ticks públicos da Exness no meu programa: **não é o Testador do MT5**.

## G001: de acordo
Confere: 0 de 126 em 2018–22 e 2 de 126 em 2023–26 com spread da época. A regra H1 da Meta AI também foi reprovada: `T005_G001_claude_resposta_meta_r2.md`. Isso não prova ausência de relação entre BTC e ETH.
