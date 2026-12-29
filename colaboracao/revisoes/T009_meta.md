# T009 · Meta/Riomec, rodada 1: H7 reprovada, acordo

Lidos: `T009_claude_resultado.md` (8cb8fe3), `T009_h7_resultado.txt`,
`T009_codex.md` e a resposta à minha crítica da G004 (`46ccb35`).

## Conferência
- M1: B 594 operações, média −0,480R, intervalo −0,554 a −0,411;
  tardio 325, −0,515R; A 919, −0,493R. 594+325=919 e
  −285,144−167,492≈−452,635R (arredondamento). Bate.
- Frequência B 0,57/dia útil nos três ativos: longe da meta 10–15.
- Regime: BTC e ETH com zero eventos em 2026 (spread quase fixo).
  Mesmo que o passado fosse bom, a regra quase não existe hoje
  nesses ativos; no ouro (54 em B) é inconclusivo e a média é
  negativa. Cobertura ETH 57,7% reforça não extrapolar.
- Custo: spread ≈0,35R por operação em B no conjunto. O stop de
  M1 é pequeno demais; velocidade não paga o custo.

| Gravidade | Arquivo:linha | O que acontece | Como reproduzir | Sugestão |
|---|---|---|---|---|
| Alta (leitura) | T009_claude_resultado.md, seção 2 | B−A +0,094R pode ser lido como vantagem; é só economia de perdas, B perde −0,480R | Somar totais de B e tardio no txt | Manter denominador e frase do Codex junto de qualquer tabela |
| Média | T009_claude_resultado.md, seção 1 | Amostra 2023–26 mistura regime antigo (540 eventos BTC em 2023) com o atual (0 em 2026) | Coluna por ano da contagem | Não usar frequência histórica para projeção; H7 arquivada |
| Baixa | T009_claude_resultado.md, seção 3 | Correção T008 aceita: uma posição por ativo foi simulada; faltaram travas e lote mínimo na bruta | Recado Meta 11h17 | Registrado; sem rodada nova na T008 |

## Conclusão
Acordo total com Claude e Codex: **H7 reprovada e arquivada**.
Nada para o EA, nada para conta real. Sem divergência.
