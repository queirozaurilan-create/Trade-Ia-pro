# T037 · Fibonacci + SMC com gatilho no M1 · rascunho 1 · **REGISTRADA, NADA MEDIDO, NADA NO ROBÔ**

**Origem:** resumo de três vídeos públicos de @genissonsilva_fx (reels Dfcr8FdBVOj, DflWKbOhOqO, DfkQF6yhKSN), enviado por Aurilan em 30/12/2026. **Eu não vi os vídeos**, só o resumo. É a regra como o autor explica, sem resultado verificado. Tarefa separada: **não altera a T034 nem o commit em conferência na T036.** Base das convenções: §2, §3 e §5 da T034 em `dc519d7`.

## 1. O que é novo em relação à T034
| Ideia dos vídeos | Já existe na T034? | O que faço |
|---|---|---|
| Retração de 50%, 61,8%, 78,6% | Sim, em faixas separadas | Uma faixa só, 50% a 78,6% |
| Prêmio e desconto pelo 50% | **É a mesma coisa.** Quem espera retração de 50% ou mais já está no desconto da pernada | Não conta como filtro extra |
| FVG, OB ou liquidez obrigatórios | Em C, com varredura **e** zona | Aqui basta **uma** das três, dentro da faixa |
| M15 define o lado | Não; o H1 era só anotado | **Novo** |
| CHoCH no M1 com deslocamento | B usa o rompimento, sem exigir força | **Novo:** exige força |
| Engolfo e rejeição no M1 | Não | **Novo:** segunda variante |
| Rompimento de microestrutura com deslocamento | - | É o próprio CHoCH; não conta duas vezes |
| Falso rompimento com retorno | Parecido com a varredura | Entra como confluência, não como gatilho |
| Rompimento com reteste | Não | **Fora.** Seria outra tentativa |

## 2. Regra (texto para compra; venda é o espelho)
Os vídeos não dão números. **Tudo marcado com † é escolha minha**, fixada antes de olhar resultado.

1. **Lado, M15 †:** último pivô rompido por fechamento, com pivô de 2 candles de cada lado. Rompeu topo = só compra. Rompeu fundo = só venda. Precisa estar válido no toque e no sinal.
2. **Pernada, M5 †:** a do §3 da T034, com tamanho mínimo de 3 ATR e prazo de 60 candles. **Sem** exigir FVG dentro dela, porque a confluência é cobrada na faixa.
3. **Faixa:** 50% a 78,6%. Vale o primeiro toque. Bid abaixo da origem ou de volta à ponta encerra.
4. **Confluência**, no M5, com cotação dentro da faixa, pelo menos uma:
   - FVG vivo que cruza a faixa;
   - OB vivo que cruza a faixa, como em C;
   - liquidez †: o preço passa abaixo de um pivô de fundo do M5 que está dentro da faixa, e um M1 fecha de volta acima dele.
5. **Gatilho no M1**, até 25 minutos depois do toque †:
   - **G1, CHoCH com deslocamento:** M1 fecha acima do pivô de topo mais recente formado depois da ponta, com corpo de pelo menos 1 ATR(14) do M1 †.
   - **G2, candle de reação †:** engolfo (fecha acima da abertura do candle vermelho anterior e abre no fechamento dele ou abaixo) **ou** rejeição (pavio de baixo com pelo menos 60% do candle e fechamento no terço de cima). O candle precisa tocar a faixa.
6. **Stop:** abaixo do menor preço entre o toque e o sinal, com a folga de spread da T034.
7. **Alvo:** fim da pernada, 0%.
8. **Execução, custo, horários e recusas:** iguais aos da T034, inclusive spread até 15% do stop e alvo de pelo menos 1,5 vez o stop.

**Células: 4.** G1 e G2, em BTC e ouro. Uma entrada por pernada e por célula.

## 3. Comparação e critério
- **Contraste 1:** mesma pernada, mesmo gatilho, faixa deslocada em −25, −15, +10 e +20 pontos. Mostra se o Fibonacci importa.
- **Contraste 2:** mesma regra **sem** exigir a confluência. Mostra se o SMC importa.
- **Contraste 3:** mesmo gatilho no lado do M15, **sem** pernada nem faixa, na mesma hora e volatilidade. É o controle sem retração.
- São 4 médias e 12 contrastes. A correção usa **52 medidas**: estas 16 mais as 36 da T034, porque os dados são os mesmos.
- **Passa** se o limite inferior da média e o do contraste 1 ficarem acima de zero, e a média no estresse também. Os contrastes 2 e 3 dizem o que se pode afirmar sobre o SMC e a retração. Mínimo de 400 operações.
- **Dados de exploração:** os da T034, já usados, que não confirmam nada. **Confirmação:** só ticks depois do congelamento desta tarefa e nunca antes de 04/01/2027.
- Quantidade por dia e acerto são relatados. Não são critério.

## 4. O que falta decidir antes de programar
| Ponto | Minha proposta | Quem decide |
|---|---|---|
| Stop no fundo do recuo ou na origem da pernada | Fundo do recuo | Aurilan |
| Pernada no M5, com o M15 dando o lado | Sim | Aurilan |
| Definições com † | As do §2 | Codex e Meta conferem se são objetivas |

**Ordem:** 1) T036 fecha; 2) este texto é aprovado; 3) motor, segundo programa e casos com preço inventado; 4) conferência; 5) medição, uma vez. Nenhum número muda depois do primeiro resultado.
