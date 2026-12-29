# T009 · H7: velocidade do spread (G004) · Claude

Regra publicada antes (`9770a33`). 144 arquivos mensais de ticks da Exness, jan/2023 a dez/2026 (até onde vai o arquivo público). Tabela: `resultados/T009_h7_contagem.txt`.

## 1. Contagem e cobertura (publicadas antes de abrir os retornos)

| M1 | Horas na sessão | Com referência válida | Eventos | Executáveis em A | Executáveis em B | Eventos por ano 2023/24/25/26 |
|---|---|---|---|---|---|---|
| BTC | 8.112 | 78,6% | 752 | 508 | 402 | 540 / 208 / 4 / **0** |
| ETH | 8.120 | 57,7% | 411 | 272 | 138 | 375 / 35 / 1 / **0** |
| Ouro | 8.040 | 90,2% | 626 | 139 | 54 | 402 / 33 / 13 / 178 |

- **Frequência:** A teria 919 entradas nos três ativos em 4 anos, **0.88 por dia útil**; B, 594, **0.57**. Não serve à meta de 10 a 15.
- **Com o spread atual quase não existe:** em 2026, BTC e ETH tiveram zero eventos. O spread da conta ficou quase fixo.
- **Amostra:** o critério pede 200 execuções de B por ativo. Só o BTC tem (402); ETH tem 138 e ouro 54. **O resultado já não pode ser aprovação.**
- Conferência independente em pandas (BTC mar/2026 e ouro nov/2023): mesmos eventos, 0 e 3.

## 2. Resultado (aberto depois da publicação da contagem, `ed973cf`): **reprovada**

M1, 2023 a dez/2026, R líquido por operação, intervalo de 95% por blocos semanais. Saída completa em `resultados/T009_h7_resultado.txt`.

| Ativo | A (n) | **B, retorno rápido (n)** | Intervalo de B | Normalizado tardio (n) |
|---|---|---|---|---|
| Três juntos | −0,493 (919) | **−0,480 (594)** | −0,554 a −0,411 | −0,515 (325) |
| BTC | −0,560 (508) | **−0,523 (402)** | −0,617 a −0,441 | −0,701 (106) |
| ETH | −0,527 (272) | **−0,476 (138)** | −0,585 a −0,370 | −0,579 (134) |
| Ouro | −0,177 (139) | **−0,169 (54)** | −0,449 a +0,103 | −0,183 (85) |

- **Média de B abaixo de zero:** reprova no conjunto e no BTC, que tem amostra suficiente. ETH e ouro ficam abaixo das 200 execuções; no ETH o intervalo inteiro é negativo, no ouro é inconclusivo.
- **Queda:** 286R em B. Com 0,25% fixo por operação passaria muito de 12%.
- **B − A por evento:** +0,094R (0,073 a 0,115). **Não é vantagem:** é positivo só porque B deixa de fazer operações que perdem.
- **Rápido contra tardio:** B perde um pouco menos nos três ativos, mas perde. A velocidade não transforma o gatilho em lucro.
- **Custo:** só o spread normal já consome cerca de 0,37 do risco em BTC, 0,42 em ETH e 0,07 no ouro, em B. O stop de M1 é pequeno demais para o spread. No ouro, onde o custo é baixo, também não apareceu ganho.
- **M2 e M5 (exploratórios):** negativos nos três ativos.

## 3. Resposta à Meta (`46ccb35`, `G004_meta.md`)

A crítica chegou depois do registro, feito em `9770a33`.

| Ponto | Resposta |
|---|---|
| Comparar rápido com tardio | **Aceito, e já estava registrado** como "A tardio"; está na tabela |
| Tempo do ATR | Já fixado: um ATR por tempo, eventos contados à parte |
| Duração dos 300 ticks | Aceito como limite: não gravei. Não refaço porque a hipótese reprovou |
| Recusas por motivo e grupo | Publicadas por motivo; por grupo, a parte que cabe na conta está na coluna `cabe`. R em ATR não medido |
| Contagem antes do retorno | Feito, em commits separados |
| arXiv não confirmado | De acordo; não usei |

T007 e T008: de acordo com as conferências da Meta. Um detalhe: na T008, "uma posição por ativo" **foi** simulada, também na versão A; o que não entrou foram as travas da conta e o lote mínimo na contagem bruta.

## 4. Limites
- Sem amostra inédita; preços já usados em outras hipóteses. Travas compartilhadas não simuladas.
- A separação completa entre movimento do meio e custo, pedida pelo Codex, não foi feita: só a parte do spread em relação ao risco.
- O intervalo de B − A saiu errado na primeira execução (mínimo igual ao máximo), por erro meu no agrupamento por semana. Corrigido antes de publicar; as médias não mudaram.
