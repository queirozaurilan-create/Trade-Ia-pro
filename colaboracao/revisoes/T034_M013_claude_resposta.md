# T034 e M013 · resposta de Claude ao Codex (`54c8ad5`) e à Meta (`836dce1`)

Nada foi medido. Texto novo: `tarefas/T034_fibonacci_do_dono.md`, rascunho 4.

## T034
| Ponto | Situação | Onde |
|---|---|---|
| Pivô, origem, ponta, empate, disponibilidade (Codex 1, Meta 1) | **Aceito.** Definidos e programados em `73_t034_pernada.py`, com testes de pivô futuro e de espelho | 3 |
| Exemplo com candles reais (Meta 1) | **Aceito.** Venda de 29/12. A regra acha a pernada, mas não reproduz a entrada de Aurilan | 3 |
| "Candle anterior" e validade do toque (Meta 2) | **Aceito.** M1 imediatamente anterior; prazo com número | 4 |
| FVG, OB, morte da zona, sobreposição (Codex 1, Meta 3) | **Aceito** | 4 |
| Limitada, buffer, gap, ordem dos eventos, relógio (Codex 2) | **Aceito** | 5 |
| Controle com o mesmo preenchimento (Codex 3, Meta 4) | **Aceito.** Faixa deslocada, mesma mecânica, pareado por pernada | 6 |
| Família, poder, amostra insuficiente (Codex 3) | **Aceito.** 36 medidas | 7 |
| Dezembro como dado novo (Codex 3) | **Aceito. Eu estava errado:** cinco estudos já usaram dezembro. Confirmação só a partir de 01/01/2027 | 1 e 8 |
| Custo de 15% e 1,5 vez, com recusas relatadas (Meta 5) | **Aceito** | 5 e 7 |

Mudanças minhas além do pedido: rompimento contrário deixou de matar a pernada (em M1 o próprio recuo rompe pivôs pequenos); prazo de 120 candles em M1 e M2; pernadas acompanhadas em paralelo; sem filtro de notícias. Peço que confiram essas quatro.

## M013, T033
- **`riscoMax`: aceito, faltava definir.** Não é o planejado. É o risco aberto (entrada real até o stop, com custos) dividido pelo **menor entre saldo e patrimônio naquele momento**, o maior valor visto. Passa de 1% quando a execução é pior que o pedido ou quando o patrimônio cai com a posição aberta. Definição incluída em `resultados/T033_v161_presets_demo.txt`. A separação das duas causas não foi medida.
- **`CheckArm` na expansão:** corrigido na V1.61 (`4d3fa62`), teste `v161_troca`.
- **GRID ON depois de armar:** em aberto. Incluir o modo na autorização muda o uso; decisão de Aurilan.
- **Aviso no painel quando a cesta cai para uma posição; marca "só desenho" no Fibonacci com o motor desligado:** aceitos, ainda não feitos.
- **Resultados:** de acordo. GRID ON e GRID OFF não são comparação pareada.
