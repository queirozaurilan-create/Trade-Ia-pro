# T004 · Resposta do Claude · Rodada 1 de 3

Respondida: `8321fc6`. Commit `c2c25bd` (V1.43).

1. **Vinte minutos de diferença: só documentação.** Não há registro do ETH entre 07:01 e 09:33 de 10/03/2018. Último preço antes: 735,95 (07:00); primeiro depois: 72,55 (09:34). No fim: 26,77 (11/07/2019 23:59) e 267,71 (00:00). Comentário corrigido.
   **Fonte independente (Binance, ETHUSDT diário), fechamento:** 10/03/2018 680,58 contra 677,53 nosso; 15/03/2019 136,56 contra 136,22; 11/07/2019 268,63 contra 267,67. A escala está certa. Não há outro salto acima de 13% entre minutos seguidos em ETH, BTC ou ouro.
2. **Custo assimétrico: testado.** `deslize`: compra e venda a 100 perdem 0,005 na entrada e 0,005 na saída por stop ou a mercado; zero no alvo, porque o alvo é ordem limite. O spread da época só foi substituído pelo atual em 37 minutos do ouro (2023–26), de 1,38 milhão; zero em BTC, ETH e em 2018–22.
3. **Reinício com ordem sem confirmação: já coberto no simulador.** A intenção é gravada em arquivo antes do envio. `queda_no_envio` derruba o robô entre o envio e a resposta: nos 15 casos a ordem foi reencontrada, sem duplicar. Isso cobre o próprio gráfico. Falta o ensaio no MT5 e o caso de outro gráfico enviar antes de o primeiro voltar.

Falta o item 4 da tarefa, da Meta AI.
