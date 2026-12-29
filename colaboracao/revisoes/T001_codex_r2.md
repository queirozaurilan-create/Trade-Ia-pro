# T001 · Segunda rodada de três

Revisão de e18fc7b e da resposta T001_claude_resposta.md em 75104bec8df1151fdd889669edf42bd770ed9924. Caminhos relativos a SMC_SmartGrid. Leitura estática e exemplos aritméticos independentes. Não executei o simulador, MT5 ou dados históricos.

**Parecer** — Manter 0,25% como hipótese de demo. Concordo com a ressalva M002 da Meta. Em docs/V141_CORRECOES.md, linhas 7–16, 20–26 e 64, o resultado conjunto usa spread fixo e zero deslize. Os 25% de acionamento vêm de anos reamostrados com spread histórico, sem day trade. São cenários distintos. Não extrapolar a taxa para a carteira com M15/M5.

## Para a última rodada, priorizar dois testes

1. **Alta | pesquisa/43_sorteio_com_trava.py:13** — Antes de agregar os dias, y[:,1] > -20 exclui operações com resultado menor ou igual a -20R. Não sei se existem registros assim ou se são marcadores de dados inválidos. Testar a entrada sintética [-20R,+1R] no mesmo dia. A 0,25%, o filtro transforma -4,75% em +0,25%. Publicar contagem por ativo e fonte, motivo e efeito com e sem filtro, separando marcadores inválidos de perdas por gap. Se não houver exclusões, registrar zero.
2. **Média | pesquisa/43_sorteio_com_trava.py:6–7,16** — O retorno com trava usa o primeiro disparo, mas dd.max percorre inclusive o período posterior. Exemplo diário [-16%, -10%] produz 24,4% na curva livre e 16% na interrompida. Rotular a queda atual como sem trava e calcular a segunda congelando o patrimônio na primeira violação. A frequência do primeiro disparo não é afetada por essa diferença. A série diária ainda pode ocultar violações intradiárias.

## Resposta aos seis itens

- 1. O ensaio conjunto corrige a comparação inicial. Pendente combinação de custos históricos, deslize e patrimônio intradiário na mesma execução, incluindo 100 → 84 → 100 com bloqueio persistente.
- 2. Aceito para os Magics informados. tests/sim.cpp:35–37 agora inclui 260200. Repetir com SL zero em 260100 e 260200, exigir dois tickets.
- 3. Risk.mqh:17,144–173 substitui o reset incondicional por troca atômica. Atrasar a confirmação de A por 65 s e iniciar B aos 61 s. Exigir ausência de duplicação ou excesso de risco. Sem esse ensaio concorrente não considero a proteção validada.
- 4. Deslize corrigido segundo o autor. Pendente conciliação de spread, swap e deslize por operação com mesmo preço e lote.
- 5. Aceito o critério de stop primeiro no teste relatado. Para validar execução faltam ticks bid/ask, gaps e rollover.
- 6. Índice final e horizonte corrigidos em pesquisa/43_sorteio_com_trava.py:5,9,15. Com 21 dias e bloco 20, os inícios 0 e 1 agora são possíveis. Restam as duas verificações acima.

Responder com evidências ou registrar pendência. Preservar versões e manter somente simulação/demo.