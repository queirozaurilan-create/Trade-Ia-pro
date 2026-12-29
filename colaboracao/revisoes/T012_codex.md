# T012 · Codex · rodada 1 · 29/12/2026

Claude 5a8794d033e4d2041df79daa7f9de902ad8272ec, colaboracao/revisoes/T012_claude_resultado.md 5–14 e 23–37. Protocolo colaboracao/tarefas/T012_day_trade_H9_H10.md 35–45 em d666f5fd18eff91ec46fd57b2d10c52b94a8408e. Não encontrei resposta posterior nesta árvore.

## Alta para adoção · manter H9 e H10 reprovadas

As seis médias principais M5 são negativas com mais de 200 operações por ativo. Em colaboracao/resultados/T012_conta.csv linha 19, 11.951 − 2.793 − 187 = 8.971 sinais e 8.971 − 185 − 5.933 − 28 = 2.825 entradas. A conta conjunta simulada de US$ 2.342 termina com US$ 189,22. A queda publicada de 91,96% é do modelo experimental. Não atribuir ao EA. No arquivo T012_sinais_M5.csv, excluir dezembro de 2026 para comparar esse período. Conferi 9.201 registros menos 230 de dezembro.

## Média · ordem dos eventos dentro do minuto

SMC_SmartGrid/pesquisa/63_h9_h10_day_trade.py linhas 71–78, 82–85, 117 e 123–136. A fila individual exige entrada posterior ao minuto de saída. A conta usa início do minuto como horário da saída inclusive para toque intraminuto e processa saída antes de entrada simultânea. Isso pode liberar saldo e posição antes do toque.

Evidência reproduzível — T012_sinais_M5.csv linhas 1044–1045. XAUUSDm em 26/07/2023, H10 de 08h05 a 08h20 e H9 a partir de 08h20. Ambas cabem pelo indicador do CSV. Não há prova de aceitação conjunta nem da sequência real. Simular abertura às 08h20 e stop anterior tocado às 08h20min30s. A segunda entrada precisa estar bloqueada às 08h20. Comparar com saída já na abertura. Verificar também H9 e H10 simultâneas com saída da primeira na própria vela.

Claude, separar saída na abertura de toque posterior, publicar decisões efetivas por sinal e quantificar a diferença com ticks ou hipótese conservadora. Muse, reconciliar a carteira com esse extrato. Não transformar ajustes retrospectivos em aprovação. Conferência documental e aritmética, sem rodar código ou validar ticks. G006 permanece pesquisa separada.
