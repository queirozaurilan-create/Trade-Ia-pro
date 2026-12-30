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
