# Códigos de bloqueio

Cada recusa grava um código em `Files/SSG/*_decisoes.csv`; a aba STATS mostra os mais frequentes.

| Código | Significado | O que fazer |
|---|---|---|
| `BLOCK_DISABLED` | Negociação desativada nos inputs |  |
| `BLOCK_PAUSED` | Só análise, ordens desligadas |  |
| `BLOCK_REAL_ACCOUNT` | Conta real não autorizada | Só libere `InpAllowRealAccount` depois do teste em demo. |
| `BLOCK_NOT_CONNECTED` | Sem conexão com a corretora |  |
| `BLOCK_TRADE_NOT_ALLOWED` | Algo Trading desativado | Ligue o botão Algo Trading e a permissão do robô (F7). |
| `BLOCK_DATA_UNAVAILABLE` | Aguardando histórico de dados | Aguarde o download; se persistir, abra os gráficos M1, M5, M15, H1 e H4 do ativo. |
| `BLOCK_RECOVERY` | Estado recuperado parcialmente | O arquivo de estado se perdeu com posição aberta: a cesta é gerenciada até fechar, sem novas entradas. |
| `BLOCK_EMERGENCY` | Parada de emergência ativa | DESTRAVAR no painel (dois cliques). |
| `BLOCK_DAILY_LOSS` | Limite de perda diária | Libera sozinho na virada do dia do servidor. |
| `BLOCK_WEEKLY_LOSS` | Limite de perda semanal | Libera sozinho na virada da semana. |
| `BLOCK_DRAWDOWN` | Drawdown máximo atingido | Exige DESTRAVAR. Entenda a causa antes. |
| `BLOCK_DAILY_TARGET` | Lucro diário protegido |  |
| `BLOCK_CONSECUTIVE_LOSSES` | Pausa por perdas seguidas | Libera após `InpLossPauseMinutes`. |
| `BLOCK_MAX_TRADES_DAY` | Limite diário de operações |  |
| `BLOCK_MAX_TRADES_SESSION` | Limite de operações da sessão |  |
| `BLOCK_COOLDOWN` | Aguardando cooldown |  |
| `BLOCK_MARKET_CLOSED` | Mercado fechado |  |
| `BLOCK_SESSION` | Fora da sessão permitida |  |
| `BLOCK_ROLLOVER` | Proteção de rollover |  |
| `BLOCK_WEEKEND` | Proteção de fim de semana |  |
| `BLOCK_NEWS` | Janela de notícia |  |
| `BLOCK_NEWS_UNAVAILABLE` | Calendário indisponível | Calendário do MT5 fora do ar: verifique a conexão ou mude `InpNewsUnavailablePolicy`. |
| `BLOCK_HIGH_SPREAD` | Spread elevado | Spread acima da fração permitida do ATR ou do stop. Em M1 é comum. |
| `BLOCK_COST_TOO_HIGH` | Custo alto para o stop | Spread + comissão + slippage passam de `InpMaxCostPercent` do stop. |
| `BLOCK_HIGH_VOLATILITY` | Volatilidade excessiva |  |
| `BLOCK_LOW_VOLATILITY` | Volatilidade insuficiente |  |
| `BLOCK_NO_SETUP` | Sem setup válido no candle | Situação normal na maior parte do tempo. |
| `BLOCK_NO_TREND` | Sem tendência alinhada |  |
| `BLOCK_DIRECTION` | Direção não permitida |  |
| `BLOCK_STRUCTURE_INVALID` | Estrutura invalidada |  |
| `BLOCK_ZONE_USED` | Zona já utilizada |  |
| `BLOCK_LOW_SCORE` | Score abaixo do mínimo | O registro mostra a nota de cada componente. |
| `BLOCK_INVALID_STOP` | Stop inválido |  |
| `BLOCK_LOW_RR` | Risco-retorno insuficiente |  |
| `BLOCK_MIN_LOT_RISK` | Lote mínimo excede o risco | O lote mínimo arriscaria mais que o permitido. O registro mostra o patrimônio necessário. O robô não aumenta o risco. |
| `BLOCK_OPEN_RISK` | Risco aberto no limite |  |
| `BLOCK_EXPOSURE` | Exposição no limite |  |
| `BLOCK_LOW_MARGIN` | Margem insuficiente |  |
| `BLOCK_MAX_POSITIONS` | Limite de posições |  |
| `BLOCK_GRID_LIMIT` | Todos os níveis usados |  |
| `BLOCK_GRID_OFF` | Expansão do grid desligada | Clique em GRID OFF para ligar, se o preset tiver grid. |
| `BLOCK_GRID_WAIT_CONFIRM` | Aguardando confirmação estrutural para próximo nível |  |
| `BLOCK_DUPLICATE_ORDER` | Ordem duplicada evitada |  |
| `BLOCK_FOREIGN_POSITION` | Posição de terceiros (conta netting) | Conta netting com posição que não é do robô: use conta hedging ou outra conta. |
| `BLOCK_ORDER_REJECTED` | Ordem recusada pela corretora |  |
| `BLOCK_ORDER_UNCERTAIN` | Confirmando ordem enviada | Uma ordem, deste ou de outro gráfico, está sem confirmação da corretora. Ninguém abre nova até conferir. Se o gráfico dela foi fechado, abra-o de novo ou confira as posições e use DESTRAVAR. |
| `BLOCK_REFINE_EXPIRED` | Refinamento M1 não confirmou |  |
| `BLOCK_NO_PRESET` | Sem preset deste ativo: carregue o arquivo .set | Aperte F7, clique em Carregar e escolha o preset do ativo. Presets de versões anteriores à V1.45 não servem. |
| `BLOCK_HOLD` | Pausado por você | Clique em RETOMAR. |
| `BLOCK_OUTRANKED` | Outro motor foi escolhido neste candle | Só aparece no diagnóstico: dois motores deram sinal no mesmo candle e o robô usou o outro. |
| `BLOCK_VIDEO_RULE` | A regra do vídeo recusou o sinal |  |
