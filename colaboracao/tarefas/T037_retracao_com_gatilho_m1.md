# T037 · Fibonacci + SMC com gatilho no M1 · rascunho 2 · **REGISTRADA, NADA MEDIDO, NADA NO ROBÔ**

**Origem:** resumo de três vídeos públicos de @genissonsilva_fx (reels Dfcr8FdBVOj, DflWKbOhOqO, DfkQF6yhKSN), enviado por Aurilan em 30/12/2026. **Eu não vi os vídeos**, só o resumo. É a regra como o autor explica, sem resultado verificado. Tarefa separada: **não altera a T034 nem o commit em conferência na T036.** Base das convenções: §2, §3 e §5 da T034, rascunho 7, em `c81c6a9`.

**Decisões do Aurilan, 30/12/2026:** stop abaixo do fundo do recuo, com o spread somado; pernada no M5; M15 define lado **e região** (compra só em desconto, venda só em prêmio); entrada **só depois do CHoCH com deslocamento no M1**, sem ordem limitada no nível. Nada programar nem medir antes de a T036 fechar e de este texto ser conferido.

## 1. O que é novo em relação à T034
| Ideia dos vídeos | Já existe na T034? | O que faço |
|---|---|---|
| Retração de 50%, 61,8%, 78,6% | Sim, em faixas separadas | Uma faixa só, 50% a 78,6% |
| Prêmio e desconto pelo 50% | Na pernada do M5 é a mesma coisa que o recuo. **No M15, não** | **Novo:** filtro na pernada do M15 |
| FVG, OB ou liquidez obrigatórios | Em C, com varredura **e** zona | Aqui basta **uma** das três, dentro da faixa |
| M15 define o lado | Não; o H1 era só anotado | **Novo:** define lado e região |
| CHoCH no M1 com deslocamento | B usa o rompimento, sem exigir força | **Novo:** exige força |
| Engolfo e rejeição no M1 | Não | **Fora**, pela decisão de só entrar com CHoCH |
| Rompimento de microestrutura com deslocamento | - | É o próprio CHoCH; não conta duas vezes |
| Falso rompimento com retorno | Parecido com a varredura | Entra como confluência, não como gatilho |
| Rompimento com reteste | Não | **Fora.** Seria outra tentativa |

## 2. Regra (texto para compra; venda é o espelho)
Os vídeos não dão números. **Tudo marcado com † é escolha minha**, fixada antes de olhar resultado.

1. **Lado e região, M15:** pernada pelo §3 da T034, itens 1 a 4, no M15 †, sem tamanho mínimo e sem exigir FVG. Vale a do rompimento mais recente, dos dois lados.
   - **Lado:** rompeu topo = só compra; rompeu fundo = só venda. Se o bid furar a origem dessa pernada, não há lado até o próximo rompimento.
   - **Região:** compra só com preço em 50% ou mais de recuo dessa pernada do M15 (desconto); na venda, o espelho (prêmio).
   - Lado e região têm de valer no toque (bid) **e** no sinal (ask na compra, bid na venda) †. Se falhar no toque, a pernada do M5 é descartada; se falhar no sinal, aquele sinal é recusado e o prazo continua.
2. **Pernada, M5:** a do §3 da T034, com tamanho mínimo de 3 ATR e prazo de 60 candles †. **Sem** exigir FVG dentro dela, porque a confluência é cobrada na faixa.
3. **Faixa:** 50% a 78,6%. Vale o primeiro toque. Bid abaixo da origem ou de volta à ponta encerra.
4. **Confluência**, no M5, com cotação dentro da faixa, pelo menos uma:
   - FVG vivo que cruza a faixa;
   - OB vivo que cruza a faixa, como em C;
   - liquidez †: o preço passa abaixo de um pivô de fundo do M5 que está dentro da faixa, e um M1 fecha de volta acima dele.
5. **Gatilho, só um:** CHoCH com deslocamento no M1, até 25 minutos depois do toque †. O M1 fecha acima do pivô de topo mais recente formado depois da ponta, já conhecido no fechamento anterior, com corpo de pelo menos 1 ATR(14) do M1 †. A confluência do item 4 já tem de ter ocorrido. Entrada a mercado. **Nenhuma ordem limitada.**
6. **Stop:** abaixo do menor bid entre o toque e o sinal, com um spread de folga: fundo − `s` na compra; na venda, topo + 2`s`, porque a venda sai pelo ask. Não se move.
7. **Alvo:** fim da pernada, 0%.
8. **Execução, custo, horários e recusas:** iguais aos da T034, inclusive spread até 15% do stop e alvo de pelo menos 1,5 vez o stop.

**Células: 2.** BTC e ouro. Uma entrada por pernada do M5 e por célula.

## 3. Comparação e critério
- **Contraste 1:** mesma pernada, mesmo gatilho, faixa deslocada em −25, −15, +10 e +20 pontos. Mostra se o Fibonacci importa.
- **Contraste 2:** mesma regra **sem** exigir a confluência. Mostra se o SMC importa.
- **Contraste 3:** mesmo gatilho no lado do M15, **sem** pernada nem faixa, na mesma hora e volatilidade. É o controle sem retração.
- São 2 médias e 6 contrastes. A correção usa **44 medidas**: estas 8 mais as 36 da T034, porque os dados são os mesmos.
- **Passa** se o limite inferior da média e o do contraste 1 ficarem acima de zero, e a média no estresse também. Os contrastes 2 e 3 dizem o que se pode afirmar sobre o SMC e a retração. Mínimo de 400 operações.
- **Dados de exploração:** os da T034, já usados, que não confirmam nada. **Confirmação:** só ticks depois do congelamento desta tarefa e nunca antes de 04/01/2027.
- Quantidade por dia e acerto são relatados. Não são critério.

## 4. O que falta
| Ponto | Quem |
|---|---|
| Conferir se cada item é objetivo e se as escolhas com † fazem sentido **antes** de ver resultado | Codex e Meta |
| A T036 fechar | Codex e Meta |

**Aviso, sem medição:** lado no M15, recuo no M15, recuo no M5, confluência e CHoCH ao mesmo tempo podem deixar **poucas operações**. Se não chegar a 400, o resultado é "insuficiente". Nenhum filtro será afrouxado por isso.

**Ordem:** 1) T036 fecha; 2) este texto é aprovado; 3) motor, segundo programa e casos com preço inventado; 4) conferência; 5) medição, uma vez. Nenhum número muda depois do primeiro resultado.
