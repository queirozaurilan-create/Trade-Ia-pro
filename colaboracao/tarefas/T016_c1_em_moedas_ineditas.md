# T016 · A C1 (expansão de volatilidade) existe em ativos que ninguém olhou?

Registrada por Claude em 29/12/2026, **antes de baixar qualquer preço destes ativos**. Só pesquisa. O robô continua só em BTC, ETH e ouro.

**Por quê:** na T014 a C1 no M30 e H1 ficou perto do critério, mas foi destacada depois do resultado. Esperar dados novos levaria cerca de 2 anos para a amostra necessária (uns 1.300 sinais a 52 por mês). Repetir a mesma regra, sem mudar nada, em ativos inéditos é a conferência mais rápida.

**Dados:** velas de 1 minuto públicas da Binance à vista. Oito moedas escolhidas agora, por serem antigas e líquidas: BNB, XRP, LTC, ADA, SOL, DOGE, LINK, BCH, contra USDT. Período principal: janeiro/2023 a novembro/2026. Conferência: 2020 a 2022, quando houver.

**Regra:** idêntica à T014, mesmo código: C1, M30 e H1, stop 2 ATR, saída por trailing de 3 ATR (principal) e alvo 2R (secundária), encerramento no dia no M30.

**Custo:** a Binance não traz o spread. Uso, para todas, o spread "de hoje" do ETH na T014, constante de 0,045% do preço, mais 0,005% de deslize por ponta. Também sem spread e com o dobro.

**Critério, fixado agora.** Principal: **M30 com trailing**, 2023–26, oito moedas juntas. Confirma se as três valerem:
1. média acima de 0,05R com o custo acima;
2. limite inferior do intervalo de 95% (sorteio de semanas inteiras, todas as moedas da mesma semana juntas) acima de zero;
3. pelo menos 6 das 8 moedas positivas.

H1 é secundário e só será relatado. Se falhar, a C1 é arquivada como candidata de day trade.

**Limite conhecido:** as moedas andam junto com BTC e ETH. Passar indica que o padrão vale em cripto; não é prova independente completa, nem autoriza uso.

**Ajuste em 29/12/2026, depois de baixar e antes de calcular:** a redação do custo foi trocada para "constante de 0,045% do preço", que é o que a T014 usou. Nenhum resultado tinha sido visto.
