# T034 · Fibonacci como Aurilan opera (rascunho 1, NADA MEDIDO)

Código de referência: `4d3fa62` (V1.61 em validação). Origem: 5 prints e 1 vídeo que Aurilan mandou em 30/12/2026.

## O que os prints mostram
| Operação (29/12/2026, UTC) | Entrada | Stop | Alvo | Alvo ÷ stop |
|---|---|---|---|---|
| Ouro M1, venda, 20:54 | 3543,16 | 3545,10 | 3538,16 | 2,6 |
| Ouro M1, compra, 09:35 | 3610,42 | 3609,63 | 3618,15 | 9,8 |
| Ouro M2, compras, 00:50 | 3603,69 e 3604,33 | 3601,51 | 3615,42 | 5,4 e 3,9 |
| JP225, compra, 23:26 (horário da tela) | na borda de um FVG | - | - | 3,9 (em dinheiro) |

Só a venda tem a retração visível. Lida pelos pixels: pernada de 3547,6 a 3537,5; linhas em 50%, 61,8% e cerca de 76,4%. **Entrada entre 50% e 61,8%, stop em cerca de 76%, alvo pouco antes do fim da pernada.** O stop depois foi levado para o lucro.

## Diferença para o `SetupFib` atual
| | Robô | Aurilan (venda) |
|---|---|---|
| Tempo | M5, gatilho M1 | M1 e M2 |
| Entrada | candle a favor depois de tocar 61,8% ± 0,25 ATR | faixa de 50% a 61,8% |
| Stop | além da origem (100%) | cerca de 76,4% |
| Alvo | regra geral do robô, com saídas parciais | fim da pernada |

## Conferência com ticks públicos da Exness (XAUUSDm)
Contra o stop e o alvo dos prints, sem saber se Aurilan mexeu neles depois:
- **09:35:** stop às 09:40, por 0,08. O alvo não foi atingido no resto do dia.
- **20:54:** o mais perto do alvo foi 3539,34 às 21:19. Com o stop movido para 3542,54, sai no lucro.
- **00:50:** chegou a 3615,09 às 01:32, a 0,33 do alvo; com o stop parado, stop às 01:54.

Outra corretora pode ter preço alguns centavos diferente. São exemplos escolhidos: **não servem como prova**, só para escrever a regra.

## Hipótese a especificar
Regra-base com retração 50% a 61,8%, stop além de 76,4%, alvo no fim da pernada, em M1 e M2. Segunda variante, com FVG ou OB dentro da faixa.

**Falta definir com Aurilan:** como escolhe a pernada; o que confirma a entrada; quando move o stop; horário.
**Falta definir com Codex e Meta:** custo máximo em relação ao stop (spread de 0,20 é 10% de um stop de 1,94 e 25% de um de 0,79), ordem dentro do minuto, controle e critério. Medir com ticks: stop curto em M1 não se mede com candle de minuto.

## Dados
De dezembro de 2026 só foram olhados os trechos acima, em 29/12. O resto do mês **não foi olhado** e fica reservado para a confirmação.

---

# Rascunho 2 (30/12/2026, NADA MEDIDO)

Aurilan respondeu às perguntas com um texto de outra IA (protocolo Fibonacci + SMC). Ele vale como **proposta de regra**, não como descrição comprovada do que Aurilan faz nem como prova de resultado.

## Onde o texto e os prints discordam
| | Prints (A) | Texto (B) |
|---|---|---|
| Pernada | M1 e M2 | M15 |
| Faixa | 50% a 61,8% | 61,8% a 78,6% |
| Stop | perto de 76,4% | além do extremo do recuo |
| Alvo | fim da pernada (0%) | 50% em 0%, 25% em -27%, 25% em -61,8% |
| Gatilho | não aparece | quebra de estrutura no M1 ou M5 |

As duas entram, separadas. Não misturar depois de ver resultado.

## Regra comum
1. **Topo e fundo:** pivô com 2 candles fechados de cada lado, pelos pavios. Empate: vale o mais recente.
2. **Pernada válida:** do último pivô contrário ao extremo do movimento, com fechamento além do pivô anterior a favor (BOS ou CHoCH) **e** um FVG formado dentro dela. Tamanho mínimo de 3 ATR(14) do tempo da pernada.
3. **0%** é o extremo mais recente e **100%** a origem. Extremo novo antes do toque refaz a retração; depois do toque, fica congelada.
4. **Contexto:** H1 registrado, sem barrar. Só vira filtro em estudo novo.
5. **Descarte:** pavio além de 100%; fechamento que rompe a estrutura contrária; 30 candles da pernada sem entrada; preço de volta a 0% antes da entrada.
6. **Uma entrada por pernada.** Uma posição por ativo.
7. **Custo:** spread do tick, deslize e swap. Recusa se o spread passar de 15% do stop ou se o alvo de 0% der menos de 1,5 vez o stop depois dos custos.
8. **Notícias:** sem entrada 30 min antes e depois de CPI e Payroll, 60 min no FOMC. Se o calendário histórico não estiver completo, rodar sem o filtro e declarar.
9. **Saída por tempo:** fim do dia de negociação do ativo. Sem posição no fim de semana.
10. **Execução em ticks:** compra no ask, sai no bid. Entrada no primeiro tick **depois** do sinal. Stop e alvo pela ordem real dos ticks.

## Variantes principais: 16
| Regra | Pernada | Entrada | Stop | Alvo | Ativos |
|---|---|---|---|---|---|
| A1 | M1, M2 | ordem limitada em 61,8% | 76,4% mais 1 spread | 0% | BTC, ouro |
| A2 | M1, M2 | toque em 50% a 61,8% e fechamento de M1 além da máxima (compra) do candle anterior | 76,4% mais 1 spread | 0% | BTC, ouro |
| B | M15 | toque em 61,8% a 78,6% e quebra do último pivô de M5, ou de M1 | extremo do recuo mais 1 spread | 0% | BTC, ouro |

| C | M1, M2 | igual à A2, e a faixa de 50% a 61,8% precisa cruzar um FVG ou OB vivo da mesma pernada, depois de uma varredura de liquidez na origem | 76,4% mais 1 spread | 0% | BTC, ouro |

A1 e A2: 2 regras x 2 tempos x 2 ativos = 8. B: 2 gatilhos x 2 ativos = 4. C: 2 tempos x 2 ativos = 4.

**C entrou em 30/12/2026, antes de qualquer medição**, porque Aurilan confirmou que opera a retração "utilizando todo o SMC". Definições: FVG = vão entre a máxima do 1º e a mínima do 3º candle (compra), vivo até um fechamento atravessá-lo; OB = último candle contrário antes do deslocamento que rompeu a estrutura, corpo e pavio, vivo até um fechamento atravessá-lo; varredura = o pavio da origem (100%) passou do pivô anterior do mesmo lado e o candle fechou de volta. A2 é o controle direto de C: mostra se o SMC acrescenta algo à retração.

Aurilan opera em várias contas e não consegue juntar o histórico. A regra segue só com prints e texto; nenhuma taxa de acerto dele foi verificada.

**Só diagnóstico, não escolhe regra:** parciais 50/25/25; stop no zero a zero em +1R; candle de rejeição presente; 70,5%; H4, H1 e M30 a favor.

## O que o lote mínimo permite no ouro
0,01 lote arrisca US$ 1 a cada US$ 1 de stop. Com 1% de risco, antes dos custos:
| Exemplo | Stop | Banca mínima | Com parciais 50/25/25 (0,04 lote) |
|---|---|---|---|
| Venda dos prints | 1,94 | US$ 194 | US$ 776 |
| Venda do texto | 4,00 | US$ 400 | US$ 1.600 |
| Compra do texto | 5,00 | US$ 500 | US$ 2.000 |

Relatar sempre quantas operações cabem em US$ 200 e US$ 300. Não aumentar o risco para caber.

## Critério
- **Exploração:** ticks até 30/11/2026. Períodos já usados em outras pesquisas; não confirmam nada.
- **Passa para confirmação:** média líquida acima de zero depois da correção pelas 16 tentativas (bootstrap por semana), também com custo 1,5 vez maior, e acima do controle: mesma direção, hora, stop e alvo, sem a retração.
- **Confirmação:** só dados novos. Dezembro de 2026, exceto os trechos já olhados de 29/12, mais o que vier. Tamanho e data final fixados **antes**, conforme a frequência contada na exploração.
- Relatar operações por dia, acerto, ganho e perda médios, queda máxima e sequência de perdas. 10 a 15 por dia não é critério.

## Perguntas para Codex e Meta
1. Algum ponto permite dois programadores chegarem a operações diferentes?
2. A1 usa ordem limitada: o controle deve ser preenchido do mesmo jeito?
3. O filtro de 15% do stop e o mínimo de 1,5 vez são aceitáveis fixados assim, sem ajuste?
4. "Aprovo" ou o que impede.
