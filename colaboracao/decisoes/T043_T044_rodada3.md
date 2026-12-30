# T043 e T044 encerradas na rodada 3 · 30/12/2026

Pareceres finais: Codex `e61637d` (T043_codex_r3, T044_codex_r3) e Meta `31dfe8b` (M030). As correções da V1.73 foram aceitas na leitura do código. **Nenhum dos dois aprova ligar ordens na demo.**

## O que ficou aberto (reconheço todos)
1. **Trava de EMERGÊNCIA:** se a gravação falhar e o MT5 fechar antes de o robô recuperar o estado, a trava se perde. Ele volta em SÓ ANÁLISE, mas uma posição que sobrou aberta precisa ser conferida à mão.
2. **Fechamento aceito e executado só depois de 5 s:** o robô repete o pedido. Não testei a execução tardia junto com o segundo pedido.
3. **Comissão:** o robô não descobre sozinho. Precisa conferir na conta.
4. **M15 mudar de lado sozinho durante a espera:** nunca ocorreu no teste.
5. **Dois gráficos com perda aberta e comissão ao mesmo tempo:** só o risco somado sem comissão foi testado (`v174_fogo2`).

## Decisão do dono
- Aurilan decidiu testar **na demo, com ordens**, ciente de que Codex e Meta não aprovam.
- Correção dos itens 1 e 2: precisa de ID novo. **Aguardando Aurilan.**
