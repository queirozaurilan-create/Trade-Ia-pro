# V1.76: proteção do lucro por sessão no preset de grid

Pedido do Aurilan em 31/12/2026: a V1.75 ganhou US$ 36,16 na demo, protegeu o lucro e ficaria parada até a virada do dia. Só conta demo.

- Parâmetro novo `InpProfitLockScope`: 0 = por dia, como sempre foi; 1 = **por sessão**.
- `BTC_Fogo_GRID` e o robô pronto usam por sessão. Todos os outros presets continuam por dia.
- Ao começar outra sessão, a trava de lucro solta e a conta recomeça do patrimônio daquele momento. Horário de Fortaleza, no inverno do hemisfério norte: Ásia 21h, Londres 5h, Nova York 10h. Depois das 19h e no fim de semana só solta às 21h, na virada do dia.
- Não mudou: 3% por cesta, 15% de perda no dia, 25% na semana, 50% de queda, pausa após 4 perdas.
- A trava é da conta toda. Não use junto com presets de proteção por dia na mesma conta.

## Medido, US$ 2.342, 9 períodos de 28 dias, preço real, sem filtro de notícias
| Proteção | Prejuízo | Saldo final médio | Bateu 50% de queda |
|---|---|---|---|
| Por dia (V1.75) | 6 de 9 | US$ 1.952 | 0 de 9 |
| **Por sessão (V1.76)** | **8 de 9** | **US$ 1.864** | **1 de 9** |
| Por operação (só teste) | 9 de 9 | US$ 1.490 | 4 de 9 |

**Por sessão opera mais e foi pior que por dia em 7 de 9.** É escolha do Aurilan, para a demo. Números: `colaboracao/resultados/T045_confirmacao_m1.txt`.

## Verificação
Bateria completa em andamento.
