# V1.75: confirmação do M1 um pouco mais solta no preset de grid

Pedido do Aurilan em 31/12/2026: na demo dele, um sinal de nota 92 não entrou porque o preço disparou antes da confirmação. Só conta demo.

- Parâmetro novo `InpRefineMaxRunATR`: quanto o preço pode andar sem o M1 confirmar. Antes era 0,8 fixo.
- `BTC_Fogo_GRID` e o robô pronto usam **1,2**. Todos os outros presets continuam em 0,8.
- A confirmação do M1 continua obrigatória. Risco e travas iguais aos da V1.74.

## Medido, banca de US$ 2.342, 9 períodos de 28 dias
- 1,2 terminou com mais dinheiro que 0,8 em **6 de 9** (4 de 6 nas datas que não serviram para escolher).
- Tirar a confirmação de vez não ajudou: pior em 4 de 6 comparações (bancas de US$ 300 e US$ 2.342).
- **Mesmo com 1,2, terminou no prejuízo em 6 de 9.** Saldo final entre US$ 1.202 e US$ 2.583.
- O número de operações quase não muda.

Números: `colaboracao/resultados/T045_confirmacao_m1.txt`.

## Verificação
- **Bateria completa em andamento.**
