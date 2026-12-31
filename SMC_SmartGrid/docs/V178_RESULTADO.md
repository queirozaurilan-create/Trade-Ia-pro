# V1.78: proteção do lucro por sessão, corrigida

Pedido do Aurilan em 31/12/2026: a V1.75 ganhou US$ 36,16 na demo, protegeu o lucro e ficaria parada até a virada do dia. Só conta demo.

- Parâmetro novo `InpProfitLockScope`: 0 = por dia, como sempre foi; 1 = **por sessão**.
- `BTC_Fogo_GRID` e o robô pronto usam por sessão. Todos os outros presets continuam por dia.
- Ao começar outra sessão, a trava de lucro solta e a conta recomeça do patrimônio daquele momento. Horário de Fortaleza, no inverno do hemisfério norte: Ásia 21h, Londres 5h, Nova York 10h. Depois das 19h e no fim de semana só solta às 21h, na virada do dia.
- Não mudou: 3% por cesta, 15% de perda no dia, 25% na semana, 50% de queda, pausa após 4 perdas.
- A trava é da conta toda. A diária só solta na virada do dia; a de sessão, na sessão seguinte ou na virada do dia.

## Medido na V1.76, US$ 2.342, 9 períodos de 28 dias, preço real, sem filtro de notícias
| Proteção | Prejuízo | Saldo final médio | Bateu 50% de queda |
|---|---|---|---|
| Por dia (V1.75) | 6 de 9 | US$ 1.952 | 0 de 9 |
| **Por sessão (V1.76)** | **8 de 9** | **US$ 1.864** | **1 de 9** |
| Por operação (só teste) | 9 de 9 | US$ 1.490 | 4 de 9 |

**Por sessão opera mais e foi pior que por dia em 7 de 9.** É escolha do Aurilan, para a demo. Números: `colaboracao/resultados/T045_confirmacao_m1.txt`.

## O que mudou desde a V1.76
Só a trava e a virada de dia, semana e sessão. Achados do Codex, T046, rodadas 1 e 2:
- trava de sessão separada da diária;
- falha de leitura não parece mais dia ou sessão nova;
- a referência é gravada antes de soltar a trava, e enquanto a virada não termina nada abre;
- o pico só sobe, mesmo com dois gráficos gravando juntos;
- cotação com hora adiantada não vira o dia.

## Verificação
- MetaEditor real, código `3fb2910`: 0 erros, 0 avisos, nos dois robôs (CI 52964829269).
- Simulador: **606 de 606**. Presets antigos: 5.307 operações idênticas às da V1.48; 24 testes de presets iguais aos da V1.61.
- Os cinco cenários novos da V1.78 falham na V1.77 e passam na V1.78.
- Regra do vídeo contra o segundo programa: 0 diferenças em 50 sorteios; casos de mesa, 27 de 27.
- Falta: MT5 real e a rodada 3 do Codex. Codex, Meta e Copilot não aprovam ligar ordens.

A hora do Windows precisa estar no automático: o fuso do servidor é calculado por ela.
