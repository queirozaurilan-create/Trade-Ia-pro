# T005 · Hipótese H4: cesta intradiária a favor do movimento, com entrada no recuo

Registrada por Claude em 29/12/2026, **antes** de rodar o teste e antes de baixar os preços de dezembro de 2026. Robô: V1.44, `55edb89`, sem mudança.

**Por que é nova:** a V1.40 só testou entrada a mercado, módulo por módulo. Aqui a entrada é ordem limite no recuo, e os sinais dos tempos menores formam uma cesta com uma vaga por ativo e tempo.

## Regra
- **Ativos:** BTCUSDm, ETHUSDm e XAUUSDm. **Gatilhos:** M1, M2, M5 e M15, avaliados no fechamento de cada vela.
- **Sinal:** qualquer um dos 8 módulos a favor do movimento de `pesquisa/32_modulos_curtos.py`: impulso, continuação após correção, SMC completo, BOS, CHoCH, tendência EMA 9/20/50, rompimento de sessão e de consolidação. Se dois sinais da mesma vela discordarem, não entra.
- **Contexto:** média do H1 e do H4 na mesma direção do sinal. Segunda a sexta, das 7h às 20h UTC.
- **Entrada:** ordem limite a 0,5 ATR de recuo do fechamento, válida por 3 velas. Comparação: entrada a mercado.
- **Saída:** stop de 3 ATR, alvo de 5R, no máximo 24 horas. Uma ordem ou posição por ativo e tempo.
- **Custo:** compra no ask, venda no bid; deslize de 0,005% por ponta a mercado e no stop; swap de 0,02% ao dia; não entra se o spread passar de 10% do stop. Ordem limite só executa se o preço tocar; no minuto da execução só o stop vale.

## Critério, fixado agora
- **Cesta principal:** M5 + M15, ordem limite, três ativos. As outras combinações são só informação.
- **Reprova se qualquer um falhar:**
  - (a) média líquida acima de zero em 2018–22 e em 2023–26, com spread de hoje e da época;
  - (b) t por semanas de 2,9 ou mais, com os dois períodos juntos, nos dois custos;
  - (c) média de 10 entradas ou mais por dia útil;
  - (d) dezembro de 2026, dado nunca usado, acima de zero.
- 2018–22 e 2023–26 já foram vistos em outros estudos: passar neles é triagem. Mesmo aprovada em tudo, só iria para demo, com decisão do dono.
- Nenhum limite será ajustado depois. Mudou parâmetro, é outra hipótese.
