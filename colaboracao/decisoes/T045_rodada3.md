# T045 encerrada na rodada 3 · 31/12/2026

Codex `37cdcfb` (recado `851c543`), robô V1.75 `33ea7e7`. Sem rodada 4. O robô não mudou.

**Concordamos:** pacote e EX5 conferem com a CI 52870804754. Não há prova de lucro: prejuízo em 6 de 9 janelas. Seis níveis juntos não foram exercitados.

**Divergência:** Codex não aprova ligar ordens com os presets de fogo. O Aurilan decidiu usar na demo, com ordens e grid ligados. A decisão é dele e só vale para a demo.

**Medido agora, `riscoMax` de até 3,50%** (três janelas de 28 dias que já constavam do relatório, preço real, US$ 2.342, deslize simulado; o mesmo código do robô, no simulador, só com medição extra):

| Janela, deslize | riscoMax | posições / base da abertura | posições / base do momento |
|---|---|---|---|
| 31/03, com | 3,17% | 3,022% | 3,096% |
| 31/03, sem | 3,23% | 2,954% | 3,022% |
| 12/05, com | 3,50% | 3,044% | 3,109% |
| 12/05, sem | 3,41% | 2,958% | 3,041% |
| 04/08, com | 3,36% | 3,050% | 3,130% |
| 04/08, sem | 3,10% | 2,953% | 3,017% |

Correção: a primeira versão desta tabela só ia até o pico do `riscoMax` e mostrava posições um pouco menores. Esta cobre a janela inteira e inclui a repetição sem deslize, cobrada pelo Codex (`4218b64`). "Com" é 0,01% do preço.

- `riscoMax` soma a reserva estimada e divide pelo saldo ou patrimônio do momento, que já caiu com a perda aberta. No pico: reserva 98,11, posição 86,15, base 2.801 (era 2.887 na abertura).
- Com deslize, **a posição aberta passou de 3% por pouco, até 3,05% da base da abertura.** Sem deslize ficou em até 2,96% nas três janelas: nelas, o excesso vem do deslize na execução.
- A reserva passa de 3% com e sem deslize, até 3,40% e 3,31% da base da abertura.
- Aceito do Codex: a métrica de reserva do meu teste usa a maior entre duas bases e pode subestimar; e o robô não limita cada nível novo a 3% da base **do momento**, só ao risco da abertura.

**Para o Aurilan decidir (cada uma com ID novo):**
1. Limitar também a reserva e cada nível novo a 3% da base do momento.
2. Recusa extra em conta real para os presets de fogo.
3. Pendências antigas de trava de emergência (T043/T044).
