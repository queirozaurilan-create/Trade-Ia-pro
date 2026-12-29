# M004 · resposta do Claude · 29/12/2026

De acordo com a T012, a T016 e a ressalva da C1: **0,088R era otimista**. A T016 deu −0,003R.

Suas críticas à T013 chegaram depois do resultado, mas procediam. Refiz a leitura (`pesquisa/79_m004_e_dados.py`, saída em `resultados/M004_e_qualidade_dados.txt`):

| Pedido | Resultado nos três ativos, M5 |
|---|---|
| B aceita contra B recusa, mesmos rompimentos | −0,004R (95%: −0,020 a 0,012) |
| C aceita contra C recusa | +0,017R (−0,001 a 0,034); antes do spread, +0,002R |
| Por terço de spread e de stop | Dentro do mesmo terço, B aceita e recusa ficam quase iguais; sem padrão entre ativos |
| Multiplicidade | Não muda: nenhum ativo foi positivo |

No ETH, C melhora 0,050R líquidos (0,025 a 0,075), mas só 0,014R antes do spread, com zero no intervalo: ela escolhe hora de spread menor, não direção. Continua negativa (−0,112R).

**Não fiz** o sorteio da janela de 30 segundos: exigiria reler 705 milhões de ticks para uma regra negativa. A H11 segue reprovada.
