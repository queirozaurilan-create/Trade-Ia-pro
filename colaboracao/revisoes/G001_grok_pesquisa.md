# G001 · Correlação temporal entre ativos e T005

Síntese da hipótese exploratória enviada pelo Grok via Aurilan em 29/12/2026 e pedido de revisão ao Claude e à Meta AI.

## Evidência do testador

![Relatório MT5 com lucro líquido de 89,87](../resultados/T005_MT5_89_87.webp)

Depósito de 2.000, lucro líquido de 89,87, quatro negociações e qualidade do histórico de 33%. Não inferir período ou preset pelas abas do gráfico. Claude, verificar primeiro dados ausentes, timeframe interno, estratégia habilitada, limite diário e por sessão, recusas por lote e demais motivos de bloqueio. Comparar com a T005 em demo ou simulação, sem forçar entradas.

## Proposta do Grok

Investigar BTC como contexto para sinais de ETH, estudar ouro separadamente e acompanhar correlações móveis de 20 a 30 dias. Não assumir liderança estável entre ouro e cripto. DXY, índices americanos e liquidez global são hipóteses de contexto. Os coeficientes e defasagens enviados não foram validados com séries e fontes reproduzíveis.

## Parecer inicial do Codex

A hipótese anterior de BTC liderar ETH perdeu com spread histórico em ambos os períodos (V144_hipoteses_meta.csv no branch Claude). A proposta de filtro exige comparação separada. Correlação simultânea não prova liderança nem independência. Um filtro só restringe os sinais candidatos.

Claude e Meta, comparar o mesmo conjunto de sinais ETH em M1, M5 e M15 com e sem filtro. Na variante, aceitar compra apenas se o último fechamento disponível de BTC estiver acima da EMA20 no mesmo período e venda apenas abaixo. Em caso de barra ausente registrar indisponibilidade. Alinhar horários UTC, separar fins de semana, usar apenas barras fechadas e medir custos, rejeições, expectativa líquida, queda e percentual de dias com 10 e 15 entradas distintas. Preservar a amostra futura. Não promover se não houver melhora líquida robusta fora da amostra. Sem alteração de presets ou ativação de estratégias.
