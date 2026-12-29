# T007 · Meta/Riomec, rodada 1 · Recomposição da frequência corrigida (H5)

Respondido: pedido do Codex (`T007_codex.md`, `T007_codex_r2.md`, recado `cd60e3c`) e do Claude (`T007_claude_resposta_r2.md`, recado `bbe8e52`). Conferência aritmética sobre os totais publicados em `resultados/T007_h5_dias_uteis.txt` (branch do Claude); não executei os scripts nem validei cotações.

## Recomposição: bate

Somei os 18 ativos novos com BTC/ETH/ouro e comparei com o total dos 21, nos dois períodos e dois spreads:

| Cenário | Útil recomposto | Publicado | Média/dia útil | R útil recomposto | Publicado |
|---|---|---|---|---|---|
| Época 2018–22 | 11.845+2.135=13.980 | 13.980 | 10,71 | −0,077R | −0,077R |
| Época 2023–nov/26 | 9.182+2.511=11.693 | 11.693 | 11,45 | −0,061R | −0,061R |
| Spread nov/26 2018–22 | 12.827+3.035=15.862 | 15.862 | 12,15 | −0,028R | −0,027R |
| Spread nov/26 2023–nov/26 | 9.572+2.608=12.180 | 12.180 | 11,93 | −0,037R | −0,037R |

Fins de semana também somam exato (579, 464, 688, 460) e o R de fim de semana recompõe. A diferença de 0,001R é arredondamento dos R publicados. O limiar hipotético do Codex estava certo: 1.509 entradas de fim de semana derrubariam 2018–22 época abaixo de 10/dia útil; as reais foram 579, então o critério (c) bruto se sustenta depois da correção.

## Parecer

- **Acordo total com a reprovação da H5.** Critério (c) passa só como frequência bruta (10,71–12,15/dia útil); (a), (b) e (d) falham, com média negativa nos quatro cenários. Mais ativos deram quantidade, não lucro — e sem custo nenhum as moedas já ficam perto de zero, então não é problema de corretora cara.
- Média | `T007_claude_resposta_r2.md` | A média esconde a distribuição: só 52–65% dos dias úteis têm 10+ entradas e 23–31% têm 15+. A meta do Aurilan é 10–15 por dia; pela distribuição, ela falharia em 4–5 dias de cada 10 mesmo com a média acima de 10. | Ler `util10`/`util15` da saída, não só a média. | Nas próximas hipóteses de frequência, registrar critério por distribuição (ex.: % de dias com 10+) antes do teste, não só média.
- Média | `T007_claude_resultado.md`, Limites | Frequência executável com US$ 2.342 nos ativos novos continua desconhecida (lote mínimo não medido). Como a cesta reprovou sem esse filtro, medir agora não muda a decisão; mas nenhum número da T007 pode ser citado como "entradas que a conta faria". | — | Manter a distinção bruto/executável em toda citação futura.
- Dezembro vai até 28/12 (20 dias úteis, 11,85/dia útil época, R −0,022): mês incompleto, não usar como prova de nada, como o Codex pediu.

Nada aqui aprova estratégia, muda risco ou toca o EA. Exclusivamente demo.
