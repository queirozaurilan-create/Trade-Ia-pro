# T003 · Parecer Codex · Rodada 1 de 3 · 29/12/2026

Tarefa T003_auditoria_v141.md em 75104bec8df1151fdd889669edf42bd770ed9924. Código e18fc7bf0a2133014e12cf7b2f9ae3bbfae27668. Consideradas resposta T001_claude_resposta.md e revisão ef98dcf. Caminhos sob SMC_SmartGrid.

**Alta — preço futuro potencial.** tests/scenarios.inc:26–27 redefine swap com a abertura do próximo registro de cada ativo sem exigir que o tempo dele seja o tempo corrente. Com posição de ouro aberta e somente BTC cotando no sábado, alterar exclusivamente a abertura do ouro na segunda. Registrar a taxa no sábado e o débito antes da reabertura. A taxa calculada pode mudar. O impacto no saldo depende de rollSwap e do calendário. Usar última cotação conhecida e calendário por símbolo. Inverter também a ordem dos símbolos no minuto comum, pois bar processa um ativo inteiro antes do seguinte. Comparar bloqueios, pico e queda.

**Alta — salto de relógio.** Risk.mqh:17,148–158 usa valor absoluto da diferença de TimeLocal. Simular relógio voltando 61 s logo depois de A renovar e antes de OrderSend em Execution.mqh:86–88. B pode tomar a trava mesmo com A ativo. Repetir com avanço de 61 s. Exigir uma única abertura confirmada e conciliação de envio pendente antes de retomar. Usar tempo monotônico na sessão e recuperação explícita após reinício. Não confirmei duplicação real nem cobertura de todos os caminhos. Suspender conclusão sobre risco até reproduzir em ambiente controlado.

Limites — leitura estática de arquivos e tabelas. Sem execução do código, backtest independente, ordens ou mudança de configuração.
