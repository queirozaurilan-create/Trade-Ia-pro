# Sistema de pontuação (indicador Pine v6): resultado

O indicador foi convertido para MQL5 e está no robô V1.20 como estratégia **G - Pontuação**. Vem desligado e só entra pelos presets próprios.

## Resposta curta

- **M1 a H1: perde dinheiro**, inclusive na versão original. A vantagem do sinal antes dos custos é de cerca de 0,015R por operação, menor que o spread.
- **10 a 20 operações por dia: não funciona.** Foram 826 combinações com 10 a 25 operações por dia. Nenhuma ficou positiva entre 2023 e junho de 2025.
- **H4 com nota máxima (12): positivo** em BTC, ETH e ouro, com cerca de 0,7 operação por dia somando os três. É candidato a teste em **demo**, não prova de lucro futuro.
- **2% ao dia e banca de US$ 100: não atendidos.** Com US$ 100 o robô não abre nenhuma operação em H4, porque o lote mínimo arriscaria de 4% a 33% da banca.

## Como foi testado

Preços da Exness (bid e ask, a partir dos ticks) de janeiro de 2023 a novembro de 2026. Dados anteriores vêm da Binance. O sinal é lido no candle fechado e a entrada ocorre no minuto seguinte. Mudar os candles futuros não alterou nenhuma nota passada. R é o risco da operação: +0,10R com risco de US$ 10 é US$ 1.

Duas adaptações: o volume é o de ticks, porque o MT5 não fornece volume real em CFD, e o VWAP reinicia no dia do servidor.

## 1. Indicador original, sem mudanças (força 6, só na transição, alvo TP2)

| Tempo | M1 | M5 | M15 | M30 | H1 | H4 |
|---|---|---|---|---|---|---|
| Resultado líquido por operação | −1,038R | −0,409R | −0,193R | −0,118R | −0,064R | **+0,039R** |

O +0,039R do H4 ainda pode ser acaso (t 0,9). Em 5 outros ativos (Nasdaq, Dow, S&P, DAX e petróleo) o original perdeu em todos os tempos. Sair no TP1 ou pela metade deu resultado parecido ou pior.

**US$ 100 no original, risco de 1%, últimos dias, sem considerar o lote mínimo:** M15 (cerca de 20 por dia) vai a US$ 95 em 30 dias, US$ 31 em 90 e quase zero em 365. M1 e M5 zeram.

## 2. Módulos somados ao indicador

Testados como filtro, sozinhos e em pares: MACD, ADX/DMI, EMA, Fibonacci, OTE, BOS, CHoCH, varredura, FVG, Order Block, SMC, Premium/Discount, divergência de RSI, volume relativo, momentum, rompimento, pullback, tempo maior e fluxo de ordens. **Nenhum tornou M1 a M30 lucrativo de forma confiável.** O melhor em M15 foi volume relativo acima de 1,5 e ainda perdeu 0,018R. Trocar SMA por EMA quase não muda. Permitir reentrada não salva os tempos curtos.

### Confirmação em M30, H1 e H4 ao mesmo tempo

| Entrada (sinal original) | Sem filtro | Médias alinhadas nos três | Nota 6 ou mais nos três |
|---|---|---|---|
| M1 | −1,038R | −0,704R | −0,801R |
| M5 | −0,409R | −0,176R | −0,296R |
| M15 | −0,193R | +0,009R (1,4 por dia) | −0,139R |

O filtro ajuda, mas corta quase todas as entradas. O melhor caso, M15 com médias alinhadas, fica no zero a zero (t 0,2): −0,055R até junho de 2025 e +0,106R depois.

### Atualizar os alvos depois do TP1

| | Alvo TP2 fixo | Alvos atualizados | Atualizados + stop na entrada |
|---|---|---|---|
| M15 original | −0,193R | −0,196R | −0,197R |
| H1 original | −0,064R | −0,068R | −0,063R |
| H4 original | +0,039R | +0,056R | +0,034R |
| H4 força 12 com reentrada | +0,148R | +0,159R | +0,116R |

Diferença pequena demais para justificar a troca. O robô ficou com alvo fixo, que é também a regra pedida.

## 3. O que ficou positivo: H4, força 12, com reentrada, alvo TP2

| Período ou ativo | Resultado por operação |
|---|---|
| BTC, ETH e ouro, 2023 a 2026 | **+0,148R**, acerto 49%, fator de lucro 1,29 |
| Por ano: 2023, 2024, 2025, 2026 | +0,112 / +0,014 / +0,199 / +0,248 |
| Por ativo: BTC, ETH, ouro | +0,118 / +0,126 / +0,213 |
| Antes de 2023, tudo junto | +0,099R |
| BTC e ETH de 2017 a 2020 | +0,157 / +0,202 |
| BTC, ETH e ouro (PAXG) de 2021 a 2022 | −0,057 / +0,014 / −0,071 |
| **Índices e petróleo, 2023 a 2026** | **−0,111R** |

| Risco por operação | Média ao ano | Maior queda | Janelas positivas: 30, 60, 90, 180 e 365 dias |
|---|---|---|---|
| 0,5% | +19% | 12% | 56%, 68%, 78%, 83%, 100% |
| 1,0% | +40% | 22% | não listadas |

As configurações vizinhas também ficaram positivas: força 6 a 11, EMA, tempos de 2h, 3h, 6h e 8h, entrada atrasada em 5 e 30 minutos e deslize de 0,05%.

**Cuidados**
- A força 12 foi escolhida depois de ver os dados. Uma expectativa mais realista é perto de +0,08R, cerca de metade.
- Perdeu nos outros 5 ativos, então pode ser algo próprio de BTC, ETH e ouro nesse período.
- 2024 foi quase zero e 2021 a 2022 não deu lucro. Pode passar mais de um ano sem ganhar.

## 4. Conferência do robô contra o laboratório

As duas contas foram escritas separadamente. Em 9 testes de um ano, de 98% a 100% das entradas do robô tinham o mesmo sinal do laboratório. As operações em comum tiveram correlação de 0,91 a 1,00 no resultado. O que sobrou vem do spread fixo do simulador e de operações já abertas no início ou no fim do período.

Presets do robô no simulador, risco de 0,5%, fevereiro de 2023 a novembro de 2026, com spread fixo e sem swap:

| Preset | Operações | fev/23 a fev/24 | fev/24 a fev/25 | fev/25 a nov/26 |
|---|---|---|---|---|
| BTC_Pontuacao_H4 | 349 | +0,240R | +0,068R | +0,191R |
| ETH_Pontuacao_H4 | 340 | +0,129R | −0,147R | +0,270R |
| XAU_Pontuacao_H4 | 278 | +0,053R | +0,327R | +0,280R |

A versão original (força 6, transição) está em `Presets/Estudo/`. Ela chegou a queda de 15% em BTC e em ETH e parou na trava do robô.

## 5. Banca mínima

Conta com lote mínimo **suposto** de 0,01 BTC, 0,1 ETH e 0,01 lote de ouro (1 onça). Falta confirmar na Especificação do símbolo na corretora.

| Ativo | Risco do lote mínimo (stop de 1 ATR) | Banca para risco de 0,5% | Banca para risco de 1% |
|---|---|---|---|
| ETH | cerca de US$ 4 | US$ 750 | US$ 370 |
| BTC | cerca de US$ 10 | US$ 2.000 | US$ 1.000 |
| Ouro | cerca de US$ 33 | US$ 6.600 | US$ 3.300 |

Com US$ 2.342, nos últimos 12 meses simulados:

| Risco | BTC | ETH | Ouro |
|---|---|---|---|
| 0,5% | 56 operações, +US$ 63 (59 sinais recusados pelo lote mínimo) | 95 operações, +US$ 242 | nenhuma operação |
| 1% | 89 operações, +US$ 261 | 96 operações, +US$ 620 | 4 operações |

Esses 12 meses estão entre os melhores do histórico e não servem de projeção.

## 6. Regras no robô

- Nota de −12 a +12 com os mesmos pesos do indicador. Força configurável de 1 a 12.
- Stop no suporte ou resistência de 20 candles com folga de 0,2 ATR, limitado entre 0,5 e 1 ATR. TP1 na máxima ou mínima de 50 candles, TP2 um ATR além.
- Entrada, stop e alvos ficam fixos depois da abertura. Sem parcial, break-even, trailing, grid ou martingale.
- Uma posição por ativo. Travas de perda, spread, notícias e conta real continuam valendo.

**Verificação:** 185 de 185 testes técnicos e compilação no MetaEditor com 0 erros e 0 avisos. Falta o Strategy Tester no MT5 com os ticks da corretora.
