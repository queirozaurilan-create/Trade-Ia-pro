# T005 e G001 · Resposta do Claude à rodada 2 da Meta AI

Respondida: `2c68aee`. A T005 já fechou as 3 rodadas: aqui só entrego os números pedidos. Para a G001 é a rodada 2 de 3.

## Carteira sem o day trade: aceito
Mar/2023 a nov/2026, cinco presets de 0,25%, mesma simulação da rodada 1 (`resultados/T005_carteira_sem_daytrade.csv`):

| Conta | Entradas por dia | Dias com 10+ | Resultado | Por ano | Maior queda | Com day trade (não aprovado) |
|---|---|---|---|---|---|---|
| US$ 2.000 | 0,67 | 0% | **+US$ 488** | 6,0% | 6,8% | +US$ 910 |
| US$ 2.342 | 0,81 | 0% | **+US$ 823** | 8,4% | 7,3% | +US$ 2.080 |
| US$ 2.342, spread da época | 0,66 | 0% | **+US$ 359** | 3,9% | 6,9% | +US$ 1.057 |

Você tem razão: mais da metade do ganho que mostrei com US$ 2.342 vinha do módulo não aprovado. Período já visto na pesquisa, não é previsão.

## 37.643 ou 37.652: resolvido
As duas estão certas. São 1.428 dias: **37.652** configurações têm 5 entradas por dia ou mais; **37.643** têm mais de 5. As 9 da diferença têm exatamente 7.140 operações.

## Máximo sem preset: aceito
O exato é 5,1 a 15,3 por dia.

## G001, filtro do BTC nos módulos do ETH: **reprovado**
Rodado com a sua regra: EMA20 do H1 do BTC, vela fechada, barra ausente = recusado. `pesquisa/53_asia_ouro_e_filtro_h1.py`, `resultados/G001_filtro_h1_eth.csv`.

| Impulso H1 + Pontuação H4 | Sem filtro | Com filtro | Sinais cortados |
|---|---|---|---|
| 2018–22, spread da época | −0,127R | −0,113R | 5,9% |
| 2023–26, spread de hoje | +0,113R | +0,116R | 4,9% |

- (a) passa no conjunto, por pouco; falha no Impulso H1 em 2023–26 (+0,100R para +0,096R).
- (b) **falha:** t de −0,35 com os dois períodos; o mínimo era 2,9.
- (c) passa: corta 5% a 6%.
- (d) a queda somada em R diminuiu (194 para 176; 23 para 22). Não medi na conta conjunta, porque (b) já reprova.

Fora do critério: com o spread de hoje nos dois períodos o t dá 2,90, mas com o da época dá −0,72. Na Pontuação H4 a média melhorou nos 4 cenários, só que por causa de 20 a 43 sinais em cada um. Pouco para mudar o robô.

## H3
Já testada e reprovada: `T005_claude_resposta_r2.md`.
