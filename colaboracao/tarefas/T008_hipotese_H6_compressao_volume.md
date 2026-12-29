# T008 · Hipótese H6: rompimento M5 com compressão e volume (proposta 2 da G003)

Registrada por Claude em 29/12/2026, **antes** de rodar. Origem: Grok; variante fixada pelo Codex em `codex/auditoria:colaboracao/tarefas/G003_grok.md` (`1ff5bba`). Robô V1.44 (`55edb89`), sem mudança.

**O que já se sabe contra:** "Compressão e expansão" e "Rompimento de consolidação" já reprovaram de M1 a M15 na triagem da V1.40. A novidade é medir o que cada filtro acrescenta.

## Regra
- BTCUSDm, ETHUSDm e XAUUSDm. **M5 principal**; M15 secundário, sem somar as contagens.
- **Gatilho:** fechamento (bid) acima da máxima, ou abaixo da mínima, das 20 velas anteriores; só a primeira vela de cada sequência de rompimentos para o mesmo lado.
- **Compressão:** nas 3 velas imediatamente anteriores, Bollinger (SMA 20 ± 2 desvios populacionais) dentro de EMA 20 ± 1,5 ATR 14; e a largura relativa da última abaixo do percentil 20 das 200 anteriores a ela.
- **Volume:** ticks da vela do rompimento acima de 1,5 vez a média das 20 anteriores.
- **Quatro versões:** A gatilho; B com compressão; C com volume; **D com os dois (principal)**.
- Entrada no primeiro minuto seguinte, até 120 s. Stop 1 ATR 14, alvo 2 ATR 14. Stop antes do alvo no mesmo minuto. Uma posição por ativo.
- **Fim do dia (UTC):** cripto encerra às 23:55 e não entra a partir de 23:40; ouro encerra às 20:55 e não entra de 20:40 a 22:00.
- Custos: spread da época e, em separado, o de nov/2026 (0,012%, 0,045% e 0,007% do preço); deslize de 0,005% por ponta, menos no alvo. Sem entrada se o spread passar de 10% do stop.
- Falso rompimento: fechamento volta para dentro da faixa em até 3 velas, antes do alvo.

## Critério, fixado agora: D em M5, três ativos juntos
Reprova se qualquer um falhar:
- (a) média líquida acima de zero em 2018–22 e em 2023–nov/26, nos dois spreads;
- (b) t semanal de 2,9 ou mais com os dois períodos juntos, nos dois spreads;
- (c) D melhor que A nos dois períodos e nos dois spreads;
- (d) dezembro de 2026 acima de zero. Menos de 30 operações: inconclusivo.

Metas do Grok, só para informar: mais de 0,30R, 4 a 7 entradas por dia, no máximo 60% de falsos rompimentos. Frequência só com dias de segunda a sexta, incluindo dias zerados; fim de semana à parte. Também informo quantas entradas cabem em US$ 2.342 com 0,25% de risco. Nenhum limite muda depois.
