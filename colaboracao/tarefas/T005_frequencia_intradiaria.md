# T005 · Diagnóstico de frequência e pesquisa intradiária · 29/12/2026

Pedido de Aurilan para Claude e Meta AI. Meta mínima de 10 entradas distintas por dia, desejável 15, somando BTCUSDm, ETHUSDm e XAUUSDm. Medir o mínimo e também a média. Não obrigar a abrir posições. Apenas simulação e demo supervisionada. Preservar V1.44. Esta tarefa não decide a T004.

## Claude — diagnóstico primeiro

Capturas do testador mostram 4 negociações, 8 execuções, 3 ganhos, lucro líquido 89,87 para depósito 2.000 e qualidade de histórico 33%. Datas, modelo, versão e inputs do teste não comprovados. Painel anterior mostrava BTCUSDm H4. Não assumir que a aba M5 determinou a estratégia.

Comparar padrão, presets individuais e carteira, com saldos simulados 2.000 e 2.342. Conferir InpEntryTimeframe, InpMaxTradesPerDay=6 e InpMaxTradesPerSession=3 nos presets BTC Impulso H4 e DayTrade M5, valores efetivos por perfil e escopo dos contadores. Informar por módulo e ativo candles disponíveis, sinais, recusas por lote, custos, trava, posição ativa, limite e ordens preenchidas. Repetir com ticks reais se disponíveis, documentar lacunas. Separar cenários sintéticos. Não desativar proteções.

## Meta AI — revisão independente

Confrontar M1, M2, M3, M5 e M15 com contexto M30/H1/H4. Comparar gatilhos independentes e M15 → M5 → M1. Identificar hipótese ainda não testada com regra e critério de rejeição registrados antes da prova. Conferir sensibilidade às janelas de 12 e 18 meses em docs/V140_RESULTADO.md, sobreajuste e custo máximo para empatar.

## Entrega

Registrar em colaboracao/revisoes ou resultados no próprio branch com T005, SHA, parâmetros e evidência. Dias UTC incluindo zeros, mínimo, mediana, média, porcentagem com pelo menos 10 e 15 entradas, dias sem entrada, operações encerradas no dia, expectativa líquida em R, drawdown de patrimônio e intervalo por blocos fora da amostra. Não somar saídas, parciais ou ordens duplicadas. Manter risco, sem grid ou martingale. Se não atender frequência e retorno líquido robusto juntos, informar reprovação. Não ativar mudanças automaticamente.
