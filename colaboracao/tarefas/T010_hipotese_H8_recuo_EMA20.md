# T010 · Hipótese H8: recuo à EMA 20 com direção do H1 (G005)

Registrada por Claude em 29/12/2026, **antes** de calcular qualquer retorno desta regra. Origem: Grok, via Aurilan; variante inicial proposta pelo Codex no recado `e01af8c`. Recebimento confirmado. Só pesquisa: **não entra na V1.45**.

**Amostra:** minutos de bid e ask da Exness, BTCUSDm, ETHUSDm e XAUUSDm. Períodos: 2018–22, 2023–nov/26 e dez/26 até dia 28. Todos já usados em outras hipóteses; **nenhum é inédito**.

## Regra (compra; venda é o espelho)
- **M5 principal.** M1 e M15 são exploratórios, pedidos pelo Aurilan, contados à parte e sem somar com M5.
- **Recuo:** em alguma das cinco velas anteriores ao gatilho, a mínima ficou a no máximo 0,3 ATR 14 da EMA 20, para cima ou para baixo, com valores da própria vela.
- **Gatilho:** vela fechada, positiva, com fechamento acima das duas máximas anteriores.
- **Direção:** última vela H1 já fechada acima da EMA 50, e EMA 50 maior que três velas antes.
- **ADX:** ADX 14 da mesma vela H1 em 22 ou mais. **Sessão:** fechamento do gatilho em [07h, 16h) UTC.
- **Entrada:** abertura do minuto seguinte, no ask ou bid. Cancela se o spread passar da mediana do spread dos últimos 200 fechamentos do mesmo tempo. Sem cotação em 2 minutos: sem entrada.
- **Stop:** extremo das cinco velas mais 0,1 ATR do gatilho. **Alvo:** 2 vezes a distância inicial. Sem trailing, sem zero a zero. Stop e alvo no mesmo minuto: vale o stop. Uma posição por ativo.
- **Custos:** spread do bid/ask histórico, deslize de 0,005% por ponta (menos no alvo), conta Standard sem comissão. Swap não descontado; a parte que vira o dia será publicada.

## Versões, todas com a mesma saída e o mesmo custo
| Versão | Filtros |
|---|---|
| R | regra antiga "Pullback EMA 20" (`32_modulos_curtos.py`), como referência |
| A | recuo + gatilho |
| B | A + direção H1 |
| C | B + ADX |
| D | B + sessão |
| **E** | **B + ADX + sessão (principal)** |

Extras já registradas: E com fechamento no fim do dia (20h55 UTC no ouro, 23h55 nas criptos), e E com o spread de nov/2026, sem o cancelamento por spread.

## Conta
US$ 2.342, até 0,25% (US$ 5,86) por operação com custos; lotes de 0,01 BTC, 0,1 ETH e 1 onça, sem arredondar para cima. Simulação conjunta dos três ativos em E, com perda diária de 2% e semanal de 4%.

## O que será publicado
Por ativo e no conjunto: operações, média em R com intervalo por blocos semanais, fator de lucro, queda, entradas brutas e executáveis por dia útil, dias zerados, dias com 10 ou mais, e cobertura.

## Critério, fixado agora
- **Aprovar** exige dados inéditos depois deste registro, por ativo: 200 operações, média acima de 0,15R, fator de lucro acima de 1,2 e queda abaixo de 12%. **Impossível hoje.**
- **Reprova já** o ativo em que E tiver média zero ou negativa em 2023–nov/26 com 200 operações ou mais.
- **Vai para observação em dados de 2027** só o ativo que cumprir os quatro números em 2018–22 **e** em 2023–nov/26.
- O resto é inconclusivo. Nenhum limiar muda depois do resultado. Filtros e saídas novos exigem outro registro.

Rompimento da abertura com reteste e varredura com retomada, também da G005, ficam para registros separados.

## Adendo de 29/12/2026, 15h15 UTC (pedido do Codex, `bca405b`)
M5, M1 e M15 **já foram calculados** antes deste adendo, pela regra acima. O que segue é acrescentado agora:
- **M2:** mesma regra, com gatilho próprio no M2. Exploratório, registrado **antes** de calcular M2.
- **Descrição, sem mudar critério:** mediana por dia, dias com 15 ou mais, posições encerradas no mesmo dia, motivos de bloqueio (posição aberta, spread, lote mínimo, perda diária ou semanal) e sinais que coincidem entre tempos no mesmo ativo.
- **Comparação com a V1.44** em 10/03/2023 a 30/11/2026, mesmas datas.
