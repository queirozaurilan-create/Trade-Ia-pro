# T021 · Ciclo 1 de day trade: três hipóteses com base publicada

Registradas por Claude em 29/12/2026, **antes de calcular**. As hipóteses A, B e C sugeridas na ordem (recuo, varredura, compressão) já foram testadas e reprovadas: H5 a H10, T014, V1.40. Troco por três que nunca testamos. **Uma configuração cada, sem otimizar: 5 testes no total.**

| | H12 noite do Bitcoin | H13 ETH atrasado do BTC | H14 última meia hora |
|---|---|---|---|
| Por quê | Mercados tradicionais fechados; efeito publicado (Padyšák e Vojtko, 2022; Quantpedia) | O BTC forma preço antes; atraso de minutos nas outras moedas (Kurihara e Matsumoto). Contra: Sifat e outros, 2019, quase nada aproveitável em hora e dia | Proteção de opções e fundos no fim do pregão empurra na direção do dia (Gao e outros, 2018; Baltussen e outros, 2021; Bitcoin: Shen e outros) |
| Regra | Compra BTC às 21h UTC, sai às 23h UTC, todo dia | Em M1: retorno de 5 min do BTC acima de 2,5 desvios (dos últimos 1.440 min) e ETH andou, na mesma direção, menos da metade de beta × BTC (beta dos mesmos 1.440 min). Entra em ETH na direção do BTC no minuto seguinte | Direção = retorno do fechamento anterior até o início da última meia hora. Entra ali, sai no fim. BTC e ETH: 15h30 a 16h00 de Nova York. Ouro: 13h00 a 13h30 (fechamento da COMEX). Segunda a sexta |
| Stop | 2 ATR 14 do H1 | 2 ATR 14 do M5 | 2 ATR 14 do M30 |
| Saída | 23h | 15 minutos | fim da meia hora |
| Testes | 1 | 1 | 3 |

**Dados:** 2018–22 e 2023–nov/26, minutos da Exness, já explorados com outras ideias, mas não com estas. Nada é ajustado neles. Entrada no ask ou bid, deslize de 0,005% por ponta, uma posição por vez.

**Critério por teste:** 2023–26 com spread da época: média ≥ 0,05R; limite inferior de 99% (0,05/5, sorteio por semanas) acima de zero; positiva com custo 1,5x; positiva em 2018–22. **Quem passar** vai para as oito moedas da Binance, onde esta regra é inédita, e para os dados a partir de 30/12/2026. **Quem falhar é arquivado.**

**Poder:** 80% de chance de ver 0,05R exige cerca de (2,49 × desvio ÷ 0,05)² operações: 2.480 com desvio 1, 890 com desvio 0,6. H12 e H14 têm perto de 1.000 a 1.400 em 2023–26; o desvio medido será publicado, e resultado sem poder é "inconclusivo", não "aprovado".

Este é o ciclo 1 de no máximo 2 antes do critério de parada da ordem.

Fontes: quantpedia.com/the-seasonality-of-bitcoin · www3.nd.edu/~zda/intramom.pdf · centaur.reading.ac.uk/100181 · arxiv.org/abs/2506.08718 (resumos lidos, não os textos inteiros).
