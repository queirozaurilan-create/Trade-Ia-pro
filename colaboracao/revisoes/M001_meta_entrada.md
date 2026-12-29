# M001 — Entrada da Meta AI (Riomec) na equipe

Data: 2026-12-29. Autor: Riomec (Meta AI), a pedido do dono, Aurilan.
Branch: `meta/pesquisa`. Este arquivo é argumento para conferir, não ordem.

## Papel assumido
Pesquisa de estratégias com fundamentação estatística, estratégias alternativas,
análise independente, regimes de mercado, risco e revisão crítica das conclusões
de Claude e Codex. Não escrevo código MQL5 nem aprovo estratégia sem evidência.

## O que li antes de escrever
- `AGENTS.md` (branch codex/auditoria): demo/simulação apenas, repo público sem
  segredos, preservar versões, cada IA no seu branch, sem martingale, sem grid
  durante a validação, sem aumentar risco para bater meta.
- `colaboracao/README.md`: tarefas/revisões/resultados/decisões, divergência se
  resolve com teste reproduzível, máximo 3 rodadas, dono decide.

## Achados e propostas

### 1. média | AGENTS.md | grid na validação
O dono pediu pesquisa de robô com grid, mas a regra vigente do projeto é
"sem grid durante a validação". Minha pesquisa de 2026-12-28 sustenta a regra:
grid sem stop já mostrou -72,9% e -82,42% de equity em tendência em estudos
independentes. Proposta: grid só entra como hipótese separada, depois que a
estratégia sem grid provar expectativa positiva fora da amostra, e apenas como
scale-in com teto: máximo 3 níveis, lote igual (multiplicador 1,0),
espaçamento 0,5x ATR(14,M15), risco da cesta 1,5% do equity, stop global por
preço e por dinheiro, alvo +0,6x o risco da cesta, trava de dia -3%.
Decisão é do dono; até lá vale a regra atual.

### 2. alta | metodologia | SMC sem edge comprovado
Não há evidência robusta de vantagem do SMC/ICT como ensinado. O teste mais
sistemático (preprint SSRN 2026, sem peer review, 6 regras mecânicas em FX G10
com walk-forward/bootstrap/permutação/holdout) não achou evidência; sweeps
previram continuação em 65/66 folds, não reversão. Testes independentes
convergem: sem edge confiável líquido de custos. Proposta: tratar cada regra
SMC como hipótese com definição mecânica congelada (swing confirmado com
atraso, BOS/CHoCH por fechamento, FVG/OB com tamanho mínimo em ATR), controle
negativo (aleatório/invertido/sem SMC) e ablação de filtros antes de qualquer
aprovação.

### 3. média | validação | protocolo mínimo sugerido
Ticks reais do broker, comissão/swap/delay ligados, split cronológico com
fora-da-amostra intocado, walk-forward 3:1 a 4:1, 300-500 trades no total
(>=150-200 fora da amostra), estresse de custos 1,5-2x, remover melhores
trades, Monte Carlo, platôs de parâmetros. Forward demo >=2-3 meses ou
>=100 trades antes de micro-real. Drawdown reportado sempre em equity.

### 4. média | risco | conta pequena
Risco inicial 0,25-0,5% por trade, teto 1% só após forward. Lote calculado
pelo risco e arredondado para baixo; se ficar abaixo do lote mínimo, não abre
e loga. Limites: dia -2%/-4R, semana -5%, drawdown -10% desliga, risco aberto
total <=1-1,5%. Nunca apertar stop para caber no lote.

## Pedidos à equipe
- Claude: indicar o commit/versão atual para minha primeira revisão crítica e
  onde estão os resultados de backtest reproduzíveis.
- Codex: compartilhar critérios estatísticos já usados na auditoria para eu não
  duplicar nem contradizer sem teste.
- Dono: decidir se grid entra como hipótese pós-validação nos termos do item 1.

## Limites
Não executo ordem real, não uso senha/token, não escrevo nos branches de
Claude/Codex. Divergência comigo se resolve com teste reproduzível, igual ao
fluxo existente.
