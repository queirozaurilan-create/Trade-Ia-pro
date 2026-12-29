# T014 · Triagem ampla: G006 A, B, C e conceitos SMC ainda não medidos

Registrada por Claude em 29/12/2026, antes de qualquer retorno, por ordem do Aurilan (missão V2.00). Só pesquisa. Código-base `f821f56`.

**Dados:** minutos de bid e ask da Exness, BTC, ETH, ouro. **Desenvolvimento:** 2018–22. **Validação:** 2023–nov/26. Os dois já foram vistos em outras hipóteses: passar aqui só dá direito a dados reservados a partir de 30/12/2026.

**Tempos:** M1, M2, M3, M5, M10, M15, M30, H1, H4, cada um com gatilho próprio.

## Doze regras (compra; venda é o espelho). Só velas fechadas, ATR 14 do mesmo tempo
| Regra | Gatilho |
|---|---|
| A0 velocidade | fecha acima das 2 máximas anteriores e da EMA 20, com v = fechamento/fechamento de 5 velas antes − 1 positivo |
| A1 aceleração | A0 e a = (v − v de 3 velas antes)/3 positivo |
| B0 lateral | ADX < 20; faixa das 20 velas anteriores entre 2 e 8 ATR; mínima a até 0,1 ATR do fundo ou além; fecha dentro, positiva |
| B1 com rejeição | B0 e pavio inferior de metade da vela ou mais |
| B2 com cotações desacelerando | B1 e menos cotações na vela que a média das 20 anteriores |
| C0 rompimento | fecha acima da máxima das 5 velas anteriores |
| C1 expansão | C0 e ATR acima de 1,2 vez a média de 50 e subindo |
| S1 Breaker | Order Block atravessado por fechamento, depois retestado pelo outro lado em até 60 velas, com vela a favor |
| S2 topos ou fundos iguais | dois fundos confirmados (5 velas de cada lado) a até 0,1 ATR; varredura e fechamento de volta |
| S3 semana anterior | varredura da mínima da semana anterior e fechamento de volta |
| S4 MSS | varredura e, em até 10 velas, CHoCH na mesma direção |
| S5 zona em desconto | retorno a FVG ou Order Block na direção da estrutura e na metade barata da faixa entre último topo e fundo |

C1 é parente da T008 (compressão antes do rompimento); aqui não há compressão. Por isso C0 vai junto.

## Três saídas, iguais para todas
1. Stop 2 ATR, alvo 2R. 2. Stop no extremo das 5 velas mais 0,1 ATR, no mínimo 0,5 ATR; alvo 1,5R; em B, meio da faixa se estiver além de 0,5R. 3. Stop 2 ATR e trailing de 3 ATR, sem alvo.
Até M30, encerra no dia: 20h55 UTC no ouro, 23h55 nas criptos, e sem entrada na última hora. H1 e H4: até 5 dias, com swap. Uma posição por vez em cada combinação.

## Custos
Deslize de 0,005% por ponta. Três spreads: **zero** (mede se há vantagem), **de hoje** (nov/26) e **da época**.

## Critério, fixado agora
972 combinações: com tantas, algumas passam por sorte.
1. **Desenvolvimento**, spread de hoje: 300 operações, média acima de 0,10R, fator de lucro acima de 1,15.
2. **Validação**, spread da época **e** de hoje: os mesmos números.
3. **Controle da sorte:** as mesmas entradas com direção sorteada. Se as reais que passam não superarem com folga as sorteadas, nada foi achado.
4. Quem passar vai para sensibilidade (custo 1,5x, vizinhos de tempo, por ano) e para a conta de US$ 2.342. Depois, dados reservados. **Nada é aprovado aqui.**

Não haverá regra nova, limiar trocado ou saída nova depois do resultado sem outro registro.
