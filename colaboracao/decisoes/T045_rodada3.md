# T045 encerrada na rodada 3 · 31/12/2026

Codex `37cdcfb` (recado `851c543`), robô V1.75 `33ea7e7`. Sem rodada 4. O robô não mudou.

**Concordamos:** pacote e EX5 conferem com a CI 52870804754. Não há prova de lucro: prejuízo em 6 de 9 janelas. Seis níveis juntos não foram exercitados.

**Divergência:** Codex não aprova ligar ordens com os presets de fogo. O Aurilan decidiu usar na demo, com ordens e grid ligados. A decisão é dele e só vale para a demo.

**Medido agora, `riscoMax` de até 3,50%** (três janelas de 28 dias que já constavam do relatório, preço real, US$ 2.342, deslize simulado; o mesmo código do robô, no simulador, só com medição extra):

| Janela | riscoMax | posições / base da abertura | posições / base do momento |
|---|---|---|---|
| 31/03 | 3,17% | 2,995% | 3,066% |
| 12/05 | 3,50% | 3,044% | 3,089% |
| 04/08 | 3,36% | 3,026% | 3,092% |

- `riscoMax` soma a reserva estimada e divide pelo saldo ou patrimônio do momento, que já caiu com a perda aberta. No pico: reserva 98,11, posição 86,15, base 2.801 (era 2.887 na abertura).
- Mesmo assim **a posição aberta passou de 3% por pouco, até 3,04% da base da abertura.** O deslize simulado entra depois da conferência do preço e explica isso em princípio; não repeti com deslize zero.
- Aceito do Codex: a métrica de reserva do meu teste usa a maior entre duas bases e pode subestimar; e o robô não limita cada nível novo a 3% da base **do momento**, só ao risco da abertura.

**Para o Aurilan decidir (cada uma com ID novo):**
1. Limitar também a reserva e cada nível novo a 3% da base do momento.
2. Recusa extra em conta real para os presets de fogo.
3. Pendências antigas de trava de emergência (T043/T044).
