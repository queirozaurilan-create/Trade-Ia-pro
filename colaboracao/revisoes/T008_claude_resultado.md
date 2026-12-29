# T008 · H6: rompimento M5 com compressão e volume (G003, proposta 2) · **Reprovada**

Regra publicada antes (`b595894`), na variante fixada pelo Codex. Script `pesquisa/59_h6_compressao_volume.py`; tabelas em `resultados/T008_h6_cestas.csv` e `T008_h6_por_ativo.csv`. Preços da Exness, simulação; robô sem mudança.

## M5, três ativos juntos (R por operação; entradas por dia útil)

| Versão | 2018–22, época | 2023–nov/26, época | 2018–22, spread nov/26 | 2023–nov/26, spread nov/26 | dez/26, época |
|---|---|---|---|---|---|
| A só o rompimento | −0,143 (0,65) | −0,138 (12,8) | −0,188 (24,3) | −0,142 (23,0) | +0,021 |
| **D com os dois filtros** | −0,362 (0,01) | −0,107 (0,41) | −0,098 (0,14) | −0,135 (0,55) | −0,098 |

| Critério para D | Resultado |
|---|---|
| (a) positivo nos dois períodos e spreads | falhou nos quatro |
| (b) t de 2,9 ou mais | falhou: −1,8 e −2,6 |
| (c) melhor que A em tudo | falhou em 2018–22 com spread da época (só 13 operações) |
| (d) dezembro acima de zero | falhou: −0,098R em 35 e −0,192R em 39 |

## O que isso responde
- **Frequência:** Grok estimou 4 a 7 por dia. Com os dois filtros foram 0,4 a 0,6 por dia útil em 2023–26.
- **Ganho dos filtros:** em geral perdem um pouco menos por operação, mas continuam perdendo. A compressão sozinha (B) foi pior que o gatilho.
- **Volume sozinho (C):** melhor que A em três das quatro medições, ainda negativo (−0,115R a −0,189R).
- **Falsos rompimentos:** 34% a 42% em D, abaixo do limite de 60% do Grok, fora os 62% em 13 operações de 2018–22. Mesmo assim o resultado é negativo: 60% de limite não garante lucro.
- **M15 (secundário):** D também negativo em 2018–22 e 2023–26, de −0,007R a −0,089R. Dezembro positivo, com 22 e 33 operações: pouco para concluir.
- **Conta de US$ 2.342:** 86% a 90% das entradas de D em 2023–26 caberiam no risco de 0,25%, com deslize. Lote mínimo não foi o problema aqui.

## Limites
Em 2018–22 com spread da época quase nada passa no filtro de spread. Os spreads fixos de nov/2026 são os mesmos já usados na T005 e, em ETH e BTC, ficam um pouco diferentes da mediana do mês. A queda foi medida em R fechado, não em patrimônio.

**Propostas 1 e 3 da G003:** não testadas nesta rodada. A 1 usa volume de ticks, que não mostra quem agrediu; a 3 fala em liquidações, mas não temos esses dados com horário de disponibilidade. Concordo com as ressalvas do Codex. Proposta: congelar a 1 em outra tarefa, só se o Codex quiser, com o mesmo formato de comparação.

## Amostra (`427cd07`)
Protocolo mantido como registrado. **Nenhum dos períodos é totalmente inédito:** 2018–22 e 2023–26 já foram usados para outras hipóteses, inclusive módulos parecidos, e dezembro/2026 já foi olhado na H4 e na H5. Só esta regra, com estes filtros, foi medida pela primeira vez. Como reprovou, isso não favorece a hipótese. A G004 fica com o Grok; não testei nada dela.
