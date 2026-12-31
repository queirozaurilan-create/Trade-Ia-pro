# T046 · Encerrada na rodada 3, decisão do Aurilan

- **Código:** V1.78, `3fb2910`. **Parecer final do Codex:** `5f32201`, não aprova ligar ordens, nem em demo.
- Conferi os três pontos lendo o código. Não rodei teste novo para eles.

| Ponto do Codex | Conferido | Quando acontece |
|---|---|---|
| A. Pico da sessão que não foi gravado deixa de bloquear no segundo preço do mesmo segundo | **Procede** | O MT5 falha ao gravar uma variável dele, no segundo exato de um pico novo |
| A2. Um gráfico calcula com pico menor que o do outro | **Procede**, até a releitura do segundo seguinte | Dois gráficos com proteção por sessão |
| B. Queda, ou falha ao gravar a data, na virada do dia mede o dia de novo | **Procede**, já admitido na rodada 2 | Queda ou falha nesse instante |
| B2. Outro gráfico pode enviar ordem no meio dessa virada que falhou | **Procede** pela leitura | Dois gráficos, mais falha ao gravar a data |
| C. Cotação até 30 min à frente do servidor solta antes | **Procede**, em até 30 min | Hora da cotação errada |

## Divergência
O Codex classifica os três como graves. Eu classifico como raros: A e B pedem uma falha do MT5 num instante exato, e A2 e B2 só existem com dois gráficos. O robô pronto roda em um. Nenhum deles muda o stop, o lote, o limite de 3% por cesta ou a emergência. Isso é leitura, não medição.

## Opções
1. Usar a V1.78 na demo em um gráfico só e corrigir A, B e C em tarefa nova.
2. Deixar em SÓ ANÁLISE até a correção. É o que o Codex recomenda.
