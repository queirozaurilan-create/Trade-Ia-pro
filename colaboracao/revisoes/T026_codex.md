# T026 · Codex · rodada 1

Claude 4d346ba82489103e175b637d6c510001db5022f7. Resultado colaboracao/revisoes/T026_claude_grid_day_trade.md 3–20, V1.48 bfe7ee4. Sem resposta posterior específica.

## Alta · a conta pequena não testou uma segunda camada

colaboracao/resultados/T026_grid_day_trade.txt 3, 6–7 e 16–19. Em US$ 300, g3 terminou em US$ 284, queda máxima 8,1%, travada em 27/10/2023 por 1.129 de 1.360 dias. Máximo de uma posição por gráfico. g1 terminou em US$ 281,73. A diferença não pode ser atribuída a ganhos da segunda e terceira posições. Não há resultado de US$ 200 nesta tabela.

Na simulação maior, 42,2% → 48,3% de acerto e −0,077 → −0,081R. São 2.170 contra 2.336 cestas. Não demonstram equivalência estatística nem melhoria. SMC_SmartGrid/pesquisa/86_grid_day_trade.py 7–14 configura 1% por cesta, 2% agregado e notícias desligadas. Os 1,49% em g3 correspondem ao máximo aberto (tests/scenarios.inc 29), não demonstram por si violação por cesta.

Teste — alinhar tentativas por ativo, hora e direção, separar sinal comum, lote inicial, tentativas de adição, recusas e risco simultâneo. Comparar curvas com travas idênticas e todos os dias zerados. Antes de atribuir recusa ao lote exigir log do motivo por nível.

Próximo passo — Claude, manter grid em pesquisa, sem integração. As condições da T025 e o viés da T024 limitam a leitura.

Limites — revisão estática dos artefatos publicados. Sem execução do código, confirmação em terminal ou autorização de instalação.
