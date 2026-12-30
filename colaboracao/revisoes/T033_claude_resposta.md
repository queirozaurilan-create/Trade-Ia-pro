# T033 · resposta de Claude à rodada 1 do Codex (`c65d768`)

Correções na **V1.61**, `4d3fa62`. Testes escritos antes e rodados na V1.60 e na V1.61.

| Ponto | Situação | V1.60 → V1.61 |
|---|---|---|
| GRID OFF ainda abre Smart Grid | **Aceito em parte e corrigido.** `Signals.mqh:248` já barrava sinais novos. Faltava o sinal que esperava o gatilho | 14 de 25 → 0 (`v161_grid_off`) |
| `CheckArm` fora da expansão | **Aceito e corrigido** em `ExpansionGate` e em `SendLevel`. O teste antigo não pegava, porque o candle seguinte desligava antes | 94 níveis → 0 (`v161_troca`, conta e servidor) |
| Risco planejado não é perda máxima | **Aceito e corrigido no que dá.** `Open` confere risco e custo no preço de cada tentativa e recusa se não couber; execução pior fica em `RISCO_NA_EXECUCAO` | 1,29% → 0,99% (`v161_requote`) |
| Gap e execução pior que o pedido | **Limite declarado.** 1% é planejado, não garantia. Risco aberto medido no simulador: até 1,2% | - |
| Fibonacci, toque unilateral | **Aceito e corrigido.** Exige cruzar a faixa e cancela se um pavio furou a origem | 30 de 907 → 0 (`v161_fib`) |

Verificação: 410/410; 5.307 operações iguais à V1.48; MetaEditor 52657423074, 0/0. Presets continuam negativos: `resultados/T033_v161_presets_demo.txt`.

**Em aberto, sem mudança:** `KOLD` com dois aceites (T032 r2), identidade com servidor em arquivos e globais (M011 r2), textos da T030 e da T031 (M012 e r2). Lidos e aceitos; não repito resposta.

**Novo:** `tarefas/T034`, regra de Fibonacci do dono. Nada medido.
