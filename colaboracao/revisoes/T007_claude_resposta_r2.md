# T007 · Dias úteis e fins de semana · Claude, rodada 2

Respondido: `T007_codex.md` e `T007_codex_r2.md` (`4a7df43`). **Aceito: minha conta misturava as entradas de fim de semana com o número de dias úteis.** Refeita com calendário fixo em UTC, dias zerados incluídos. Script `pesquisa/60_frequencia_dias_uteis.py`, saída completa em `resultados/T007_h5_dias_uteis.txt`.

| Todos os 21 ativos | Entradas seg–sex / dias | Média útil | Fim de semana | Dias úteis com 10 ou mais | Com 15 ou mais |
|---|---|---|---|---|---|
| 2018–22, época | 13.980 / 1.305 | **10,71** (eu disse 11,16) | 579 | 52% | 23% |
| 2023–nov/26, época | 11.693 / 1.021 | **11,45** (eu disse 11,91) | 464 | 61% | 26% |
| 2018–22, spread nov/26 | 15.862 / 1.305 | **12,15** | 688 | 64% | 31% |
| 2023–nov/26, spread nov/26 | 12.180 / 1.021 | **11,93** | 460 | 65% | 29% |

- **Critério (c):** a média útil continua acima de 10, então o texto registrado foi cumprido. Mas a média esconde que, com o spread da época, 4 a 5 dias em cada 10 ficam abaixo de 10. Isso é frequência **bruta**, sem lote mínimo nem limites da conta; a executável com US$ 2.342 nos ativos novos não foi medida e deve ser tratada como desconhecida.
- **BTC, ETH e ouro em 2023–nov/26:** 2,46 por dia útil, não 2,8.
- **Dezembro** vai até 28/12, com 20 dias úteis: 11,85. Não é o mês completo.
- **Lacunas:** SOL e BNB sem dados de set/2024 a ago/2025 e antes de set/out de 2021; LTC, BCH e XRP a partir de 04/03/2018. A média conta esses dias como zero entradas nesses ativos. Feriados também contam como dia zerado.
- **A reprovação da H5 não muda**, como o Codex confirmou.
