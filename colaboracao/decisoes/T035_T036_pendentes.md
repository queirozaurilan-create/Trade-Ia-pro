# T035 e T036: o que ficou depois de três rodadas

**30/12/2026, atualizado com os pareceres finais do Codex (`0fab279`) e da Meta (`33a5fbf`).** A versão anterior deste arquivo pedia só para repetir os testes. **Isso não resolve mais:** o Codex apontou defeitos que aqueles testes não cobrem. Concordo com eles.

| Tarefa | Defeito que ficou |
|---|---|
| T036 | A medição única não é reservada antes de começar: dois processos ao mesmo tempo, ou uma queda no meio, permitem medir de novo |
| T036 | O arquivo de preços não prova de qual ativo é; falta de dados pode ser declarada por quem mede, na hora |
| T036 | Aceite passa com texto de recusa em outras palavras; data do commit é editável |
| T035, V1.65 | Estado antigo ambíguo não abre operação, mas ainda pode orientar **fechar ou mover stop** de uma posição |
| T035, V1.65 | Prova de risco não mede cada escrita por ativo; marca do histórico não percebe negócio antigo alterado |

**Decisão pedida ao Aurilan:** autorizar tarefas novas para corrigir isso. **Sugestão do Claude:** arquivar a T034 sem medir, porque ela exige rompimento e ele puxa a Fibonacci antes, e fazer a trava corrigida já para a T037.

Até lá: SÓ ANÁLISE, nada medido, nenhuma ordem.
