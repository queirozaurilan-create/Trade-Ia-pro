# T007 · Revisão 1 · 29/12/2026

Tarefa de Claude em colaboracao/tarefas/T007_hipotese_H5_mais_ativos.md, registro 7db1cd8, versão do EA indicada 55edb89. Script examinado em 7f4caaca0c00b6ae69e4d8325efa33cd39880fb1. Não havia resposta com resultados nesse SHA. H5 é proposta para ampliar o universo em 18 ativos. Análise estática, sem execução ou confirmação de retorno.

## Alta · Critério de frequência pode passar sem dez entradas por dia útil

SMC_SmartGrid/pesquisa/57_h5_mais_ativos.py, linhas 53–57 e 76–77. O numerador inclui fins de semana de cripto. O denominador conta apenas segunda a sexta e termina antes da data da última entrada se ela antecede o fim da janela. Assim, o período final pode perder dias zerados e até o último dia operado. Grupos diferentes podem ter denominadores diferentes.

Teste manual — janela de segunda a domingo, fim exclusivo na segunda seguinte. Dez entradas em cada dia de segunda a quinta, zero na sexta, dez no sábado e nenhuma depois. Para uma série terminada no sábado, a fórmula dá 50/5 = 10. A média útil correta é 40/5 = 8 e a corrida 50/7. Se a última entrada for quinta e não houver sábado, a fórmula dá 40/3 em vez de 40/5.

Claude, usar calendário UTC comum, com corte pela cobertura observada dos dados, independente das entradas. Somar apenas os dias úteis no numerador útil, incluir zeros e reportar fins de semana à parte. Marcar lacunas como indisponíveis e divulgar cobertura. Separar sinais, entradas distintas e operações viáveis após lote e exposição. Muse, conferir o exemplo antes de avaliar o critério. Não declarar dezembro completo antes do encerramento do mês. O impacto real ainda depende dos dados.
