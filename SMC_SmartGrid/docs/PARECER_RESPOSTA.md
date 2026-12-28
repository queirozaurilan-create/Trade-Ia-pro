# Resposta ao parecer técnico

Cada item foi verificado no código ou testado com preços reais. **R** é o valor arriscado na operação: +0,20R significa ganhar, em média, 20% do que se arriscou.

## Resumo

| # | Item do parecer | Situação | Resultado |
|---|---|---|---|
| 1 | Auditoria dos sinais | Feito | Sem uso do futuro. A pontuação quase não prevê o resultado |
| 2 | Validar cada conceito SMC | Feito | Só o deslocamento em H4 passou |
| 3 | Novas entradas | Feito | 18 famílias em 4 timeframes; uma implementada |
| 4 | Seletor de regime | Feito | Não supera as estratégias isoladas |
| 5 | Gestão da posição | Feito | 8 saídas comparadas; trailing longo no Impulso |
| 6 | Smart Grid | Feito em parte | Não supera a entrada única |
| 7 | Reduzir complexidade | Feito em parte | O padrão usa 1 estratégia com 3 números; os outros parâmetros continuam no código |
| 8 | Auditoria do simulador | Feito | **Erro encontrado e corrigido** |
| 9 | Validação no MT5 | Feito em parte | Compilado com 0 erros e 0 avisos; falta o Strategy Tester |
| 10 | Estatística | Feito em parte | Falta o walk-forward com reotimização |
| 11 | Relatório de desempenho | Feito | `tools/analisar.py` ampliado; falta a margem máxima |
| 12 | Configurações prioritárias | Testadas | Nenhuma das cinco se sustentou nos dois períodos com vantagem clara |
| 13 | Documentar cada mudança | Feito | Tabela no fim |
| 14 | Entregar o código-fonte | Feito | Está tudo no pacote |
| 15 | Vantagem sustentável | **Ainda não demonstrada** | Há um candidato, com evidência moderada |

## 1. Sinais
- **Uso do futuro:** não há. O robô só lê candles fechados e o simulador só entrega preços já ocorridos. No laboratório de pesquisa, esconder o futuro não mudou nenhum sinal.
- **Pontuação:** a correlação entre nota e resultado foi de 0,065 (1.139 operações de BTC em H1). Trocar a nota mínima de 70 por zero mudou a média de −0,030R para −0,019R no BTC e nada no ouro.
- **Componentes que se contradizem:** estrutura e premium/discount têm correlação de −0,53. Um pede preço rompendo; o outro, preço no lado barato.
- **Motivo de cada decisão:** já era gravado em `*_decisoes.csv`.

## 2, 3 e 5. Entradas e saídas
Testei 18 entradas × 8 saídas × 4 timeframes × 2 ativos: **1.152 combinações**, de 2021 a junho de 2025, com custos. Entraram na lista as nove famílias sugeridas (Donchian, pullback nas médias, compressão e expansão, reteste, momentum, VWAP, sessões, continuação, tempo maior) e cada conceito SMC isolado.

| Timeframe | Média das combinações |
|---|---|
| M5 | −0,19R a −0,25R |
| M30 | −0,09R a −0,13R |
| H1 | −0,05R a −0,10R |
| H4 | +0,01R a +0,07R |

- **Nenhuma combinação passou na correção para testes múltiplos** (seria preciso t acima de 4,1; a melhor teve 2,7). Por isso, o período de desenvolvimento não prova nada sozinho.
- Escolhi três hipóteses em BTC H4 e só então abri um período **nunca usado**, de 2017 a 2020:

| Regra em H4 | 2021–jun/2025 | 2017–2020 (intocado) | jul/2025–nov/2026 |
|---|---|---|---|
| **Deslocamento (Impulso)** | +0,20R | **+0,25R** (t 2,3) | −0,03R |
| Donchian 20 | +0,16R | +0,21R (t 1,9) | −0,06R |
| CHoCH | +0,30R | 0,00R (reprovado) | −0,10R |

O Impulso foi o único a passar também na correção para três testes, e entrou no robô.

**No ouro, nenhuma regra se sustentou.** O Impulso fez +0,07R e +0,04R, dentro do ruído.

**Saídas:** alvo de 1R, 2R ou 3R, break-even e parciais não transformaram nenhuma entrada ruim em boa. No H4, o trailing longo teve a melhor média.

### A regra do Impulso
Candle de H4 fechado com corpo maior que 1,2 ATR → entra na mesma direção → stop de 2 ATR → trailing de 3 ATR a partir do pico, sem alvo, parcial ou break-even.

| Verificação | Resultado |
|---|---|
| Tudo junto, 2017–2026 | 634 operações, +0,17R, intervalo de 95% de +0,06R a +0,27R |
| Parâmetros vizinhos (corpo 0,8 a 1,8; stop 1,5 a 3; trailing 2 a 4) | Positivo em todos, nos dois períodos longos |
| Timeframes vizinhos (H1 a H12) | Positivo em todos, nos dois períodos longos; fraco em H1 |
| Ethereum, ativo nunca usado | +0,29R, +0,13R e +0,13R nos três períodos |
| Entradas sorteadas com a mesma saída | O sorteio também ganha (+0,10R e +0,05R). A regra supera o sorteio com 7,5% e 5,8% de chance de ser acaso |
| Robô × laboratório (dois códigos independentes) | As mesmas 202 operações no período intocado; correlação de 0,99 |

**Pontos fracos, sem rodeio:** parte do ganho é a própria tendência do Bitcoin; as compras rendem bem mais que as vendas; acerta cerca de 40% das vezes; sem as 10 melhores de 200 operações, o ganho some; e o período recente ficou no zero.

## 4. Regime
BTC e ouro em H1, 2021 a junho de 2025:

| Modo | BTC | Ouro |
|---|---|---|
| Automático | −0,030R | −0,006R |
| Só Scalping | −0,062R | −0,007R |
| Só Pullback | −0,065R | +0,028R |
| Só Grid | −0,032R | +0,036R |
| Só Breakout | +0,012R | +0,068R |
| Só Reversão | −0,022R | +0,015R |

O seletor não agrega valor. Nenhum desses números se distingue de zero, exceto o Scalping no BTC, que perde. O bloqueio por regime já existia: volatilidade muito baixa só permite Breakout, e volatilidade extrema só permite Scalping e Reversão.

## 6. Grid

| Forma | BTC | Ouro |
|---|---|---|
| **Entrada única** | −0,031R | **+0,085R** |
| Grid tradicional, distância fixa | −0,043R | +0,039R |
| Grid por ATR | −0,032R | +0,047R |
| Grid híbrido (o do robô) | −0,032R | +0,036R |

**O grid não cria vantagem.** Ele muda o formato do risco, mas não melhora a entrada. Os controles pedidos já existiam: espaçamento por ATR, teto de exposição, invalidação estrutural, sem martingale e todos os níveis dentro do risco planejado. Não testei a carteira BTC + ouro com preços reais, só o limite de risco somado.

## 7. Complexidade
- Zerar o peso de cada componente da pontuação, um por vez, não alterou nada de forma significativa: de −0,044R a −0,014R no BTC, contra −0,030R com todos.
- O padrão agora é **uma estratégia com três números próprios** (corpo, stop e trailing). Pontuação, zonas, regime, refinamento, parciais e break-even não interferem nela.
- Scalping, Pullback, Grid, Breakout e Reversão vêm **desligados**. Mantive o código porque fazia parte do seu pedido original. Se quiser um robô enxuto, removo.

## 8. Simulador
| Ponto | Situação |
|---|---|
| Stop e alvo executados fora do nível | **Erro corrigido.** O stop saía um passo depois do nível. Piorava os números em até 0,1R por operação |
| Stop e alvo no mesmo minuto | Nova opção `path=pess`: o extremo ruim sempre primeiro |
| Spread variável, slippage e swap | Novas opções `spreadvar`, `spreadpct`, `slip` e `swap` |
| Gap | Executa no preço disponível, pior que o stop |
| Rearme semanal da trava | Removido dos testes de sobrevivência: **13 dos 14 presets antigos param sozinhos** |
| Lotes, margem, recusas, contrato | Já cobertos pelos cenários de falha |
| Mesma lógica do MQL5 | O próprio código do robô é traduzido e executado |

## 9. Validação no MT5
1. **Feito:** compilação no MetaEditor 5.0.0.6416, com *0 errors, 0 warnings*.
2. **Falta, no seu MT5:** rodar o Strategy Tester com ticks reais da Exness e o preset `BTC_Impulso_H4`.

## 10. Risco esperado do Impulso
Monte Carlo em blocos, cerca de dois anos, **supondo que o futuro repita a média histórica**, o que não é garantido:

| Risco por operação | Pior 5% | Mediana | Melhor 5% | Drawdown mediano / 5% piores |
|---|---|---|---|---|
| 0,25% | −0,8% | +5,9% | +12,7% | 2,7% / 5,2% |
| **0,50% (preset)** | −1,5% | +12,2% | +27,0% | 5,3% / 9,9% |
| 1,00% | −4,0% | +23,9% | +59,5% | 10,5% / 19,0% |

No cenário pessimista contínuo de 2021 a 2026, a média cai para +0,093R e o intervalo inclui zero (−0,06 a +0,25). Os dados até novembro de 2026 já foram todos usados: **a próxima prova limpa é a conta demo daqui para a frente.**

## 12. Prioridades sugeridas pelo analista

| Configuração | 2021–jun/2025 | jul/2025–nov/2026 |
|---|---|---|
| XAU Moderate M30 | −0,024R | +0,186R |
| XAU SmartGrid H1 | +0,024R | +0,126R (59 operações) |
| XAU Trend H1 | −0,036R | +0,307R |
| BTC Trend H1 | −0,053R | +0,227R |
| BTC SmartGrid H1 | −0,028R | +0,092R |

Todas melhoraram no período recente, mas só a XAU SmartGrid não perdeu no anterior, e quase no zero. Ficam em `Presets/Estudo`.

## 13. Mudanças da V1.10

| Arquivo e função | Mudança | Justificativa | Antes → depois | Decisão |
|---|---|---|---|---|
| `Signals.mqh` `SetupImpulse` | Nova estratégia F | Movimentos fortes em H4 tendem a continuar no Bitcoin | Não existia → +0,26R, +0,23R e +0,03R nos três períodos | Manter |
| `Risk.mqh` `FinalStop` e `BuildPlan` | Stop de 2 ATR, sem alvo | Deixar os ganhos grandes correrem | Parte da F | Manter |
| `Basket.mqh` `Trailing` | Trailing de 3 ATR com ATR da entrada | Mesma regra testada | Parte da F | Manter |
| `Inputs.mqh` | Padrão passa de M5 com 5 estratégias para H4 só com a F | As outras não mostraram vantagem | BTC Scalping M5: −0,066R → F: +0,225R (2021–jun/2025) | Manter |
| `Inputs.mqh` | 4 parâmetros `InpImpulse*` | Necessários para a F | 219 → 223 | Manter |
| `Presets/` | `BTC_Impulso_H4` novo; 14 antigos em `Estudo/` | Evitar uso por engano | — | Manter |
| `tests/host.cpp` `checkStops` | Execução no nível | Erro do simulador | F de 2018 a 2020: +0,153R → +0,250R | Manter |
| `tools/analisar.py` | Sharpe, Sortino, recuperação, sequências, MFE/MAE, ano, trimestre e curva | Item 11 | — | Manter |
