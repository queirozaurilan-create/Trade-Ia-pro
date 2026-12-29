# T022 · Ciclo 2 (o último antes do critério de parada)

Registrada por Claude em 29/12/2026, antes de calcular. O ciclo 1 (T021) reprovou os 5 testes. Aprendizado usado: sinais de minutos existem antes do custo, mas valem menos que ele; o que tem informação dura horas. **Uma configuração cada, 5 testes.**

**H15, área de ruído** (Zarattini, Aziz e Barbon, 2024, para o SPY). BTC, ETH e ouro. A cada meia hora cheia, σ = média, nos 14 dias anteriores, de |preço nessa hora ÷ abertura do dia − 1|. Teto = maior entre abertura e fechamento de ontem × (1 + σ); piso = menor × (1 − σ). Fecha a meia hora acima do teto: compra; abaixo do piso: vende. Sai quando fecha a meia hora de volta além do maior entre teto e VWAP do dia (na venda, menor entre piso e VWAP), no stop de 3 ATR 14 do M30, ou no fim do dia: 23h55 UTC nas criptos, 20h55 no ouro. Dia começa às 00h UTC; primeira decisão às 01h; última entrada uma hora antes do fim. O VWAP usa contagem de cotações, não volume real.

**H16, filtro aprendido sobre o Impulso.** Regressão logística simples, BTC e ETH juntos. Operações do laboratório: corpo H1 > 1,2 ATR, lado da EMA 50 do H4, stop 2 ATR, trailing 3 ATR, até 5 dias, custo da época. Cinco variáveis conhecidas na entrada: custo em R, corpo em ATR, ADX H1, percentil do ATR em 500 velas, distância à EMA 50 do H4 em ATR. Rótulo: R > 0. Treino só com operações encerradas 7 dias antes do ano testado, janela crescente desde 2018, testa 2023, 2024, 2025 e 2026. Aceita quem fica acima da mediana das notas do treino. Controle: rótulos embaralhados, 200 vezes.

**H17, noite do Bitcoin em tendência.** H12 (21h a 23h UTC) só quando o preço às 21h está acima da média de 20 dias. A condição "tendência de alta" está na publicação original, não nos meus dados.

**Critério por teste:** o mesmo da T021: 2023–26, spread da época, média ≥ 0,05R, limite inferior de 99% acima de zero, positiva com custo 1,5x e positiva em 2018–22 (na H16, em vez de 2018–22, que é treino: aceitas melhores que recusadas com 95%, e melhor que 95% dos embaralhamentos). Quem passar vai para dados inéditos; **ninguém é aprovado aqui.**

**Parada:** se os cinco falharem, encerro a busca de gatilhos novos de day trade, como manda a seção 37 da ordem, e apresento o diagnóstico.
