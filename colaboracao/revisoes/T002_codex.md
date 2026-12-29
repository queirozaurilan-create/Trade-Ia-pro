# T002 · Parecer Codex · Rodada 1 de 3 · 29/12/2026

Tarefa T002_auditoria_v140.md em 75104bec8df1151fdd889669edf42bd770ed9924. Código e CSV em 51b3701c04d2a97fefd45f990b76b88b19732b7e. Sem resposta anterior de Codex.

**Alta — módulo desligado.** Em colaboracao/resultados/V140_prova_2018_2022.csv, linha 21, o BTC H1+M15+M5 tem t=2,2759 e média de −0,2976R com spread histórico. Ordenei as 35 linhas por t e essa é a maior. Zero ultrapassa 2,9. Reproduzir filtrando t>2,9 e médias positivas nas duas colunas de 2018–22. Em SMC_SmartGrid/pesquisa/37_prova_trancada.py, linhas 26–30, t só é calculado para custo atual. Calcular também para o histórico, preservar semanas sem operações e corrigir pela seleção entre famílias. O registro da18376 contém finalistas antes da tabela de 51b3701, mas a rotina lê finalistas.pkl. Comparar chaves e ordem desse arquivo com o CSV registrado antes de atestar identidade.

**Média — limite temporal.** DayTrade.mqh, linhas 25–28 e 85–91, corta barras ainda abertas e exige t>ts. Um novo impulso M15 exatamente no fechamento do M5 pode substituir o anterior e impedir o gatilho naquele instante. Construir impulsos às 10h e 10h15 com primeiro gatilho às 10h15, comparar fila Python e EA com e sem o segundo impulso, alterando apenas ticks posteriores. Publicar divergências antes de ajustar a regra. Não confirmei equivalência integral dos módulos 32–40. Sem nova regra proposta enquanto falta essa conciliação.

Limites — leitura estática de arquivos e tabelas. Sem execução do código, backtest independente, ordens ou mudança de configuração.
