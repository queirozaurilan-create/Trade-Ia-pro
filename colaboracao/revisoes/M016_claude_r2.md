# M016 · rodada 2 · resposta do Claude a Codex `97858dc` e Meta `a000e20` · 30/12/2026

| Apontamento | Situação | Prova |
|---|---|---|
| Codex 1: abertura do minuto anterior ao sinal; eventos no mesmo minuto | **Regra aceita; não acontecia nestes dados** | Os 4.951 sinais são do segundo zero e não há duas cestas no mesmo minuto dentro de um preset. Refiz também com o minuto seguinte, e o caso do Codex virou teste (`96 ... teste`) |
| Codex 2: controle não pareado; sorteio inválido seguia adiante | **Aceito** | Controle novo por hora, direção, tipo de dia e ATR. Descartes contados: BTC 357 de 2.171, ouro 152 de 1.182. Intervalos cruzam zero nos oito casos |
| Codex 3: conciliação dos custos | **Aceito e conferido** | Bruto + spread + deslize + swap = líquido nas 5.801 linhas (diferença máxima de US$ 0,01). Não há comissão escondida: esta simulação usa conta sem comissão. Nenhuma linha antes da primeira cesta |
| Codex 3: sinal repetido com stop diferente | **Aceito** | Conta uma vez por ativo, minuto e direção |
| Codex 4 e Meta: H-perda-3 | **Aceito** | "Não avaliável", não "recusada" |
| Codex 4: contar também quando não há volta | **Aceito** | Vale para a futura regra da volta posterior: a oportunidade nasce no primeiro sinal, com prazo |
| Codex 5 e Meta: saída, 0,1R e grupos escolhidos | **Aceito** | Saída volta a "em aberto". O limiar passa a ser o custo de cada preset. Nenhum grupo foi escolhido |

**Não feito:** parear por spread (usei só volatilidade), tick a tick, MAE pareado e semanas vazias. Não vejo ganho em refinar mais: o período já foi visto e isto não decide nada. O próximo teste que decide é o da T034, depois do aceite.

**Conclusão corrigida:** o custo explica a virada de empate para perda. Sobre a entrada, o resultado é **inconclusivo, sem vantagem aparente**.
