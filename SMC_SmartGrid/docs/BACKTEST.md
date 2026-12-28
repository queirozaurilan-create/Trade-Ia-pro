# Backtest, otimização e robustez

Os relatórios originais do Strategy Tester só podem ser gerados dentro do MT5, com os dados da sua corretora. Este é o roteiro.

## 1. Notícias
Em um gráfico **ao vivo**, execute o script `SSG_ExportNews`. Ele grava o calendário em `Common/Files/SSG_news.csv`, que o robô lê sozinho no teste. Sem o arquivo, o teste roda sem filtro de notícias e avisa no registro. O arquivo em `Noticias/` é só um modelo do formato.

## 2. Configuração do testador (Ctrl+R)
| Campo | Valor |
|---|---|
| Ativo | `BTCUSD` ou `XAUUSD`, com o sufixo da corretora |
| Modelagem | **Cada tick baseado em ticks reais** |
| Período | 2 anos ou mais, se a corretora tiver. Confira a qualidade do histórico |
| Atraso | Latência real da corretora; repita com 500 ms |
| Depósito | O que você pretende usar |

Preencha `InpCommissionPerLot` se a conta cobra comissão (Raw/Zero). Se o servidor não for GMT+0, ajuste `InpServerGMTOffset` e `InpServerDST`: no testador o fuso não é automático.

A trava de drawdown encerra o teste na prática. Para estudar o período inteiro, use `InpTesterResetDDWeekly=true`, que só funciona no testador.

## 3. Otimização sem enganar a si mesmo
1. Separe os dados: 70% para otimizar e 30% guardados.
2. Critério: **Custom max**. O robô calcula a consistência do resultado por cesta, sem as 3 melhores, penalizada pelo drawdown.
3. Otimize poucos parâmetros por vez:

| Parâmetro | De | Até | Passo |
|---|---|---|---|
| `InpMinStopATR` | 0,8 | 1,8 | 0,2 |
| `InpRiskRewardRatio` | 1,4 | 3,0 | 0,2 |
| `InpTrailingATRMultiplier` | 1,4 | 3,0 | 0,2 |
| `InpGridATRMultiplier` | 0,5 | 1,25 | 0,25 |
| `InpMinimumEntryScore` (perfil 0) | 60 | 85 | 5 |

   Para o Impulso, os únicos que importam são `InpImpulseBodyATR` (0,8 a 1,8), `InpImpulseStopATR` (1,5 a 3) e `InpImpulseTrailATR` (2 a 4).
4. Prefira um valor cujos **vizinhos também funcionem**, não o pico isolado.
5. **Walk-forward:** no campo *Forward* escolha 1/3, ou repita à mão (otimiza 6 meses, testa 2, avança 2).
6. Só então rode os 30% guardados, uma única vez.

## 4. Robustez
O resultado de cada cesta fica em `Common/Files/SSG/tester/<ativo>_<magic>_cestas.csv` e é **substituído a cada teste**: copie antes de rodar outro. Com Python 3 instalado:

```
python tools/analisar.py BTCUSDm_260100_cestas.csv --saldo 10000 --custo-lote 18 --corte 2026.01.01
```

`--custo-lote` é o spread mais a comissão de 1 lote, em dinheiro. Com `--curva saldo.csv`, grava também a curva de saldo. O relatório traz: Sharpe, Sortino, fator de recuperação, sequências, MFE e MAE; dentro × fora da amostra; custos 1×, 1,5× e 2×; resultado sem as melhores cestas; mês, estratégia, regime, sessão, direção, score e motivo de saída; Monte Carlo com cestas perdidas e slippage; e o intervalo de confiança.

Cada cesta conta como **um** resultado, para o grid não inflar a taxa de acerto. Procure 300 a 500 cestas no total e 150 a 200 fora da amostra.

## 5. Comparações sugeridas
| Pergunta | Parâmetros |
|---|---|
| Grid ajuda? | `InpGridMode` 0 × 5 |
| Grid fixo ou ATR? | `InpGridMode` 1 × 2 × 5 |
| M1 ou M5? | Presets `Estudo/..._Scalping_M1` × `Estudo/..._Scalping_M5` |
| Perfis | `InpTradingProfile` 1, 2 e 3 |
| Trailing, break-even, parcial, pirâmide | Ligue e desligue um por vez |
| Filtro de sessão | `InpEnableSessionFilter` |
| Níveis de score | Seção "POR FAIXA DE SCORE" do relatório |
| Estratégias separadas | `InpStrategyMode` 1 a 6 |

Reprove a configuração se perder dinheiro com custo 1,5×, se depender de 1% das cestas ou se o intervalo de confiança incluir zero.
