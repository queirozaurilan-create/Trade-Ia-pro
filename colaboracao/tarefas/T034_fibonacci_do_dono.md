# T034 · Fibonacci como Aurilan opera, com SMC (rascunho 4, NADA MEDIDO)

Substitui os rascunhos 1 a 3 (o último está em `22f421d`). Responde ao Codex `54c8ad5` e à Meta `836dce1`. Código de referência do robô: `4d3fa62`. **Nada disto está no robô.** A definição da pernada já está programada em `SMC_SmartGrid/pesquisa/73_t034_pernada.py`, sem entrada nem resultado.

## 1. De onde vem
Prints de Aurilan (A), protocolo escrito por outra IA que Aurilan mandou (B) e a confirmação de que opera "utilizando todo o SMC" (C). São hipóteses. Os prints são exemplos escolhidos e nenhuma taxa de acerto foi verificada.

| Operação dos prints (29/12/2026, UTC) | Entrada | Stop | Alvo | Alvo ÷ stop |
|---|---|---|---|---|
| Ouro M1, venda, 20:54 | 3543,16 | 3545,10 | 3538,16 | 2,6 |
| Ouro M1, compra, 09:35 | 3610,42 | 3609,63 | 3618,15 | 9,8 |
| Ouro M2, compras, 00:50 | 3603,69 e 3604,33 | 3601,51 | 3615,42 | 5,4 e 3,9 |

**Correção:** os rascunhos diziam que dezembro de 2026 não tinha sido olhado. **Está errado.** T005, T007, T008, T012 e G002 já usaram dezembro, até 28/12. Dezembro não serve de confirmação.

## 2. Convenções
- Preço de gráfico = **bid**. Tudo em UTC. Candle `[início, início + tempo)`, montado dos ticks, conhecido no primeiro tick depois do fim. Minuto sem tick não gera candle.
- Texto para compra. **Venda = o mesmo com o preço de sinal trocado.** `s` = spread do tick usado na decisão.
- ATR = média simples do True Range dos 14 últimos candles fechados do tempo da pernada.
- Percentual de retração: 0% na ponta, 100% na origem.

## 3. Pernada
1. **Pivô de topo** em `i`: `H[i] >= H[i-1], H[i-2]` e `H[i] > H[i+1], H[i+2]`. Empate: fica o mais recente. Só existe a partir do fechamento de `i+2`.
2. **Rompimento** no fechamento de `t`: `C[t] > H[P]` e `C[t-1] <= H[P]`, com `P` = pivô de topo mais recente já conhecido no fechamento de `t-1`. Cada pivô é usado uma vez. BOS e CHoCH contam igual.
3. **Origem (100%)**: a menor mínima entre `P+1` e `t`. Empate: a mais recente. ATR congelado em `t`.
4. **Ponta (0%)**: a maior máxima desde a origem, atualizada só no fechamento. Se o bid passar da ponta com o candle aberto, a pernada fica suspensa até ele fechar.
5. **Elegível** no primeiro fechamento em que o tamanho é pelo menos 3 ATR **e** existe FVG dentro dela: três candles fechados, entre a origem e o atual, com `L[i+1] > H[i-1]`.
6. **Fim da pernada:** bid abaixo da origem, ou 120 candles desde o rompimento em M1 e M2 (30 em M15), ou 17:00 de Nova York.
7. Pernadas diferentes são acompanhadas ao mesmo tempo. Mesma origem de uma viva: ignorada. O contexto de H1 é só registrado.

### Exemplo com candles reais (ouro, trecho já olhado de 29/12)
Venda, M1: pivô 18:55 em 3545,72; rompe às 19:02 fechando em 3544,98; origem 18:56 em 3547,64; 3 ATR = 3,49; elegível no fechamento de 19:03; ponta 19:39 em 3537,36. **50% = 3542,50; 61,8% = 3543,71; 76,4% = 3545,21.** Em M2 a origem, a ponta e os níveis são os mesmos.

É a pernada do print: a entrada (3543,16) está na faixa e o stop (3545,10) está perto de 76,4%. **Mas a regra não reproduz essa operação:** o preço já tinha tocado 50% às 19:46 e passado de 76,4% às 20:42, antes da entrada das 20:54. Aurilan entrou numa volta posterior, por critério que a regra não tem. O prazo de 120 candles e o acompanhamento paralelo foram escolhidos olhando este exemplo, sem ver resultado.

## 4. Entradas: 16 células
| Regra | Pernada | Faixa | Gatilho | Stop | Prazo do gatilho |
|---|---|---|---|---|---|
| **A1** | M1, M2 | 61,8% | ordem limitada | 76,4% | enquanto a pernada viver |
| **A2** | M1, M2 | 50% a 61,8% | M1 fecha acima da máxima do M1 imediatamente anterior | 76,4% | 5 candles da pernada após o toque |
| **B** | M15 | 61,8% a 78,6% | fechamento de M5, ou de M1, acima do pivô de topo mais recente desse tempo, com candle central depois da ponta e já conhecido no fechamento anterior | menor bid do toque ao sinal | 8 candles de M15 após o toque |
| **C** | M1, M2 | a de A2 | o de A2, mais varredura e zona | 76,4% | o de A2 |

Cada uma em BTC e ouro: A1 4, A2 4, B 4, C 4. Alvo sempre em 0%.

- **Toque:** primeiro bid, depois de elegível e da ponta, menor ou igual à borda rasa da faixa (50% ou 61,8%). Congela a ponta e os níveis. Se a borda já tinha sido tocada entre a ponta e a elegibilidade, a célula perde a pernada, com motivo gravado.
- **Descarte antes da entrada:** bid passa do stop (A e C) ou da origem (B); bid volta à ponta; prazo vencido. O candle do toque pode dar o sinal, porque o fechamento vem depois do toque.
- **C, varredura:** `L[O] < L[Q]` e `C[O] > L[Q]`, com `Q` = pivô de fundo mais recente conhecido antes do candle da origem `O`.
- **C, zona:** FVG = `[H[i-1], L[i+1]]`. OB = último candle de baixa (`C < O`) entre o candle da origem e o rompimento, faixa inteira com pavio. Ambos no tempo da pernada e conhecidos antes do toque. Morrem quando um candle desse tempo fecha abaixo da borda de baixo. A parte comum com a faixa de 50% a 61,8% precisa ter pelo menos 1 ponto do símbolo; encostar só na borda não vale. Entre o toque e o sinal o bid precisa ter entrado nessa parte. Havendo várias zonas, basta uma.
- Uma entrada por pernada e por célula. O FVG já é exigido em todas; **C − A2 mede só varredura mais zona na faixa**, não o SMC inteiro.

## 5. Execução e custo
1. **Mercado:** primeira cotação pelo menos 200 ms depois do sinal. Compra no ask.
2. **Limitada (A1):** enviada no primeiro tick após o fechamento que torna elegível, em 61,8% + `s`; na venda, em 61,8%. Cancelada e reenviada quando a ponta muda; suspensa junto com a pernada. Preenche quando ask <= limite, **sempre no limite**, sem melhora de preço.
3. **Stop:** nível − `s` na compra e nível + 2`s` na venda, para o bid andar o mesmo. **Alvo:** 0% na compra e 0% + `s` na venda. Os `s` ficam congelados no envio. Stop e alvo não se movem.
4. **Saída:** stop dispara com bid <= stop e sai na primeira cotação 200 ms depois, com gap se houver. Alvo sai no preço do alvo, sem melhora.
5. **Ordem no mesmo tick:** fechamento de candles, fim e descarte, preenchimento, stop, alvo. Tick que preenche e já passou do stop conta perda cheia.
6. **Filtros fixos**, conferidos em cada envio e reenvio: `S` = distância do preço de entrada ao stop; `s <= 0,15 S` e `(alvo − entrada) >= 1,5 S`; `S > 0`. Depois de preenchida, a operação nunca é apagada. Recusas por filtro são contadas.
7. **Custo base:** spread real do tick, já embutido em bid e ask, sem cobrar de novo; atraso de 200 ms; comissão zero (conta Standard, sufixo `m`). Swap não se aplica, porque nada atravessa 17:00. **Estresse:** spread 1,5 vez maior, metade do aumento de cada lado.
8. **Relógio de Nova York nos dois ativos:** sem entrada de 16:30 a 18:00; saída a mercado às 16:45; sem entrada de sexta 16:30 a domingo 18:00, inclusive no BTC.
9. **Notícias:** sem filtro. Não há calendário histórico completo. Relatar isso.
10. **R** = resultado ÷ `S`. Contrato e lote mínimo de cada símbolo são lidos da especificação exportada do MT5 de Aurilan; sem ela, a parte em dinheiro sai como "a confirmar".

**Posição única:** para frequência, queda e sequência de perdas, cada célula roda sozinha com uma posição por vez; sinais no mesmo tick, fica a pernada de rompimento mais recente. Para média e comparação, cada pernada é avaliada isolada.

## 6. Controle
Para cada célula, quatro controles com **a mesma pernada, o mesmo gatilho, a mesma execução e os mesmos filtros**, deslocando faixa e stop em −25, −15, +10 e +20 pontos percentuais. Exemplo, A2: 25% a 36,8% com stop em 51,4%. Em B o stop continua sendo o extremo do recuo. Em A1 o controle também é ordem limitada.

- **Contraste 1:** R da célula menos a média dos quatro controles, pernada a pernada. Sem operação = 0.
- **Contraste 2:** C − A2, nas mesmas pernadas, sem operação = 0 (4 contrastes).

## 7. Critério de exploração
- **Dados:** ticks da Exness de 01/01/2025 a 30/11/2026. Já usados em outros estudos: **não confirmam nada**.
- **Medida primária:** média de R líquido por operação.
- **Incerteza:** sorteio de blocos de 4 semanas, os mesmos para todos os ativos e células, incluindo semanas vazias; 10.000 sorteios, semente 34; limite inferior simultâneo de 95%, unilateral, pelo máximo de t, sobre **36 medidas**: 16 médias, 16 contrastes 1 e 4 contrastes 2.
- **Passa** se o limite inferior da média **e** o do contraste 1 forem maiores que zero, e a média no estresse também for maior que zero. O contraste 2 só decide se podemos dizer que varredura e zona ajudam.
- **Amostra:** menos de 400 operações = "insuficiente", não passa. Conta aproximada (desvio de 1,6R, 80% de poder, 36 medidas): 400 operações só enxergam 0,31R; 1.000, 0,19R; **para 0,10R são cerca de 3.800**. Relatar por célula o menor efeito visível. "Não passou" com amostra pequena é inconclusivo, não prova de que não funciona.
- Nenhuma célula, faixa, prazo ou filtro muda depois do primeiro resultado. Mudança = tarefa nova.
- **Relatar sempre:** operações por dia, acerto, ganho e perda médios, queda máxima, sequência de perdas, recusas por motivo, ordens não preenchidas e quantas cabem em US$ 200 e US$ 300 com 1%. Dez a quinze por dia não é critério.
- **Só diagnóstico:** parciais, zero a zero em 1R, 70,5%, candle de rejeição, H4, H1 e M30.

## 8. Confirmação
- **Só ticks posteriores ao commit que congelar este texto**, a partir de 01/01/2027.
- No máximo as duas células com maior limite inferior. Regra idêntica.
- Tamanho fixado antes de abrir: o número de operações que dá 80% de poder para **metade** da média da exploração, teste unilateral de 5% dividido pelo número de células confirmadas. Data final: 30/06/2027.
- Análise única, quando atingir o tamanho ou na data final. Sem espiar resultado antes. Não atingiu = inconclusivo.

## 9. Testes antes de medir
Dois programas escritos à parte devem dar os mesmos sinais, horários e motivos.

| Caso | Esperado |
|---|---|
| Rompimento antes do fechamento de `i+2` | pivô não usado (**já testado**) |
| Preço espelhado | mesmas pernadas (**já testado**) |
| Topos iguais; mínimas iguais | fica o mais recente |
| Toque antes de elegível | pernada perdida, motivo gravado |
| Nova ponta e toque no mesmo candle | suspensa; o toque não conta |
| FVG fechado abaixo antes do toque; outro vivo encostado só na borda | C não entra |
| Limite 100, bid 99,9 e ask 100,1; depois ask 99,8 | não preenche; depois preenche em 100 |
| Gap que atravessa limite e stop | perda cheia, no preço do gap |
| Cancelamento e preço no limite no mesmo tick | cancela |
| Spread muda entre o sinal e o envio | filtro refeito no envio |
| Sexta 16:30, 16:45 e domingo, BTC e ouro | conforme 5.8 |
| Preço ao acaso, spread e atraso zero, 200 rodadas | no máximo 5% das rodadas aprovam alguma célula, com tolerância de sorteio |

## 10. Lote mínimo no ouro
0,01 lote arrisca US$ 1 a cada US$ 1 de stop (a confirmar no MT5). Com 1%: stop de 1,94 pede US$ 194; de 4,00, US$ 400; de 5,00, US$ 500. O risco não aumenta para caber.

## Pergunta para Codex e Meta
"Aprovo" ou o que impede. Só depois dos dois a medição começa.
