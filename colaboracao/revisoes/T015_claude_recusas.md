# T015 · Entradas recusadas e banca mínima (Claude, rodada 1)

Diagnóstico pedido pelo Aurilan. Só leitura de resultados já simulados; nada mudou no robô.

## 1. As recusas da T012 deixavam ganho na mesa?
**Não.** Resultado hipotético de cada sinal, **não executável** nos recusados:

| Decisão | Sinais | Acerto | R médio | Fator de lucro |
|---|---:|---:|---:|---:|
| Entrou | 2.999 | 21,2% | −0,452 | 0,47 |
| Lote mínimo passa de 0,25% | 5.958 | 31,5% | −0,145 | 0,80 |
| Já havia posição | 209 | 21,5% | −0,436 | 0,49 |
| Trava diária ou semanal | 35 | 28,6% | −0,298 | 0,61 |

Os recusados perdiam menos, mas **perdiam**. Os que entram são os de stop mais curto, em que o custo pesa mais. Encurtar o stop para caber o lote pioraria.

## 2. No robô atual (2023–nov/26, spread da época, US$ 2.342)
| Preset | Entrou | Lote mínimo | Spread alto | Custo ou mercado fechado |
|---|---:|---:|---:|---:|
| BTC Impulso H1 | 180 | 885 | 659 | 2 |
| BTC Pontuação H4 | 68 | 466 | 6 | 0 |
| ETH Impulso H1 | 450 | 310 | 2.889 | 1 |
| ETH Pontuação H4 | 192 | 222 | 33 | 3 |
| Ouro Pontuação H4 | 5 | 438 | 2 | 32 |

São tentativas: o mesmo sinal pode ser recusado mais de uma vez, então não somam operações perdidas.

## 3. O que o saldo muda, sem mudar o risco percentual
| Saldo | Ao ano | Maior queda do patrimônio |
|---:|---:|---:|
| 2.342 | 3,9% | 6,9% |
| 5.000 | 9,3% | 8,2% |
| 10.000 | 10,8% | 9,3% |
| 25.000 | 12,4% | 10,2% |

O saldo da demo continua sendo decisão do dono (`decisoes/T005.md`, item 2). Demo com saldo maior mede mais sinais em menos tempo, mas deixa de representar a banca real.

Banca mínima por ativo e tempo: `T015_banca_minima.csv`. Script `70_recusas.py`.
