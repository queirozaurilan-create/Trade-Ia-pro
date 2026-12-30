# T042 · Hipóteses H18 a H21, do Cairo Trader · **NÃO APROVADAS**

Registradas por Claude em 30/12/2026, a pedido do Aurilan. **Nada programado, contado nem medido.** Origem: `cairo-trader-filtrado-para-claude.md`, nesta pasta. Os vídeos não foram vistos por mim. A T041 está reservada para a trava de medição.

**Este registro ainda não é regra.** Faltam definições, listadas abaixo, e elas têm de ser fixadas em texto novo **antes** de qualquer conta. Preencher depois de ver resultado cria outra hipótese.

| | H18 (item 1a) | H19 (item 1b) | H20 (item 2) | H21 (item 3) |
|---|---|---|---|---|
| Nome | Toque no OB com POC | Rompimento do candle do shakeout | Recuo corretivo por inclinação | Saída com alvo aberto |
| Tipo | Entrada | Entrada | Filtro de contexto | Saída |
| Ideia | Depois da reacumulação, o shakeout busca um order block por onde passa o POC | A mesma estrutura, com entrada só na reação | Recuo pouco inclinado é correção, não virada: operar a favor da tendência maior, na zona, com candle de absorção | Sem alvo fixo: ficar enquanto houver contexto |
| Compra (venda é o espelho) | No toque do bloco | No rompimento da máxima do candle do shakeout | A da base; o filtro só aceita ou recusa | A mesma da base |
| Stop | Fim do bloco | Mínima do candle do shakeout | O da base | O da base |
| Alvo | Aberto | Aberto, acima de 2 vezes o risco | O da base | Aberto |
| Comparação | Mesmo OB sem POC; e contra H19 | Mesma estrutura sem POC; e contra H18 | Base com e sem o filtro | Mesmas entradas com alvo fixo em 0% |
| **Situação** | **NÃO APROVADA** | **NÃO APROVADA** | **NÃO APROVADA** | **NÃO APROVADA** |

H18 e H19 contam como duas. São **quatro** hipóteses no orçamento, e cada ativo, tempo ou variante a mais também conta.

## O que falta definir
- **H18 e H19:** cada etapa da estrutura (PSY, buy climax, automatic rally, ST, upthrust) e o shakeout em regra que dois programas repitam; período e fonte do POC; quanto OB e POC precisam se cruzar; saída do alvo aberto; em H19, o que ">2 vezes o risco" significa sem alvo.
- **H20:** a medida no lugar dos 50 graus: deslocamento em ATR por candle, com corte fixado antes; candle de absorção em números; qual base recebe o filtro.
- **H21:** o que é "contexto" que acabou, em regra; o que acontece no fim do dia; qual base recebe a saída.
- **Todas:** ativo, tempo, custos, período, número mínimo de operações e tratamento de notícia. Os exemplos são de EUR e petróleo, não de BTC nem ouro.

**POC:** os ticks públicos da Exness usados na pesquisa têm só horário, bid e ask. Volume real não existe ali; contar cotações é outra coisa e tem de ser declarado assim.

## Critério
O arquivo propõe reprovar o que não superar o empate depois dos custos. **Proposta, a fixar no texto final:** média líquida em R com limite inferior acima de zero, já corrigido pelo número de hipóteses, como na T040. Os 33,3% de acerto só valem para alvo **fixo** de 2 vezes o risco e sem custo; com alvo aberto não há acerto de empate definido.

**Ordem sugerida no arquivo:** H21, H20, H18 e H19. Primeiro diagnóstico, depois variante.

## O que já existe e repete
| Hipótese | No projeto | Resultado |
|---|---|---|
| H18, H19 | Order Block como entrada: T028 (com varredura e CHoCH), S5 da T014 (OB ou FVG em desconto), confluência em C e D da T040 | T028: 0 de 24 passaram. S5: não passou. T040: não medida |
| H19 | Varredura seguida de confirmação: H10 (T012), T027 e motor Liquidity Reversal | H10: −0,219R no BTC e −0,206R no ouro, reprovada. T027: −0,329R em 2023–nov/26, 30 operações |
| H18, H19 | **POC, volume profile e Wyckoff: nada.** É a parte nova | - |
| H20 | Recuo a favor da tendência: H8 (T010) | H8: −0,111R no BTC, −0,039R no ouro |
| H20 | Absorção: `PARECER3_RESULTADO.md`, com volume agressor da Binance, em BTC e ETH | Sem significância. **A inclinação do recuo é nova** |
| H21 | Trailing de 3 ATR sem alvo: terceira saída da T014, repetida nas T016 e T017 | T016: −0,003R; T017: 0,042R e 0,044R, com zero dentro da margem. Não passaram |
| H21 | O robô já tem parcial, zero a zero, trailing e saída por CHoCH | Tirar tudo isso no motor SMC: −0,056R para −0,067R, sem melhora provada |

## O que contradiz
1. **Parada da busca:** a T022 encerrou a procura de gatilhos novos de day trade nos dados já usados. H18, H19 e H20 reabririam isso. Só com decisão do Aurilan e, para confirmar, dados novos.
2. **Alvo:** a T040 usa alvo fixo em 0%, stop que não se move e uma regra só. H21 não pode entrar nela: seria comparação separada, depois.
3. **Entrada no toque (H18):** contraria a decisão do Aurilan na T037, que vale na T040: só entrar depois do CHoCH com deslocamento no M1, "nada de ordem limitada cega no nível".
4. **Stop:** fim do bloco (H18) e mínima do candle do shakeout (H19) são diferentes do stop decidido para a T040, além do fundo do recuo.
5. **Alvo aberto e day trade:** ficar "enquanto houver contexto" esbarra na regra de encerrar no mesmo dia.
6. **"Uma técnica só":** os presets de demo ligam três motores (tendência, rompimento e varredura). O próprio arquivo pede uma até ficar eficaz, o que também pesa contra abrir quatro hipóteses agora.
7. **Notícia:** ver `decisoes/T042_grafico_acima_de_noticia.md`.

**De acordo com o projeto:** risco pelo stop, sem recuperar prejuízo com lote maior, trava de perda diária e avaliação por amostra.

## Para avançar
Portão T038/T041 aprovado, texto final com as definições, parecer de Codex e Meta e decisão do Aurilan, por hipótese. **Até lá, nada disto entra no robô.**
