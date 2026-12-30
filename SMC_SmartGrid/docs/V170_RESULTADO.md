# V1.70: a regra do vídeo agora está no robô

> **Substituída pela [V1.71](V171_RESULTADO.md).** Esta versão pode perder as entradas da regra do vídeo.

Só para demo, em SÓ ANÁLISE. **Ninguém sabe ainda se esta regra dá lucro: ela nunca foi medida em preço real.** Os motores antigos continuam no robô e continuam perdendo na simulação ([V162_RESULTADO.md](V162_RESULTADO.md)).

## O que ela faz (compra; a venda é o espelho)
1. **M15 dá o lado:** só compra depois de o M15 romper um topo.
2. **Recuo no M5:** espera o preço voltar 50% ou mais da última pernada, de pelo menos 3 ATR.
3. **CHoCH com força no M1:** até 25 minutos depois, um candle de corpo grande (1 ATR) fecha acima do último topo.
4. **Entrada a mercado.** Stop abaixo do fundo do recuo, com o spread. Alvo no fim da pernada. Nenhum dos dois se move.
5. **Recusa** se o alvo for menor que 1,5 vez o stop ou se o spread passar de 15% do stop.
6. **Fecha no dia**, às 16:45 de Nova York. Não abre das 16:30 às 18:00 nem no fim de semana.

Uma entrada por pernada, sem grid. Filtro de notícia e limites de perda continuam valendo. Texto completo: `colaboracao/tarefas/T040_regra_do_video.md`.

## Como usar
Presets `BTC_Regra_Video` e `XAU_Regra_Video`, pasta DayTrade_Demo. O painel diz o que falta, por exemplo "M15 de alta, recuo de 32%, espero 50%". O gráfico mostra 50%, 61,8% e 76,4%.

`InpVideoZone` exige FVG ou order block no recuo; `InpVideoRegion` exige desconto também no M15. Vêm desligados: cada um diminui as entradas.

## Limites
- **Ouro com US$ 200 ou 300:** o lote mínimo pode arriscar mais que 1%, e o robô recusa.
- Ao ligar, ele refaz a leitura pelos candles de M1 dos últimos 3 dias. A ordem dos preços dentro de cada minuto é aproximada; ao vivo, usa cada preço recebido.
- A corretora pode executar um pouco pior que o preço do sinal.
- **Fora desta versão:** POC, Wyckoff, ângulo do recuo e saída sem alvo (T042). Faltam regras em número, e a parte parecida já testada não passou.

## Verificação, só com preços inventados
- Motor do robô contra um segundo programa, escrito de outro jeito: **0 diferenças** em 50 sorteios, nas quatro versões da regra (270 sinais aceitos, 1.772 recusados).
- Casos de mesa, compra e venda: 27 de 27.
- Simulador: **509 de 509**. Presets antigos: **5.307 operações idênticas** às da V1.48; os 24 testes dos presets de demo, iguais aos da V1.61.
- MetaEditor real, execução 52831574445, código `752bc40`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.70_DEMO.zip`, EX5 SHA-256 `6696e1c3ec1f…`.
- Falta: parecer de Codex e Meta, Testador do MT5 e medir em preço real.
