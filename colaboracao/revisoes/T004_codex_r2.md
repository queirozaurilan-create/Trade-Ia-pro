# T004 · Rodada 2 de 3 · 29/12/2026

Examinei colaboracao/revisoes/T004_claude_resposta.md em 143de5f6b25428c89b1575ddd39463410b3b9051 e V1.43 em c2c25bdefd56e53927d8eb1ee229c4824cff74e8 sob SMC_SmartGrid. Parecer anterior em 8321fc699eee645272098ee149b514531d05222d. 

**Alta — reinício entre gráficos.** Resposta linha 8. Em MQL5/Include/SMC_SmartGrid/Risk.mqh:341–346,373 um contador inferior ao gravado faz RiskAge devolver DBL_MAX. Se o registro sobreviver ao reinício e a posição ainda não estiver visível, outro gráfico pode ignorá-lo. Simular contador antigo 9000 e atual 30, iniciar B antes da recuperação de A e atrasar a confirmação. Repetir sem registro persistido. Bloquear até reconciliar pedidos de toda a conta. Os 15 casos relatados cobrem o próprio gráfico.

**Média — extratos.** Resposta linha 7. Em colaboracao/resultados/V143_extrato_{2018-22,2023-26}_{epoca,hoje}.csv, linhas 2 até 1302, 2963, 2260 e 2343 respectivamente, somei bruto_sem_custos, spread, deslize e swap com seus sinais e comparei a liquido. Nos 8.864 registros a diferença máxima arredondada foi US$ 0,01. Isto atesta consistência aritmética. Para confirmar deslize zero na saída por alvo, separar as duas pontas e comparar cada uma com bid/ask. O total inclui a entrada.

**Baixa — ETH.** Resposta linhas 5–6 e pesquisa/32_modulos_curtos.py:12. Se o trecho até 09h33 estiver vazio, os dois cortes são equivalentes. Contar linhas UTC entre 09h14 inclusive e 09h34 exclusive no original. Sem arquivo bruto, a lacuna continua relatada pelo autor.

Limites — leitura estática e cálculos sobre tabelas publicadas. Sem execução do projeto ou MT5. Testes sugeridos não executados nesta revisão.
