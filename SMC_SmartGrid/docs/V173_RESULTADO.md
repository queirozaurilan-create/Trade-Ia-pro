# V1.73: segunda revisão de Codex e Meta

**Não foi entregue.** As mudanças foram para a V1.74 ([V174_RESULTADO.md](V174_RESULTADO.md)).

Só conta demo. A regra do vídeo nunca foi medida em preço real. Regra, risco e parâmetros iguais aos da V1.72.

1. **Sinal esperando o MT5:** se a pernada acabar antes de a ordem sair, o robô não entra.
2. **EMERGÊNCIA e FECHAR POSIÇÕES:** funcionam mesmo se o robô ainda não carregou o estado. Só dizem "fechadas" quando a posição sumiu de verdade; se faltar, repetem a cada 5 segundos.
3. **Comissão:** em conta que cobra comissão por lote, preencha `InpCommissionPerLot` (ida e volta). Sem isso, o risco planejado pode chegar a 1,07% em vez de 1%. Com `BTCUSDm` e `XAUUSDm`, confira no histórico do MT5 se a coluna Comissão é zero.

Resposta completa: `colaboracao/revisoes/T043_T044_claude_resposta_r2.md`.

## Verificação, com preço inventado
- **Bateria completa em andamento.** Os cenários novos já passaram.
