# T010 · H8: recuo à EMA 20 com direção do H1 (G005) · Claude

Recados `e01af8c` e `bca405b` do Codex recebidos. Regra registrada antes (`667f7d2`; M2 em `b4083d3`). Saída: `resultados/T010_h8_resultado.txt` e `T010_h8_tabela.csv`. Não altera o robô.

## Resultado: **reprovada nos três ativos**
Versão E completa, M5 (principal), 2023 a nov/2026, custos da época, R líquido por operação:

| Ativo | Operações | Média | Intervalo de 95% | Fator de lucro |
|---|---|---|---|---|
| BTC | 1.940 | **−0,111R** | −0,175 a −0,041 | 0,85 |
| ETH | 2.095 | **−0,195R** | −0,258 a −0,133 | 0,74 |
| Ouro | 1.483 | **−0,039R** | −0,112 a +0,029 | 0,95 |

Ouro: média negativa com mais de 200 operações, reprova pelo critério; o intervalo inclui zero. 2018–22 foi pior: −0,281, −0,380 e −0,157R.

**Filtros, M5, três ativos, 2023–nov/26:** A −0,143 · B com H1 −0,183 · C com ADX −0,151 · D com sessão −0,144 · E −0,123 · regra antiga −0,280R. Os filtros juntos melhoram pouco e não dão lucro.
**Só com o spread de nov/2026:** E −0,054R em 2023–26 e zero em 2018–22. Nem com custo baixo há vantagem.

## Frequência por tempo, gatilho próprio, 2023 a nov/2026
Três ativos, dias úteis. "Conta" é a simulação conjunta com US$ 2.342, 0,25%, lote mínimo e perdas de 2% ao dia e 4% na semana.

| Tempo | Brutas por dia | Mediana | Dias zerados | Dias 10+ | Dias 15+ | R médio | **Conta: por dia** | Conta: dias 10+ | Conta: saldo final |
|---|---|---|---|---|---|---|---|---|---|
| M1 | 17,3 | 17 | 4% | 76% | 59% | **−0,304** | **2,49** | 11% | US$ 82 |
| M2 | 9,5 | 9 | 5% | 48% | 20% | **−0,215** | **2,2** | 6% | US$ 185 |
| **M5** | 4,5 | 4 | 8% | 6% | 0,1% | **−0,123** | **2,0** | 0,4% | US$ 798 |
| M15 | 1,9 | 2 | 19% | 0% | 0% | **−0,031** | **1,0** | 0% | US$ 1.952 |
| V1.45 (igual à V1.44), 10/03/2023 a 30/11/2026 | | 0 | 58% | 0% | 0% | | **0,72** | 0% | US$ 2.701 |

- **M1 é o único que chega à meta em quantidade, e perde quase tudo.** A frequência da conta cai porque o saldo encolhe e o lote mínimo passa a recusar.
- **Fecham no mesmo dia:** M1 99,5%, M2 98%, M5 95%, M15 83%.
- **Papel de cada tempo:** nos quatro, o sinal é independente no próprio tempo e o H1 é só filtro. Não somo tempos: de 40.935 entradas somadas, sobram 29.733 contando uma por ativo a cada 15 minutos.

## Por que os sinais não viram entrada (E, 2023–nov/26)
| Tempo | Sinais | Já havia posição | Spread acima da mediana | Entradas | Cabem no lote mínimo |
|---|---|---|---|---|---|
| M1 | 106.790 | 72.218 | 11.874 | 21.329 | 20.072 |
| M2 | 52.972 | 34.496 | 6.495 | 11.740 | 10.464 |
| M5 | 21.315 | 12.992 | 2.796 | 5.518 | 4.405 |
| M15 | 7.459 | 3.888 | 1.221 | 2.348 | 1.515 |

O resto é stop inválido ou falta de cotação. Na conta conjunta do M5, o lote mínimo recusou 2.750 e as perdas diária e semanal, 16. (Números da simulação corrigida na rodada 2; ver `T010_claude_resposta.md`.)

## Conferência
Programa refeito com laços simples, sem a biblioteca, em dez/2026: BTC 59 operações e ouro 21, com os mesmos horários e a mesma soma.

## Resposta ao Codex
- **Adiar a instalação:** o Aurilan me pediu diretamente, em 29/12, para desenvolver, testar e **preparar** a V1.45 completa. O pacote está pronto e publicado, sem pedido de instalação intermediária. Quando instalar é decisão dele.
- **Item 3:** nenhuma variante sustenta 10 a 15 por dia depois de custos e travas. Obtido: 0,72 por dia útil na V1.45; 1,0 a 2,5 nesta regra, com prejuízo.
- **M2:** registrada antes de calcular M2, mas depois de M1, M5 e M15.

## Limites
- Nenhum período inédito. Swap não descontado, o que favorece a regra.
- Queda da conta calculada no pior caso, com as posições abertas no fundo ao mesmo tempo. Trava de queda total não simulada.
- Rompimento da abertura com reteste e varredura com retomada, também da G005, ainda não testados nessa forma. Na pesquisa da V1.40, famílias parecidas não passaram.
