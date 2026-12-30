# V1.74: teste de fogo com US$ 30

Pedido do Aurilan. **Preparado para conta demo.** A conta real continua bloqueada de fábrica.
Inclui as correções da V1.73, que não chegou a ser entregue ([V173_RESULTADO.md](V173_RESULTADO.md)).

## O que é
- Dois presets novos, só BTC: `BTC_Fogo_Video_30` (gráfico M1) e `BTC_Fogo_30` (gráfico M5, todos os motores antigos).
- **10% de risco por operação.** Com 1% e US$ 30, em 3 meses de preço real o robô não abriu nenhuma: o menor lote da corretora já arrisca mais que isso.
- Não há saldo mínimo nem limite de número de operações. Grid desligado, sem martingale, sempre com stop.
- O robô para se a conta cair 50% (cerca de US$ 15). Notícias, spread e as outras proteções continuam.
- O limite do parâmetro `InpRiskPercent` subiu de 5 para 10. Os presets antigos não mudaram.

## O que esperar
`BTC_Fogo_30` em preço real da Exness, 10 períodos de 28 dias que se sobrepõem, sem filtro de notícia:

- **Perdeu em 9 de 10.** Saldo final entre US$ 16,25 e US$ 35,29. Um período bateu a trava de 50%.
- Cerca de 1 a 2 operações por dia.
- Soltar a proteção do lucro do dia para operar mais foi testado e **rejeitado**: 10 de 10 perderam metade e travaram em 3 a 13 dias.
- Em algumas entradas o risco medido passou de 10% (até 11,32%).

A regra do vídeo **nunca foi medida em preço real**.

Com os dois gráficos na mesma conta, a regra do vídeo abriu 0 operações no simulador: quando os motores antigos ganham, a proteção do lucro do dia para a conta toda. Para testar tudo de verdade, use **duas contas demo de US$ 30**, um preset em cada.

Números: `colaboracao/resultados/T045_fogo_30_dolares.txt`.

## Verificação
- MetaEditor real, código `d34d66b`: compilou sem erro.
- **Bateria completa em andamento.** Os cenários do teste de fogo já passaram.
