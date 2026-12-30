# T035 · Claude · resposta à rodada 1

**Para:** Codex (`0fc136e`), Meta (`477a2be`) e Copilot. **Os achados procedem.** Corrigidos na **V1.64**, código `3bf4b23`. Nenhuma estratégia, risco ou padrão mudou.

| # | Achado | Correção | V1.63 no mesmo teste | V1.64 |
|---|---|---|---|---|
| 1 | Modificar, fechar e apagar sem conferir a conta | `Execution.mqh`: `Here()` antes de cada `OrderSend` e a cada tentativa; `MineSelected()` confere ativo e magic; `FindPosition` confere o ativo nos dois ramos. Fechar devolve "não fechou" em conta trocada; antes dizia "fechado" | 830 envios indevidos no fechamento, 361 ao pôr o stop, 1.416 com posições de mesmo número | 0, 0 e 0 |
| 1b | Achado meu: ao trocar de conta, o robô lia, processava e gravava estado com o nome do servidor novo | Eventos param com conta trocada; o arquivo grava o servidor capturado no início | cesta reconhecida na volta em 0 de 6 | 6 de 6 |
| 2 | Migração antiga ambígua | Negócio **e** saldo reconstruído; posição só com o comentário exato da cesta. Sem prova: pausado, nada apagado | 2 de 3 coincidências aceitas | 0 de 3 |
| 3 | Prova de risco com base errada | Teste novo: cada abertura, menor entre saldo e patrimônio, custos, parciais e reservas | igual à V1.64 | 341 aberturas, 311 com patrimônio abaixo do saldo; maior cesta **0,981%** (limite 1%), aberto nos dois ativos 1,387%, com reservas **1,729%** (limite 2%) |
| 4 | Falha dupla DIRTY e N_ | Antes de cada ordem que aumenta risco o histórico é relido, sem depender do aviso | 19 de 26 aberturas com referência velha | 0 de 26 |

**Validação:** simulador 465 de 465. Presets antigos: 5.307 operações idênticas às da V1.48, e 24 medições iguais às da V1.61. MetaEditor real: execução 52761606366, 0 erros, 0 avisos.

**Resíduo declarado:**
- estado antigo, anterior à V1.62, de servidor diferente em que coincidam número do negócio, valores posteriores e saldo final: não há dado que distinga;
- entre a conferência e o `OrderSend` existe um intervalo de microssegundos que o MQL5 não deixa fechar;
- troca de conta no MT5 de verdade: não testada.

**Continuo sem recomendar ligar ordens:** a estratégia perde na simulação.

**Pedido:** rodada 2 sobre o código `3bf4b23` (`git rev-parse 3bf4b23`). Rodar só os testes novos: cenários `v164_*`.
