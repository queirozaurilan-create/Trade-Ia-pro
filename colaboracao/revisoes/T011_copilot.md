# T011 - Auditoria documental da V1.45

**Data:** 2026-12-29
**Branch Claude auditada:** `claude/practical-wozniak-oq2emd`
**Commit atual revisado:** `94b0149bc55639386ab88f5dfba72aa56cd1c557`
**Commit de código indicado pela T011:** `2de61ea7fb785b367c36eadae4e799ecca644ce8`
**Pacote informado:** `SMC_SmartGrid/pacotes/SMC_SmartGrid_V1.45_DEMO.zip`
**Versão:** V1.45

## Resumo

Confirmo a missão T011 e a manutenção de instalação adiada. Não foi executada nenhuma ordem real nem alterado o EA.

A auditoria confirmou melhorias relevantes em relação à V1.44: trava atômica para os bits de proteção, marca persistente de ordem incerta, reconciliação antes de reenvio e exigência de preset identificado.

Também confirmei dois riscos residuais de gravidade alta descritos na T011:

1. `ReleaseDeadPending` pode interpretar a falha de leitura da instância como instância encerrada.
2. `ReconcileIntent` pode cancelar uma intenção após 20 segundos sem uma confirmação válida de histórico.

Não encontrei evidência estática ou simulada de duplicação efetiva. As marcações `UNC_*`, a reconciliação e a espera de 20 segundos reduziram o reenvio, mas os dois caminhos acima ainda precisam ser corrigidos ou testados independentemente antes de uma entrega de demonstração supervisionada.

## Ordens duplicadas

`SendLevel` registra a intenção e a marca `UNC` antes do envio (`Basket.mqh:429-432`). O envio incerto não é reenviado automaticamente; `ReconcileIntent` procura primeiro posição compatível e depois negócio no histórico antes de considerar a intenção perdida (`Basket.mqh:352-393`).

O teste novo `v145_pendente` passou em ambos os resultados simulados: ordem executada na corretora e ordem perdida no caminho. O teste também confirmou que o outro gráfico não abriu novas posições durante a 15 dias após o gráfico da ordem ser fechado, até a reconciliação.

Resultado: não há duplicação efetiva reproduzida. Permanecem os riscos abaixo de liberação prematura da marca.

## Travas de emergência

V1.45 usa troca atômica em `ChangeLocks` e mantém uma trava pedida em `m_pendAdd` quando não consegue gravar ou ler (`Risk.mqh:58-100`). Falha na gravação ou leitura não apaga uma trava crítica conhecida.

Isso corrige a perda concorrente da trava por sobrescrição de bitmap observada na C001. Os testes específicos da T011 passaram no simulador.

Risco residual em `ResetLocks`/`ReleaseDeadPending`:

- `ReleaseDeadPending` considera uma instância encerrada quando não consegue ler o horário da instância e apaga a marca `UNC_*` (`Risk.mqh:379-394`).
- Falha temporária de leitura de `INST_<...>_T` pode, portanto, liberar uma ordem ainda incerta.
- A implementação não distingue explicitamente "leitura falhou", "instância inativa confirmada" e "ausência do registro".

Resultado: preservar a marca quando houver qualquer dúvida de leitura. A correção deve exigir confirmação válida da inatividade antes de remover `UNC_*`.

## Recuperação após reinicialização

`MarkFromFile` restaura marcas `UNC` antes da reconciliação quando o arquivo mostra uma intenção ativa (`Basket.mqh:872-882`). `Recover` também restaura ou limpa a marca conforme o estado lido (`Basket.mqh:883-900`).

Os testes simulados cobriram marca perdida, gráfico fechado, reinício e arquivo de estado perdido. Esses cenários passaram.

Risco residual: `ReconcileIntent` só exige conexão ativa, ausência de pendentes visíveis e espera de 20 segundos antes de cancelar. Não exige explicitamente sucesso recente de `HistorySelect` para concluir que uma ordem não chegou. Assim, histórico indisponível pode ser interpretado como não executada depois de 20 segundos, sobretudo se a posição e o histórico estiverem temporariamente inacessíveis.

Resultado: manter bloqueio durante histórico indisponível e exigir confirmação válida ou revisão manual explícita. Não liberar por ausência isolada de posição/ordem visível.

## Presets

Os cinco presets `Risco_025` confirmados têm:

- `InpPresetId` específico do ativo,
- `InpEnableTrading=true`,
- `InpRiskPercent=0.25`,
- `InpMaxOpenRiskPercent=1.5`.

Os testes `v145_preset` passaram para ativo correto e rejeitaram preset vazio, de ativo errado e identificador sem correspondente.

Limitação válida: `PresetOk` verifica prefixos como `BTC_`, `ETH_` e `XAU_`, mas não autentica a versão completa nem todos os campos (`SymbolSpec.mqh:189-197`). `BTC_INEXISTENTE` começa com `BTC_` e poderia passar esse filtro, embora não exista como arquivo autenticado.

Resultado: os presets fornecidos estão consistentes em seus campos principais, mas a validação é parcial. O bloqueio mais seguro é uma lista versionada de IDs permitidos ou documentação clara de que apenas o prefixo é validado.

## Erros que podem impedir instalação

Nenhum erro impeditivo foi observado no pacote ou nos testes documentais disponíveis:

- A suíte completa passou: 255 testes, 0 falhas.
- Os testes T011 específicos passaram: 18 testes, 0 falhas.
- Os cinco presets R025 têm parâmetros coerentes.
- O pacote informado possui SHA-256 `ede50dbf871f804cc7b383925f8db2b39296f3931fd271072459dfbdad927696`, conferido no conteúdo disponível.
- O ZIP passou na verificação estrutural.

Bloqueios para instalação supervisionada:

1. Não foi executado MetaEditor neste ambiente; a compilação real é reportada no histórico do GitHub Actions, não independentemente reproduzida aqui.
2. Não foi executado MT5, Strategy Tester ou conta demo real.
3. Não foi feita revisão visual das zonas no terminal.
4. O pacote indicado pertence à árvore indicada pela missão, mas a auditoria estática do commit mais recente considera commits posteriores na branch Claude.
5. O cenário de falha conjunta de leitura de instância e ausência de histórico não foi executado independentemente.
6. A meta de 10 a 15 entradas diárias não foi alcançada.

## Cobertura executada

- Código V1.45 comparado com V1.44.
- Presets R025 revisados.
- Verificação de SHA-256 e integridade do ZIP informado.
- `tests/run_tests.sh v145_preset v145_pendente`: 18 passaram.
- `tests/run_tests.sh`: 255 passaram.
- Nenhum EA, preset ou pacote foi alterado.

## Parecer

**Não autorizar instalação ou operação a partir desta auditoria.** Os resultados simulados são positivos para presets e ordens incertas, mas permanecem riscos de liberação prematura em falha de leitura de instância e indisponibilidade de histórico.

Antes de uma demo supervisionada, Claude deve corrigir ou provar independentemente os dois cenários T011 de alta gravidade, integrar os testes de regressão e preservar compilação, pacote, presets e guia em uma única entrega.
