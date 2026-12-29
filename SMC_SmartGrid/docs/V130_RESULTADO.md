# V1.30: mais retorno no mesmo robô

O robô é o mesmo. Tudo da V1.20 continua igual e com os mesmos valores padrão.

## O que entrou

1. **Impulso em H1 para BTC e ETH**, só a favor da EMA 50 do H4 (`InpImpulseH4Filter`). Roda em um segundo gráfico do mesmo ativo, ao lado da Pontuação H4. Magic próprio (260200) e risco somado entre os gráficos.
2. **Entrada por recuo em M15** (`InpScoreEntry`), com H1 e H4 alinhados e limite de spread. Fica em `Presets/Estudo`, porque não passou na conferência abaixo.

## Resultado com o custo atual

BTC, ETH e ouro, spread de hoje aplicado a todo o histórico, swap e deslize de 0,01%. O ouro entra a partir de 2023.

| Conjunto | Operações por dia | Risco de cada | 2023–26 ao ano | Queda | 2017–22 ao ano | Queda |
|---|---|---|---|---|---|---|
| Pontuação H4 (V1.20) | 0,7 | 0,5% | +21% | 12% | +11% | 12% |
| **Pontuação H4 + Impulso H1** | **1,7** | **0,25%** | **+21%** | **11%** | **+17%** | **9%** |
| **Pontuação H4 + Impulso H1** | **1,7** | **0,5%** | **+43%** | **21%** | **+35%** | **17%** |
| Pontuação H4 + recuo M15 | 1,9 | 0,25% | +20% | 14% | +15% | 18% |

Ano a ano com 0,5% em cada: 2018 +110%, 2019 +55%, 2020 +56%, **2021 −1%, 2022 −5%**, 2023 +20%, 2024 +43%, 2025 +42%, 2026 +68%.

**Leitura correta:** entre 2023 e 2026, com a mesma queda, o ganho é quase o mesmo da H4 sozinha. O retorno dobra porque o risco total também dobra. A melhora de verdade está em operar mais do que o dobro e em depender menos de uma regra só, o que apareceu em 2017 a 2022.

Com o spread real de cada época, o conjunto a 0,25% rendeu +16% ao ano com queda de 14% em 2023–26 (corrigido em 29/12/2026: antes constava +14% e 16%, por erro na unidade do deslize apontado na auditoria T001), contra +9% e 6% da H4 sozinha.

## Correção sobre o M15

O quinto parecer mostrou +0,14R para o recuo em M15 (e +0,20R na saída com stop de 1 ATR). Com o custo atual são só **+0,08R**. Parte do ganho vinha do spread alto de 2023 e 2024, que barrava entradas que teriam perdido. Por isso ele não é recomendado.

## Conferência

- Impulso H1: 1.134 operações do robô em 6 testes de um ano, 1.131 no mesmo minuto do laboratório.
- Recuo M15: 1.008 de 1.011.
- 197 de 197 testes técnicos, incluindo dois gráficos do mesmo ativo. MetaEditor com 0 erros e 0 avisos.
- O Impulso H1 fecha de 74% a 85% das operações em até 24 horas.

## Com US$ 2.342, últimos 12 meses simulados, risco de 0,5%

| | BTC | ETH | Total |
|---|---|---|---|
| Só Pontuação H4 | +US$ 63 | +US$ 217 | **+US$ 280** (151 operações) |
| Impulso H1, somado à H4 | +US$ 243 | +US$ 118 | **+US$ 641** (477 operações) |

Cada linha foi simulada em separado e sem swap. Foram 12 meses bons e não servem de projeção. O BTC recusa parte dos sinais por causa do lote mínimo, e o ouro H4 não abre com esse saldo.

## Cuidados

- 2021 e 2022 ficaram perto de zero ou negativos. Pode acontecer de novo.
- **Os +43% ao ano são sem a trava de 15%.** Com ela ligada e 0,5% em cada gráfico, a conta conjunta começada em fevereiro de 2023 pararia em 31/07/2023, com −7,5%. Ver [V141_CORRECOES.md](V141_CORRECOES.md).
- No sorteio de sequências, os 5% piores casos chegaram a 37% de queda com 0,5% em cada operação.
- O Impulso H1 não ganhou nos 6 outros ativos testados antes. Use só em BTC e ETH, e só em demo.
