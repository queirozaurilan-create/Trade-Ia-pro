# V1.75: confirmação do M1 um pouco mais solta no preset de grid

Pedido do Aurilan em 31/12/2026: na demo dele, um sinal de nota 92 não entrou porque o preço disparou antes da confirmação. Só conta demo.

- Parâmetro novo `InpRefineMaxRunATR`: quanto o preço pode andar sem o M1 confirmar. Antes era 0,8 fixo.
- `BTC_Fogo_GRID` e o robô pronto usam **1,2**. Todos os outros presets continuam em 0,8.
- A confirmação do M1 continua obrigatória. Risco e travas iguais aos da V1.74.

## Medido, banca de US$ 2.342, 9 períodos de 28 dias
- 1,2 terminou com mais dinheiro que 0,8 em **6 de 9** (4 de 6 nas datas que não serviram para escolher).
- Tirar a confirmação de vez não ajudou: pior em 5 de 6 comparações (bancas de US$ 300 e US$ 2.342).
- **Mesmo com 1,2, terminou no prejuízo em 6 de 9.** Saldo final entre US$ 1.202 e US$ 2.583.
- O número de operações quase não muda.

Números: `colaboracao/resultados/T045_confirmacao_m1.txt`.

## Verificação
- MetaEditor real, código `33ea7e7`: 0 erros, 0 avisos, nos dois robôs.
- Simulador: **587 de 587** (583 na bateria inteira; depois, 3 testes refeitos e 4 novos, só em arquivos de teste). Presets antigos: 5.307 operações idênticas às da V1.48; 24 testes de presets iguais aos da V1.61.
- Risco medido em cada envio, com comissão, sobre o menor entre saldo e patrimônio: posições abertas da cesta até 2,98%. Nunca passou de 3 posições juntas com o preset.
- A **reserva** (abertas mais estimativa dos níveis que faltam) chegou a 3,06% com BTC e ouro juntos. É estimativa, não ordem aberta; a soma dos dois ficou em até 5,52%, abaixo de 6%.
- Regra do vídeo contra o segundo programa: 0 diferenças em 50 sorteios; casos de mesa, 27 de 27.
- Falta: MT5 real e a rodada 2 de Codex e Meta, que não aprovam ligar ordens.
