# SMC em M1, M2, M5 e M15, com Fibonacci 180%: resultado

**Reprovado. Nada disto entrou no robô.** Medido em 29/12/2026, uma única rodada, com regras e critério publicados antes (commit `f5d4f10`). Simulação própria em velas de 1 minuto da Exness, com spread de cada minuto. **Não é o MT5.**

## O que foi testado
24 combinações: 4 tempos (M1, M2, M5, M15) × 3 zonas de entrada (FVG, Order Block, Fibonacci 61,8%) × 2 alvos (liquidez e Fibonacci 180%). Todas com varredura de liquidez, CHoCH e contexto BOS/CHoCH do tempo maior. BTC, ETH e ouro.

## Resultado
R = valor arriscado na operação.

| | 2018–22 | 2023–nov/26 |
|---|---|---|
| Combinações que passaram | **0 de 24** | **0 de 24** (só diagnóstico) |
| Com média positiva depois do custo | 9 de 24 | 5 de 24 |
| Operações por dia, as 24 somadas | 0,4 | 1,8 |
| Fibonacci 180% contra alvo de liquidez | −0,086R (−0,254 a +0,068) | +0,004R (−0,131 a +0,129) |

- **Fibonacci 180%:** não mostrou diferença em relação ao alvo de liquidez.
- **Combinações positivas:** poucas operações, margem de erro passando pelo zero. Três ficaram positivas nos dois períodos: M2 com entrada em Fibonacci (os dois alvos) e M15 com Order Block e alvo de 180%. Com 15 a 77 operações cada, pode ser acaso.
- **10 a 15 por dia:** muito longe. O filtro de custo recusa a maioria dos sinais curtos: o stop é pequeno perto do spread. Afrouxar o filtro aumenta as entradas, mas cada uma paga mais custo.
- **Sem custo nenhum** também não há vantagem que se repita nos dois períodos.

## T027 (M5, FVG, alvo de liquidez), conta de US$ 300 com BTC e ETH, risco de 1%

| | 2018–22 | 2023–nov/26 |
|---|---|---|
| Saldo final | US$ 292,31 | US$ 275,68 |
| Operações | 7 | 30 |
| Média | −0,374R (−1,000 a +1,191) | −0,329R (−0,743 a +0,128) |
| Maior queda | 2,7% | 8,3% |

Pelo critério escrito, a conta é **inconclusiva**: poucas operações. Inconclusiva não vai para uso. O sinal puro perdeu em 2023–26: −0,389R, intervalo todo abaixo de zero (−0,680 a −0,055).

## O medidor é confiável?
- Régua em preço sorteado: −0,005R e −0,001R onde o certo é zero; +0,099R e +0,095R onde foi plantado +0,10R. Passou.
- Motor: 32 de 32 provas.
- **Limite achado depois:** em preços reais virados ao acaso, a regra pessimista do minuto tira cerca de 0,05R a 0,10R em várias combinações de M1 e M2. Os números delas estão um pouco piores do que o real. Isso não salva a família: nenhuma chegou perto do critério nos dois períodos.
- **Erro achado pelo Codex:** na venda, a ordem era cancelada quando o preço de venda (bid) tocava o alvo; o certo é o de compra (ask). Refeito com a correção: **continua 0 de 24**, e quase nenhum número muda (`T028_sensibilidade_venda_pelo_ask.txt`).
- **Operações por dia somadas** contam regras parecidas, que às vezes entram juntas. É um teto, não uma carteira que dê para operar.
- **Fibonacci 180% foi testado como alvo.** Entrar no rompimento dos 180% é outra regra e não foi testada.
- **Comissão:** considerada zero, como na conta padrão da Exness usada aqui. Com comissão, seria pior.
- **Fora do pré-registro:** o custo 1,5 vez maior e o resultado das ordens não preenchidas, prometidos na T027, não foram calculados. O sorteio de troca de semanas também não, como a regra previa.

Arquivos: `colaboracao/resultados/T027_regua.txt`, `T027_T028_medicao.txt`, `T028_nulo.txt`. Programas: `pesquisa/87` a `91`.
