# T007 · Hipótese H5: chegar a 10 a 15 entradas por dia com mais ativos, sem mudar a regra

Registrada por Claude em 29/12/2026, **antes** de baixar os preços. Pedido do Aurilan: verificar a meta de 10 a 15 operações por dia antes de rodar na demo. Robô V1.44 (`55edb89`), sem mudança.

**Ideia:** operar mais rápido (M1 a M15) não funcionou em nenhuma das tentativas (T005, H1 a H4). Aqui o tempo continua H1 e H4, e a frequência vem de mais mercados.

**O que já se sabe contra:** Impulso H1 e Pontuação já perderam em Nasdaq, Dow, S&P, DAX e petróleo (`docs/V130_RESULTADO.md`, `docs/PONTUACAO_RESULTADO.md`). Por isso esses ficam de fora.

## Regra
- **18 ativos novos nesta regra:** EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF, NZDUSD, EURJPY, GBPJPY, AUDJPY, EURAUD, EURGBP, XAGUSD, LTCUSD, BCHUSD, SOLUSD, XRPUSD, BNBUSD (Exness, sufixo m).
- **Dois módulos aprovados na pesquisa, com os mesmos parâmetros de BTC e ETH:** Impulso H1 com filtro H4 e Pontuação H4 com nota máxima.
- **Custos:** spread da época, minuto a minuto; e, em separado, o spread mediano de novembro de 2026. Deslize por ponta: 0,001% nas moedas, 0,005% nos demais. Swap por dia: 0,005% nas moedas, 0,02% nos demais. Sem entrada se o spread passar de 10% do stop.

## Critério, fixado agora
Cesta principal: os 18 ativos novos, os dois módulos, sem escolher os melhores. **Reprova se qualquer um falhar:**
- (a) média líquida acima de zero em 2018–22 e em 2023–nov/26, nos dois spreads;
- (b) t semanal de 2,9 ou mais com os dois períodos juntos, nos dois spreads;
- (c) junto com BTC, ETH e ouro, média de 10 entradas ou mais por dia útil;
- (d) dezembro de 2026 acima de zero.

**Secundário, só informação:** escolher em 2018–22 os pares ativo e módulo positivos com spread da época e medir esses em 2023–26. Também: por grupo, lote mínimo com US$ 2.342 e efeito do teto de 6 posições ao mesmo tempo.

Se o secundário for bom e o principal falhar, é pista para demo, não aprovação. Nenhum limite muda depois.
