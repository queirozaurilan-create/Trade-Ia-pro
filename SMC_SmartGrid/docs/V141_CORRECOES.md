# V1.41: correções da auditoria e risco com a trava ligada

> Os números abaixo usam o spread de hoje e nenhum deslize. Com o custo da época, ver [V142_CUSTO_REAL.md](V142_CUSTO_REAL.md).

As regras de entrada e saída são as mesmas da V1.40.

## O que a auditoria mudou na conclusão

**Rode os gráficos juntos com 0,25% por operação, não 0,5%.** Os +43% ao ano da V1.30 foram calculados sem a trava de 15% de queda do robô. Com todos os gráficos na mesma conta e a trava ligada:

| Início em 15/02/2023, até 30/11/2026, US$ 100 mil | Ao ano | Maior queda | Trava de 15% |
|---|---|---|---|
| V1.30, 0,5% cada, só travas de perda praticamente desligadas | +42% | 19% | não se aplica |
| **V1.30, 0,5% cada, travas do robô** | **−2%** | 15% | **parou em 31/07/2023, com −7,5%** |
| V1.30, 0,35% cada, travas do robô | +27,5% | 13,2% | não disparou |
| **V1.30, 0,25% cada, travas do robô** | **+20%** | **10,3%** | **não disparou** |
| V1.30 + day trade, 0,25% cada | +32% | 10,8% | não disparou |
| V1.30 0,5% + day trade 0,25%, travas do robô | −1% | 15% | parou em 01/08/2023 |

A V1.30 a 0,5% começada em fevereiro de 2024 ou de 2025 só travou em 05/11/2026. O resultado com 0,5% depende muito do dia em que se começa.

### Chance de a trava parar a conta em 12 meses

Sorteio de 4.000 anos em blocos de 20 dias, V1.30 sem day trade:

| Risco de cada | Spread de hoje, 2023–26 | Spread de hoje, 2018–26 | Spread real da época, 2023–26 | Spread real da época, 2018–26 |
|---|---|---|---|---|
| 0,25% | 5% | 3% | 8% | 25% |
| 0,35% | 22% | 16% | 30% | 54% |
| 0,5% | 59% | 49% | 67% | 85% |

Com o spread real de 2018 a 2026, o retorno mediano sem trava foi de só +1% ao ano. **A vantagem depende de o spread continuar baixo como hoje.**

### Com US$ 2.342, últimos 12 meses, todos os gráficos na mesma conta

| | Resultado | Maior queda | Trava |
|---|---|---|---|
| V1.30, 0,25% | +US$ 138 | 4,7% | não |
| V1.30 + day trade, 0,25% | +US$ 291 | 5,6% | não |
| V1.30, 0,35% | +US$ 299 | 8,8% | não |
| V1.30, 0,5% | +US$ 619 | 14,0% | não, por 1 ponto |
| V1.30 0,5% + day trade 0,25% | +US$ 366 | 15,0% | parou em 09/11/2026 |

Foi um ano bom e não serve de projeção. O ouro não abriu nenhuma operação com esse saldo.

## Tempo gráfico H4, que faltava na pesquisa

Os mesmos 21 módulos em H4, com e sem o D1 a favor, 18 saídas. Pela média de 2023–26, o melhor foi o rompimento de sessão com D1: +0,087R (t 2,4) e +0,071R (t 2,0) em 2018–22. Nenhum dos 42 passou de t 2,9 nos dois períodos, e a ordem de um período não se repetiu no outro (correlação −0,23). **Nada entra no robô por essa via.** O período 2018–22 já tinha sido aberto para outras provas, então vale menos como confirmação.

## O que mudou no código

- Trava entre gráficos: hora e dono em um só valor, tomada em uma troca atômica, e posse conferida antes de cada ordem.
- Presets `Presets/Risco_025/*_R025.set`. Os de 0,5% não mudaram.

## Como repetir

```
tests/run_tests.sh fiscal mutex
B=PASTA tests/conta_conjunta.sh 100000 2023.02.15 2026.12.01 0
B=PASTA tests/conta_conjunta.sh 100000 2023.02.15 2026.12.01 0 InpRiskPercent=0.25 InpBasketRiskPercent=0.25
python3 pesquisa/41_teste_saidas.py
python3 pesquisa/42_h4.py
python3 pesquisa/43_sorteio_com_trava.py
```

A simulação conjunta usa a cotação da Exness por minuto (três preços por vela), o spread fixo de hoje, swap de 0,02% ao dia e nenhum deslize. O limite de lote dos presets foi retirado para não distorcer contas grandes. Ainda não houve teste no Strategy Tester do MT5.
