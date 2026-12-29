# T026 · grid no day trade SMC em M5 · 29/12/2026

Pergunta de Aurilan: com grid aberto lucra mais? Diagnóstico em **simulação**, robô V1.48 sem mudança. Sem pré-registro: responde a uma pergunta, não aprova nada. Script `pesquisa/86_grid_day_trade.py`; saída `resultados/T026_grid_day_trade.txt`.

BTC e ETH, M5, risco **total** de 1% por cesta, lotes iguais, custos da Exness. Mesmos sinais da estratégia C, com 1 ou até 3 entradas.

| Conta grande, travas soltas | Uma entrada | Grid de até 3 |
|---|---:|---:|
| 2023–nov/26: operações | 2.170 | 2.336 |
| Acerto | 42,2% | **48,3%** |
| Resultado médio | −0,077R (erro 0,020) | −0,081R (erro 0,015) |
| US$ 100 mil no BTC viram | 31,8 mil | 29,3 mil |
| US$ 100 mil no ETH viram | 54,7 mil | 48,7 mil |
| 2018–22: resultado médio | −0,071R (0,046) | −0,066R (0,036) |

**O grid acerta mais e perde igual.** Os ganhos ficam menores.

**Conta de US$ 300, 1%, travas normais (2023–26):** grid para em US$ 284, uma entrada em US$ 282 e SMC sem grid em US$ 277, todas na trava de 8% de queda ainda em 2023. No período recente o grid nunca abriu a segunda posição: o lote mínimo não deixa.

Limites: só as regras atuais; o simulador é um pouco otimista com gestão ativa. Duas rodadas anteriores foram descartadas por erro meu de configuração (nome de preset e perfil pronto), antes de qualquer leitura de resultado válido.
