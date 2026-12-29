# C001 — Auditoria técnica do SMC Smart Grid Sniper EA

**Data:** 2026-12-29
**Branch/commit auditado:** `claude/practical-wozniak-oq2emd` / `53fd8b70dd32c1d3547ece24d9b188d11141726a`
**Versão confirmada:** V1.44 (`#property version "1.44"` e `SSG_VERSION "1.44"`)
**Escopo:** EA principal, includes MQL5, presets, documentação, simulador C++ e pesquisas de backtest. Nenhuma alteração foi feita no código do robô.

## Resumo executivo

O commit informado contém o EA MT5 V1.44 completo. A baixa frequência do preset recomendado `BTC_Impulso_H4` é principalmente intencional: ele seleciona somente a estratégia Impulso no H4, que só aceita um candle fechado cujo corpo seja **maior que 1,2 ATR**. As demais estratégias estão desligadas. Há, contudo, condições que podem bloquear todas as entradas em demo, principalmente calendário de notícias indisponível, além dos limites de spread/custo e do bloqueio correto quando o lote mínimo excede o risco permitido.

Foram encontrados problemas que merecem correção antes de confiar nas proteções multi-gráfico: gravação não atômica das travas compartilhadas, cálculo de risco de expansões antes da aquisição do mutex, bloqueio de instância não atômico e subestimação do risco publicado após a entrada. Também há divergências de configuração em modos menos usados. Recomendo não habilitar conta real até esses pontos serem resolvidos e retestados.

## Achados

### Alta prioridade

1. **Travas financeiras compartilhadas podem sobrescrever bits umas das outras.** `CRiskEngine::SetLock` altera `m_locks` localmente e grava o bitmask inteiro com `GlobalVariableSet`, sem mutex ou operação compare-and-swap (`Risk.mqh:58-66`). Cada gráfico atualiza sua cópia compartilhada em momentos diferentes. Se um gráfico acionar emergência/drawdown enquanto outro grava uma trava diária/semanal a partir de uma cópia desatualizada, a gravação posterior pode apagar o bit recém-adicionado. Isso pode liberar novas entradas ou deixar de fechar posições quando uma trava crítica deveria permanecer ativa. `ResetLocks` também grava o bitmask inteiro. Serializar as mutações e combinar bits atomicamente; acrescentar teste concorrente com múltiplos gráficos e travas simultâneas.

2. **Grid/pirâmide verificam o risco antes de obter o mutex e não recalculam após obtê-lo.** `TryGrid` calcula `ExpansionLot` em `Basket.mqh:727-736` e só depois obtém a trava para enviar em `739-741`; `TryPyramid` repete o padrão em `763-779`. Dois gráficos podem calcular a mesma folga de risco/margem, serializar os envios e ainda assim consumir ambos a folga antiga. A entrada inicial evita essa janela porque `Execute` obtém o mutex antes de `BuildPlan` (`SMC_SmartGrid_Sniper.mq5:230-240`). Revalidar risco, margem e exposição enquanto a trava está retida e antes de `SendLevel`.

3. **A proteção de instância não é uma aquisição atômica.** `AcquireInstance` verifica proprietário/heartbeat e depois grava o token com `GlobalVariableSet` (`SMC_SmartGrid_Sniper.mq5:36-48`); dois gráficos iniciados simultaneamente podem observar a variável livre e ambos reivindicá-la. Como ambos compartilham o mesmo magic/símbolo, podem também compartilhar a variável de risco e o arquivo de estado, sem que `OpenRisk(false)` conte a reserva local como reserva de outro gráfico. A aquisição deve usar compare-and-swap e validar o proprietário durante o envio.

### Prioridade média

4. **Risco aberto publicado deixa de incluir custos após a primeira atualização.** O plano inicial inclui `p.costPerLot` na perda por lote (`Risk.mqh:593-599`), mas `CBasketManager::CurrentRisk` recalcula o risco apenas com `Money` até o SL, sem comissão nem slippage (`Basket.mqh:169-182`). O resultado é publicado e usado pelos outros gráficos para limitar risco. Assim, a reserva compartilhada pode cair abaixo do risco planejado logo após a entrada. Incluir custos conservadores no risco atual e nas expansões, ou manter o valor reservado até que a posição/stop efetivamente reduza o risco.

5. **Arquivos de estado e logs pressupõem diretórios que o EA não cria.** Estado é escrito em `SSG\\estado_...` (`Basket.mqh:853-859`, `StateStore.mqh:69-79`) e os CSVs em `SSG\\...` (`Logger.mqh:24-45`). Não há chamada a `FolderCreate` em `MQL5`. Em uma instalação MT5 limpa, se `MQL5/Files/SSG` ainda não existir, `FileOpen` falha: o salvamento durável e os CSVs não funcionam. A recuperação ainda pode adotar posições e manter os stops do servidor, mas perde o estado completo e opera degradada. Criar/verificar os diretórios antes de gravar e testar em uma pasta MT5 realmente limpa; o simulador atual não comprova essa semântica de filesystem do terminal.

6. **Bases de magic sobrepostas podem fazer instâncias gerenciarem posições alheias.** A instância é identificada pelo magic-base exato (`SMC_SmartGrid_Sniper.mq5:38`), mas `Own` considera toda a faixa `[InpMagicNumber, InpMagicNumber+10)` (`Basket.mqh:100`). Não há validação de sobreposição. Duas bases no mesmo símbolo separadas por menos de 10 podem incluir as posições uma da outra em snapshots, recuperação e fechamento. Exigir faixas não sobrepostas e documentar que magics manuais/externos não podem usar esses intervalos.

7. **`TP_MONEY` existe como opção, mas não é implementado.** `Inputs.mqh:188-193` oferece `InpTakeProfitMoney`, e `Defines.mqh` declara `TP_MONEY`; porém `FinalTarget` trata RR, ATR, pontos, liquidez e estrutura e depois sempre cria o preço do alvo (`Risk.mqh:513-533`). Selecionar `TP_MONEY` cai silenciosamente no RR padrão. Implementar cálculo monetário com `OrderCalcProfit`/especificações do símbolo ou rejeitar essa opção explicitamente.

8. **Day Trade pode ficar praticamente sem sinais se configurado em timeframe operacional maior que M5.** `SetupDay` e `CDayTrade` usam impulso/gatilho fixos em M15/M5 (`Signals.mqh:414-424`, `DayTrade.mqh:67-95`), enquanto `EvaluateEntry` só roda em candle novo de `InpEntryTimeframe` (`SMC_SmartGrid_Sniper.mq5:315-319`). `ValidateInputs` não exige M5 quando `InpEnableDay` está ligado (`Inputs.mqh:344-348`); há apenas um aviso no `OnInit`. Em H1/H4, os gatilhos M5 transitórios são perdidos. Rejeitar configuração incompatível ou desacoplar a avaliação do Day Trade do timeframe geral. O preset oficial `BTC_DayTrade_M5` usa M5 corretamente.

9. **O filtro de notícia pode explicar zero operações em demo, e diverge do testador.** Com `InpEnableNewsFilter=true`, a política padrão é bloquear quando o calendário está indisponível (`Inputs.mqh:219-226`; `News.mqh:149-158`). O preset BTC H4 mantém essa política (`BTC_Impulso_H4.set`). Já no testador o preset usa `InpNewsTesterPolicy=2` (permitir), de modo que a ausência de CSV pode deixar o backtest operar enquanto a demo bloqueia. Verificar `BLOCK_NEWS_UNAVAILABLE` nos logs e garantir calendário/CSV válido; manter o bloqueio seguro em vez de afrouxá-lo sem validação.

10. **Fechamento pode ser reenviado enquanto a ordem ainda está pendente em brokers que retornam `TRADE_RETCODE_PLACED`.** `IsDone` classifica `PLACED` como concluído, e `Close` retorna sucesso sem verificar se a posição realmente fechou (`Execution.mqh:15-20,165-193`). `CloseRemaining` tenta novamente enquanto a posição permanecer aberta. Em execução que aceite o fechamento como ordem pendente, isso pode emitir fechamentos duplicados. Guardar/reconciliar a ordem de fechamento até confirmar posição encerrada; validar em execução exchange/return. Não há evidência de que isso ocorra no modelo de execução específico da Exness usado pela equipe.

11. **As proteções de conta são locais ao terminal MT5.** Risco, travas e mutex usam Terminal Global Variables; estado e arquivos são locais ao sandbox de arquivos do terminal. Logo, outra instalação MT5/VPS conectada à mesma conta não compartilha essas reservas e pode exceder o risco agregado. A documentação deve deixar explícito que o limite multi-gráfico só é agregado dentro de uma única instância de terminal.

## Diagnóstico da baixa frequência

- O preset recomendado fixa `InpStrategyMode=6` (somente Impulso), deixa scalp/tendência/grid/breakout/reversão/pontuação/day trade desligados e usa entrada H4 (`BTC_Impulso_H4.set:9-20`).
- `SetupImpulse` exige corpo estritamente acima de `InpImpulseBodyATR * ATR` e opera apenas com candle fechado; no preset o limite é 1,20 ATR (`Signals.mqh:402-412`). Poucos sinais são o comportamento esperado, não evidência de que todas as entradas SMC estejam quebradas.
- O BTC não é limitado às sessões de Londres/NY nesse preset (`InpBTCActiveSessions=false`) e o fim de semana é permitido. Portanto, esses filtros não explicam sozinho a baixa frequência do preset.
- `SpreadTooHigh` bloqueia spread acima de 0,25 ATR, e `BuildPlan` também limita spread em relação ao stop e custo total em relação ao stop (`Basket.mqh:1045-1050`, `Risk.mqh:662-666`). São proteções intencionais, mas devem ser investigadas pelos códigos `BLOCK_HIGH_SPREAD` e `BLOCK_COST_TOO_HIGH`.
- `Size` arredonda lotes para baixo segundo o passo da corretora; se o lote mínimo exceder o risco autorizado, retorna bloqueio em vez de aumentar o risco (`SymbolSpec.mqh:91-101`, `Risk.mqh:571-635`). O simulador documenta zero cestas em BTCUSDm para saldos de US$100 e US$200 e patrimônio mínimo estimado de US$304. Esses valores são do modelo de teste, não um requisito universal da Exness; conferir `BLOCK_MIN_LOT_RISK` com contrato, moeda, lote mínimo e alavancagem reais.
- Para localizar o bloqueio no demo, consultar `*_decisoes.csv`/aba STATS quando o diretório estiver disponível e agrupar `BLOCK_NEWS_UNAVAILABLE`, `BLOCK_MIN_LOT_RISK`, `BLOCK_HIGH_SPREAD`, `BLOCK_COST_TOO_HIGH`, `BLOCK_DATA_UNAVAILABLE` e `BLOCK_ORDER_REJECTED`. Se a instalação estiver limpa e a pasta `SSG` não tiver sido criada, os CSVs podem não existir.

## Cobertura dos itens C001

| Item | Resultado da auditoria |
|---|---|
| Programação/lógica e sinais | Sem defeito geral que impeça todos os sinais no preset Impulso; achados específicos acima. |
| Estratégias/conflitos | `Evaluate` escolhe um melhor sinal; preset H4 evita conflito desligando estratégias concorrentes. Estratégias self-managed não usam score mínimo padrão. |
| Timeframes M1/M2/M5/M15/M30/H1/H4 | A estrutura usa timeframes MT5 configuráveis e candles fechados; Day Trade é exceção fixa M5/M15/H1 e precisa validar a entrada M5. Os tempos menores são de estudo; os resultados financeiros não validam todos os tempos. |
| Lote mínimo, margem e risco | Volume é normalizado para baixo; lote mínimo pode bloquear entradas. Margem usa `OrderCalcMargin`, risco monetário usa `OrderCalcProfit` com fallback para tick value. Corrigir concorrência e custos omitidos nas reservas multi-gráfico. |
| Filtros | Filtros de notícias, sessão, spread, custo, regime, score e risco têm bloqueios observáveis; notícia indisponível bloqueia em demo por padrão. |
| Execução, duplicação e sincronização | Entrada tem intenção persistida antes do envio, reconcilia resultado incerto e usa mutex de conta. Ainda há as janelas de concorrência/fechamento descritas acima. |
| SL/TP, trailing e break-even | Ordem de entrada exige SL. Impulso usa trailing ATR próprio e não usa BE/parciais genéricos; score/day trade são stop/alvo fixos. O modo `TP_MONEY` está ausente. Stop do servidor é preservado na adoção após perda do estado. |
| Spread/slippage e Exness | Usa especificações do símbolo, cálculo de lucro/margem do terminal, filling e stops reportados pela corretora. Não foi executado em conta demo Exness; custos, contrato, comissão, stops/freeze e retcodes precisam de teste com o símbolo/sufixo da conta. |
| Memória/processamento | Arrays e históricos são limitados (ex.: 1.200 candles na estrutura; 900 no Day Trade/Score). O Day Trade recalcula ATR de até 900 barras por atualização M5; não identifiquei crescimento de memória ilimitado ou gargalo evidente. |
| Backtest vs demo | O testador sem CSV permite operar, enquanto a demo sem calendário bloqueia. Dados/spread/commission dos estudos não equivalem aos ticks e condições atuais da Exness. `InpCommissionPerLot` deve refletir a conta quando aplicável. |
| Indicadores e lookahead | Indicadores MQL5 leem buffers a partir do shift 1; estrutura processa candles fechados em ordem cronológica e confirma swings após os candles laterais. Score/day-time filtram candles maiores ainda não fechados no instante da decisão. Não encontrei uso futuro evidente no EA. A pesquisa inclui testes de corte do futuro; `docs/V140_RESULTADO.md` registra zero mudanças em 291 milhões de valores. |

## Verificação executada e limitações

- `SMC_SmartGrid/tests/run_tests.sh`: **218 passaram, 0 falharam** no simulador C++ traduzido. O arquivo de resultados rastreado foi restaurado após o script reorganizá-lo.
- `SMC_SmartGrid/tests/check.sh`: sintaxe traduzida compilou sem erros; mostrou avisos do shim C++ (`NULL` na assinatura simulada de `CalendarValueHistory` e parâmetros não usados). Isso não substitui o compilador MQL5.
- O repositório possui workflow de compilação MetaEditor em Windows, mas não encontrei execução desse workflow para o commit auditado (`gh run list` retornou vazio). Este ambiente Linux não executou o MetaEditor nem uma demo Exness.
- Os testes C++ validam cenários simulados, mas não comprovam concorrência real entre gráficos, semântica de pastas/arquivos do terminal, retcodes do servidor Exness ou execução do Strategy Tester com ticks reais.

### Complemento de cobertura solicitado pelo Codex

Confirmado em 2026-12-29: a cobertura existente foi ampliada para risco agregado e reservas temporárias, mas não demonstra isoladamente a atualização simultânea do bitmap de travas financeiras.

1. **Cobertura existente útil:** o simulador possui cenários para dois gráficos no mesmo ativo, reserva incerta, envio lento, reinício, teto agregado de risco e controle por magic. Esses cenários foram registrados na suíte C++ e a execução confirmou 218 casos aprovados.
2. **Cobertura que falta:** não há cenário que faça uma instância ativar emergência enquanto outra ativa perda diária ou drawdown com ambos iniciando no estado inicial zero, seguido pela inversão da ordem e por uma tentativa de entrada. O código não usa `ReadShared` nem mutex em `SetLock` (`Risk.mqh:58-66`) e `Update` (`Risk.mqh:214-263`) pode combinar duas cópias desatualizadas.
3. **Resultado estático esperado:** a primeira gravação pode substituir a segunda: a perda diária pode apagar emergência/drawdown, ou o inverso, conforme a ordem das escritas. Uma tentativa de entrada deve permanecer bloqueada quando qualquer bit crítico estiver ativo. Esse comportamento ainda não possui evidência de execução.
4. **Outros casos concorrentes sem cobertura específica:** `ResetLocks` grava o bitmap inteiro sem compartilhar uma leitura atualizada; `AcquireInstance` testa a propriedade e depois grava o token sem operação compare-and-set; `TryGrid` e `TryPyramid` calculam lote antes do mutex e não recalculam risco agregado dentro da seção crítica.
5. **Simulação limitada:** não alterei o EA e não foi possível executar MetaEditor, MT5, conta demo Exness ou Strategy Tester neste ambiente. A conclusão sobre concorrência permanece como risco técnico não reproduzido, não como falha observada em servidor real.

**Conclusão:** manter conta real bloqueada. Priorizar travas compartilhadas atômicas, revalidação de risco de expansão sob mutex, aquisição exclusiva de instância, persistência em instalação limpa e risco aberto incluindo custos; depois testar MetaEditor, MT5 demo e Strategy Tester com os ticks e parâmetros reais da Exness.
