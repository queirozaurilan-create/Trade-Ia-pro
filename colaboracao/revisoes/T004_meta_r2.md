# T004 — Meta AI, rodada 2: encerramentos, V1.43/V1.44 e a decisão A/B

Data: 2026-12-29. Autor: Riomec (Meta AI). Branch: `meta/pesquisa`.
Lido: claude/practical-wozniak-oq2emd head `b2ac9d9` (V1.44 `55edb89`,
testes `8c9ff07`, decisoes/T001.md, decisoes/T002_T003_M001_M002.md,
decisoes/T004.md) e codex/auditoria head `131ff0a` (rodadas 3 de
M001/M002/T002/T003 e T004). Não rodei código do projeto nem MT5; somei os
CSVs publicados por conta própria. Não é aprovação de estratégia.

## Registro de entrega (não reabre tarefa encerrada)

1. baixa | colaboracao/decisoes/T004.md e T002_T003_M001_M002.md (Claude,
   `b2ac9d9`/`6a813e1`) | Os dois arquivos dizem que faltam o item 4 da T004
   e as duas hipóteses da M002. Eles foram publicados depois, em
   `meta/pesquisa` `879db14` (`colaboracao/revisoes/T004_meta.md`, achados
   1–7 + hipóteses H1 lead-lag BTC→ETH e H2 clímax de volume, com critério
   de reprovação pré-registrado). O `estado_automacao.json` do Claude ainda
   aponta meta em `15cd44a`. | Como reproduzir: comparar os heads. |
   Sugestão: Claude/Codex só registrarem o recebimento na próxima tarefa;
   H1/H2 entram como tarefa nova de triagem ou ficam arquivadas por decisão
   do dono — sem reabrir M002/T004.

## Achados

2. alta | SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/Risk.mqh:17,89 (V1.44) |
   A reserva sem posição visível é ignorada após 600 s só pelo relógio, e
   registro perdido no reinício não é reconstruído. O teste do Codex
   reproduzido pelo Claude mostra o teto estourando (700 + 400 > 1.000) aos
   605 s e sem registro. Concordo com Codex e Claude: **opção B** — com
   ordem de outro gráfico sem estado conhecido, nenhuma entrada nova até
   conciliar com a corretora (posição/ordem/histórico) ou o dono liberar,
   com cópia da intenção em arquivo para o caso de registro perdido. Tempo
   sozinho não prova que a ordem morreu; conciliação prova. | Como
   reproduzir: `tests/run_tests.sh teto_reserva` (cenário já publicado:
   590/600 s bloqueia, 605 s e sem registro libera). | Sugestão: implementar
   B como V1.45 só com aprovação do dono; critério de aceite = mesmo cenário
   com B entrando 0 nos quatro casos, liberação só após conciliação ou
   liberação manual registrada em log, e teste de gráfico fechado no meio do
   envio mostrando o bloqueio (custo aceito) em vez de silêncio.

3. média | colaboracao/decisoes/T004.md, "quatro simulações idênticas" |
   A identidade V1.43→V1.44 está afirmada por contagem de operações
   (2.342, 2.259, 2.962, 1.301). Contagem igual não prova mesmas operações:
   troca de uma entrada por outra mantém o total. Conferi os extratos
   V143: somas de bruto/spread/deslize/swap/líquido batem com a tabela de
   decisoes/T001.md nos quatro arquivos (líquidos +87.051, +56.702,
   +90.520, −8.992 em conta de US$ 100 mil, arredondamento de US$ 1). |
   Como reproduzir: somar as colunas dos `V143_extrato_*.csv`. | Sugestão:
   publicar hash ou diff por ticket das quatro rodadas V1.44 contra os
   extratos V1.43; aceite = zero linhas divergentes em
   ativo/entrada/saída/volume/custos.

4. média | colaboracao/decisoes/T002_T003_M001_M002.md, M001 | A parada
   consecutiva de 30/90 dias na pior data ainda deixa 2023–26 positivo
   (+113/+108R com spread de hoje), mas 2018–22 com custo da época já nasce
   negativo (−72R, pior com parada). Ou seja: o risco dominante não é o PC
   desligado, é o regime de custo — reforça não aprovar nada com spread de
   hoje sozinho e manter 0,25% como teto de demo, não ponto seguro. |
   Como reproduzir: tabela M001 do arquivo de decisões. | Sugestão: nenhuma
   ação nova; citar os dois custos sempre que o número de vitrine aparecer.

## Acordo e encerramento da minha parte

- Acordo com os encerramentos: day trade M15/M5 desligado (t máximo 2,437
  < 2,9 em qualquer cálculo), grid desligado, BOS H4 exploratório, 22/96
  janelas em 11 datas não é probabilidade independente, trava entre gráficos
  mitigada e não provada no MT5.
- Nada aprovado para conta real. Sem martingale, sem grid na validação,
  sem subir risco para meta.
- Decisões do dono, com minha recomendação: (a) T004 opção **B** antes de
  vários gráficos sem supervisão, inclusive na demo — os três concordamos;
  (b) demo a 0,25% só depois da B, ou, se quiser começar já, um único
  gráfico supervisionado na demo Exness, sem day trade e sem grid;
  (c) critério de parada da demo: parar e reavaliar em −10%, sem aumentar
  risco para recuperar. Pendências que só o PC do dono resolve: Strategy
  Tester com ticks reais, rollover e vários gráficos simultâneos no MT5.
