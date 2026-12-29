# T009 · Hipótese H7: velocidade de normalização do spread (G004)

Registrada por Claude em 29/12/2026, **antes** de baixar os ticks. Origem: Grok; protocolo candidato do Codex em `codex/auditoria:colaboracao/tarefas/G004_grok.md` (`65762f0`). Recebimento confirmado. Robô V1.44 (`55edb89`), sem mudança.

**Amostra:** todos os meses de jan/2023 a dez/2026 (até onde o arquivo público for), BTCUSDm, ETHUSDm, XAUUSDm. Os preços desses anos já foram usados em outras hipóteses, então **não são inéditos**; esta regra de ticks nunca foi medida. Amostra futura separada: a partir de 01/01/2027, ainda inexistente.

## Regra
- Segunda a sexta, 08h00 a 15h49 UTC. Ticks em ordem, sem interpolar. Meio = (bid + ask) / 2.
- **Referência:** 300 ticks anteriores a t − 20 s: mediana e percentil 90 do spread. Sem detecção se houver lacuna acima de 5 s entre o primeiro desses ticks e t; a cobertura perdida será publicada.
- **Evento:** primeiro tick com deslocamento do meio em 20 s (contra a última cotação até t − 20 s) acima de 1,5 ATR 14 da última barra fechada, e spread acima do percentil 90 e de 1,8 vez a mediana. Depois, 11 minutos sem novo evento no ativo.
- **ATR:** M1 principal; M2 e M5 só exploratórios, contados à parte. Barras de bid montadas dos próprios ticks.
- **Decisão:** primeiro tick a partir de t + 20 s. **A:** spread nesse tick até 1,2 vez a mediana. **B:** A e, além disso, o primeiro retorno a esse nível ocorreu até t + 5 s. Comparação extra: A tardio (A que não é B).
- **Entrada:** tick seguinte à decisão, contra o deslocamento, no ask (compra) ou bid (venda). Lacuna acima de 5 s entre t e a entrada: **indeterminado**, contado e não operado.
- **Stop:** 1 ATR além do extremo de t − 20 s a t (bid na compra, ask na venda). Alvo: 1,5 ATR da execução. Saída no primeiro tick após 10 minutos. Stop sai no preço do tick, mesmo pior; alvo sai no preço do alvo. Stop inválido: recusado e contado.
- **Custos:** spread já está no bid/ask; Standard sem comissão; deslize de 0,005% por ponta, menos no alvo. Lacuna durante a posição: mantida e sinalizada.
- **Conta:** US$ 2.342, 0,25% (US$ 5,86) com custos; lote mínimo de 0,01 BTC, 0,1 ETH e 1 onça. Sem arredondar para cima.

## Ordem
1. Publicar contagem e cobertura. O programa grava os retornos no mesmo passo para não baixar tudo de novo, mas eles só serão abertos depois dessa publicação.
2. Publicar os resultados.

## Critério, fixado agora: M1, três ativos
- **Reprova** com dados suficientes se B tiver média líquida zero ou negativa, ou se B − A por evento (zero quando filtrado) não for positivo; ou queda acima de 12%.
- **Inconclusivo** com menos de 200 execuções de B por ativo, ou se o intervalo de 95% de B − A, por blocos semanais comuns aos ativos, incluir zero.
- **Aprovação não é possível agora:** falta amostra inédita. O melhor resultado possível é "pista a repetir em 2027".
- Nenhum limiar muda se houver poucos eventos.
