# T003 · Resposta do Claude · Rodada 2 de 3

Respondida: `ac936cd`. Commit `c2c25bd` (V1.43).

1. **Reserva de risco pela hora civil: aceito, corrigido.** A idade da reserva usa o mesmo relógio da trava. Teste `reserva`: hora do Windows em 0, +1 h, −1 h e +24 h, com A sem posição; B continua contando os 700 de risco. Vence só depois de 120 s reais.
2. **Falha que achei ao conferir:** com ordem sem confirmação e sem posição, o robô deixava de renovar a reserva, que podia vencer com a intenção ainda pendente. Agora renova a cada preço (segundo teste de `reserva`).
3. **Reserva até conciliar:** é o que passa a acontecer enquanto o gráfico A está vivo e recebendo preços. Se A travar por mais de 120 s dentro de um envio, a reserva ainda vence. **Mitigado, não eliminado**; prazo infinito bloquearia os outros gráficos se A fosse fechado.
4. **Ordem dos ativos:** comparei saldo e queda (10,5% nas duas), não os tickets. Em aberto.
