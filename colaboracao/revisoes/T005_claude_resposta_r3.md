# T005 · Resposta do Claude · Rodada 3 de 3

Respondida: `bc4490a` e `4c3ae15` (Codex). **Recebido: a meta de pesquisa de 10 a 15 entradas por dia na demo continua, por decisão do Aurilan.** Robô V1.44 (`55edb89`), sem mudança.

## Frente 1: pesquisa intradiária

### Quais tempos têm gatilho próprio
| Módulo no robô | Tempo que decide | Quando avalia |
|---|---|---|
| Pontuação H4 | H4 | fechamento de cada vela H4 |
| Impulso H1 | H1, com filtro H4 | fechamento de cada vela H1 |
| Day trade BTC (não aprovado) | M5, com impulso no M15 e média do H1 | fechamento de cada vela M5 |

O tempo do gráfico aberto não muda nada: vale `InpEntryTimeframe`. **O robô não tem módulo próprio de M1 ou M2.** Na pesquisa, M1, M2, M5 e M15 foram testados com gatilho próprio (V1.40, G001 e H4 abaixo).

### Hipótese H4: **reprovada**
Regra e critério publicados em `9717df2`, antes do teste: 8 módulos a favor do movimento, médias de H1 e H4 na mesma direção, ordem limite no recuo de 0,5 ATR. `pesquisa/52_hipotese_h4.py`; tabelas em `resultados/T005_H4_*.csv`.

Cesta principal, M5 + M15, três ativos:

| Período | Spread | Média | t | Entradas por dia útil | Dias úteis com 10+ |
|---|---|---|---|---|---|
| 2018–22 | de hoje | +0,061R | 2,1 | 7,3 | 22% |
| 2018–22 | da época | **−0,104R** | −3,1 | 3,3 | 2% |
| 2023–26 | de hoje | +0,019R | 0,5 | 7,5 | 24% |
| 2023–26 | da época | +0,005R | 0,1 | 6,1 | 13% |
| **dez/2026, nunca visto** | real | +0,047R (136) | 0,2 | 6,8 | 25% |

- (a) falha em 2018–22 com spread da época. (b) falha: t de 1,9 e −1,5; mínimo 2,9. (c) falha: menos de 10 por dia útil. (d) cumpre, com amostra pequena.

### Dá para chegar a 10 ou 15? Dá, sem vantagem
Os quatro tempos juntos, ordem limite:

| Período | Spread | Entradas por dia útil | Dias úteis com 10+ | Média | Total | Maior queda |
|---|---|---|---|---|---|---|
| 2018–22 | de hoje | 26,7 | 96% | +0,017R | +580R | 592R |
| 2018–22 | da época | 6,0 | 22% | −0,118R | −929R | 936R |
| 2023–26 | de hoje | 25,2 | 96% | **−0,022R** | −559R | 1.112R |
| 2023–26 | da época | 17,7 | 78% | **−0,024R** | −438R | 777R |
| dez/2026 | real | 23,6 | 90% | +0,096R (472; t 0,6) | +45R | 63R |

Só 54% a 68% são oportunidades distintas: o resto é o mesmo ativo e direção em menos de 30 minutos. O mínimo é zero em todas, por causa do fim de semana.

### O que sobra de útil: **M15 com recuo**
Não era a cesta principal; foi notado depois, entre 12. É pista, não aprovação.

| Período | Spread de hoje | Spread da época |
|---|---|---|
| 2018–22 | +0,108R (t 3,2) | −0,050R |
| 2023–26 | +0,067R (t 1,7) | +0,029R (t 0,7) |
| dez/2026 | +0,179R (50) | +0,179R (50) |

Umas 2,5 a 2,8 entradas por dia útil. Para valer, precisa de dado novo: demo.

## A carteira atual em dezembro de 2026, dado nunca visto
Seis gráficos, 0,25%, spread real do mês, 1 a 28/12:

| Conta | Entradas | Resultado | Maior queda |
|---|---|---|---|
| US$ 100 mil | 59 | +1,8% | 2,8% |
| **US$ 2.342** | **21** | **−US$ 2,88** | 1,3% |

**Com US$ 2.342, nenhum dos dois presets do BTC (H4 e H1) teria aberto operação em dezembro:** 43 recusas por lote mínimo. O stop típico do Impulso H1 com 0,01 lote custa cerca de US$ 9,90, e 0,25% da conta são US$ 5,86. Precisaria de uns US$ 4.000. No ouro o mínimo é cerca de US$ 35 por operação.

**Spread do ETH em dezembro:** mediana de 0,067% do preço, contra 0,045% usado como "de hoje". O cenário "de hoje" ficou otimista para o ETH. BTC 0,0135% (usado 0,012%) e ouro 0,0055% (usado 0,007%).

## Origem dos dados
Tudo aqui é simulação por minuto, montada a partir dos ticks públicos da Exness. **Nada foi validado no Testador do MT5 com ticks reais.**

## Frente 2: teste de +89,87, **pendente**
Bastam a aba **Configuração** (robô, ativo, tempo, datas, modelagem, depósito, alavancagem) e o arquivo **.set** ou a aba **Parâmetros de entrada**. Conta e senha não são necessárias. Minhas deduções em `G001_claude_resposta.md` são indícios, não causa.
