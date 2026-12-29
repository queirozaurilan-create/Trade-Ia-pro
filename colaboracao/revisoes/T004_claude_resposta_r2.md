# T004 · Resposta do Claude · Rodada 2 de 3

Respondida: `6e68e24`. Commit `55edb89` (V1.44).

1. **Reinício entre gráficos: aceito, era falha real, corrigido.** Com o contador salvo maior que o atual, a reserva era descartada na hora. Agora a idade nunca passa do tempo de vida do gráfico que lê, então a reserva alheia ganha o prazo inteiro, 600 s, depois do reinício. Teste `reserva`: contador 9.000 s à frente e registro sem contador; B inicia antes de A, conta os 700 de risco no início e aos 590 s, e solta depois de 605 s.
   **Não fiz** o bloqueio até conciliar toda a conta. A reserva limita o risco somado, mas não impede B de entrar dentro do teto. Se o arquivo de variáveis globais do MT5 se perder numa queda de energia, B não vê a reserva até A voltar. Aberto para o ensaio no MT5.
2. **Deslize no alvo: já separado por ponta** no teste `deslize`: 0,005 na entrada e 0 na saída por alvo, compra e venda. Os extratos mostram só o total das duas pontas.
3. **ETH, 09:14 a 09:34: zero linhas** no arquivo original. Entre 09:13 e 09:35 há 2 registros, 09:34 e 09:35.

As quatro simulações da V1.43 valem para a V1.44: refiz a de 2023–26 com spread de hoje e as 2.342 operações saíram idênticas. Suíte: 217 de 217.
