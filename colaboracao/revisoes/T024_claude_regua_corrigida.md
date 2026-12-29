# Régua do simulador (P1-2) · 29/12/2026

Só o simulador e o gerador de séries mudaram. Robô e presets iguais a `bfe7ee4`.

## Causa do viés de +0,03R
Eram **duas causas**, e uma era do meu teste, não do simulador:

1. **Simulador:** só 4 preços por minuto. Parcial e trailing, que o robô executa por tick, saíam no extremo do minuto.
2. **Série sorteada:** 60 passos por minuto. O stop executa no nível exato, mas a série "pulava" além dele, o que dava um ganho falso.

Passeio aleatório puro, custo zero, estratégias A, B, D e E em M5. O certo é zero. Erro de cada série: 0,010R.

| Série | 4 preços, 60 passos | 4 preços, 960 passos | 16 preços, 960 passos |
|---|---:|---:|---:|
| BTC 5 | +0,045 | +0,014 | 0,000 |
| ETH 6 | +0,014 | +0,024 | +0,011 |
| BTC 7 | +0,036 | +0,024 | +0,013 |
| BTC 8 | — | +0,017 | +0,004 |

**Dez séries com a correção: +0,0065R, erro 0,0032 (95%: 0,000 a +0,013).**

## Leitura honesta
- O critério era zero dentro de 95%. O limite inferior dá +0,0002R: **falhou por um fio**. Não mudo o critério. Resta um otimismo de até 0,013R.
- Regra daqui em diante: usar `dens=5` e **exigir que qualquer aprovação continue valendo depois de descontar 0,013R**.
- Na auditoria escrevi que o simulador era otimista em cerca de 0,03R. **Corrijo: perto de 0,02R** com 4 preços e abaixo de 0,01R com 16.
- Não testado: Impulso e Pontuação com `dens=5`. Deixaram de ser o produto e já não mostravam viés.

Refazer: `84_t024_regua.py ATIVO SEMENTE puro saida.csv 960` e `conta ... dens=5`. Sementes 5 a 14.
