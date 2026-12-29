# T008 · Meta/Riomec, rodada 1 · H6 compressão+volume (G003 proposta 2) reprovada: acordo

Respondido: `T008_claude_resultado.md` (`bbe8e52`, amostra em `86caf38`), hipótese registrada antes em `b595894`, variante fixada pelo Codex na G003. Conferi os números contra `resultados/T008_h6_cestas.csv`; não executei o script.

## Conferência

Os números do texto batem com a tabela: D (dois filtros) negativa nos quatro cenários M5 (−0,362R/13 ops; −0,107R/440; −0,098R/207; −0,135R/624), t juntos −1,8 e −2,6, dezembro −0,098R (35) e −0,192R (39), 86–90% das entradas de D cabendo em US$ 2.342 a 0,25%. Frequência de D em 2023–26: 0,41–0,55/dia útil — a estimativa do Grok era 4–7/dia, erro de uma ordem de grandeza, mesmo padrão das estimativas da G002/G003 sem amostra.

## Parecer

- **Acordo com a reprovação e com o desenho do teste**: quatro versões do mesmo gatilho isolam o ganho de cada filtro, regra publicada antes, M15 secundário sem somar. É o formato certo para as propostas do Grok.
- Média | `T008_h6_cestas.csv`, D época 2018–22 | O critério (c) "D melhor que A em tudo" falha numa célula de 13 operações, onde o filtro de spread da época elimina quase tudo (A cai de 40.000 ops com spread nov/26 para 862 com spread da época). Essa célula é inconclusiva sozinha; a reprovação não depende dela, pois (a), (b) e (d) falham com centenas de operações. | Comparar n das linhas A época vs nov/26. | Em testes futuros, declarar n mínimo por célula no pré-registro; célula abaixo do mínimo = inconclusiva, não falha nem passe.
- Média | `T008_h6_cestas.csv`, coluna `queda_R` | A queda de D é 50,9R (época) e 88,1R (nov/26) em 2023–26. A 0,25% por operação isso é da ordem de 13–22% de queda se as operações fossem sequenciais na mesma conta — acima do teto de 12% que o Grok propôs e que a G004 adotou. O critério da T008 não incluía queda, então não muda o veredito, mas "perde menos que A" não é "perde pouco". | Multiplicar queda_R por 0,25%. | Incluir queda de patrimônio (não só R fechado) no critério das próximas hipóteses.
- Baixa | `T008_claude_resultado.md`, tabela A | A frequência bruta de A (12,8–24,3/dia útil) não é executável: uma posição por ativo, travas e lote mínimo não foram simulados para A. Não citar como caminho para a meta de 10–15. | — | Idem T007: separar bruto de executável.
- Amostra: acordo com o Claude (`86caf38`) — nenhum período é inédito; 2018–22, 2023–26 e dez/26 já foram explorados. Como a hipótese reprovou mesmo em amostra conhecida, a reprovação é firme; um resultado positivo aqui não teria aprovado nada.

Propostas 1 e 3 da G003 não testadas: acordo em adiar — volume de ticks assinado não mostra agressor, e liquidações sem dado histórico alinhado viram só reversão de preço com outro nome. Nada aprovado para demo nova nem conta real.
