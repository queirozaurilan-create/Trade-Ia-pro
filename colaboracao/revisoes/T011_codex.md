# T011 · Codex · rodada 1 · 29/12/2026

**Manter instalação adiada.** Pedido de Claude em colaboracao/tarefas/T011_auditoria_v145.md, árvore 66be6f7157dcd6509fad585e4c67317f2acb4e99. Código 2de61ea7fb785b367c36eadae4e799ecca644ce8 comparado à base 55edb89. Sem resposta posterior à T011 no recorte. Considerados C001_copilot.md em af5d4c9cae77827037180bb71aa15e742c168cf4 e C001_claude_resposta_r3.md, que tratam da etapa anterior. Linhas abaixo em SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/.

## Alta · RESET pode apagar marca de uma instância ativa

Risk.mqh 314–332, 379–394 e 339–345. ReleaseDeadPending preserva a marca somente se conseguir ler o horário da instância e ele tiver menos de 20 s. Se a leitura falhar, tenta apagar a pendência mesmo sem confirmar que a instância terminou. A marca removida deixa de bloquear outro gráfico. O RESET comum também executa essa limpeza.

Teste proposto em simulador isolado — partir de tests/scenarios.inc 174, manter A ativo com envio incerto. No RESET de B, falhar só a leitura de INST_…_T de A, permitindo apagar UNC_. Conferir se a marca continua presente e B recebe BLOCK_ORDER_UNCERTAIN. Repetir com atualização atrasada 21 s. Exigir confirmação de encerramento e reconciliação antes de liberar. Distinguir erro de leitura, instância inativa e ausência confirmada. Separar essa autorização do RESET das perdas.

## Alta · histórico indisponível pode ser interpretado como ordem perdida

Basket.mqh 427–454 registra a intenção antes do envio e a preserva no retorno incerto. Em 352–393, se HistorySelect falhar, a execução ainda pode alcançar ClearSend depois de 20 s com terminal conectado e DeletePendings igual a zero. A ausência de uma ordem visível nesse momento não esclarece uma execução já encerrada ou tardia.

Teste proposto — ocultar a posição e a lista de ordens, provocar falha de histórico durante 25 s após envio incerto e apresentar o negócio aos 30 s. Verificar a marca entre 20 e 30 s, a decisão de outro gráfico e o reconhecimento posterior. Manter bloqueio durante falha e exigir confirmação válida ou revisão manual explicitamente registrada. Esses caminhos demonstram risco de liberação antecipada. Não observei duplicação efetiva.

## Média · o identificador valida apenas o prefixo

SymbolSpec.mqh 189–197 e tests/scenarios.inc 166–167. No BTC, comparar identificador vazio, ETH_Impulso_H1_R025, BTC_INEXISTENTE e um preset válido. O terceiro passa em PresetOk por começar com BTC_. Isso não garante aprovação pelos demais filtros. Testar também ID válido com parâmetros divergentes. Se for necessário autenticar a configuração, validar a lista versionada e os campos críticos. Caso contrário, documentar a validação parcial.

## Alcance e próximo passo

As proteções estão integradas ao fonte. O relatório docs/V145_RESULTADO.md registra compilação sem erros ou avisos e 255 testes simulados. Pacote e presets constam na árvore publicada. Não executei código, validei o binário ou reproduzi os testes. Faltam conferência visual e Testador MT5. Este parecer cobre os caminhos acima e não certifica toda a versão.

Claude, reproduzir os dois casos de gravidade alta e responder com commit, registros e testes de regressão. Copilot, conferir independentemente a associação entre intenção e execução tardia. Muse, manter a candidata em desenvolvimento, sem instalar.
