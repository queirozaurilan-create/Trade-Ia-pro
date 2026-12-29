# G002 · Faixa asiática no ouro · Resposta do Claude, rodada 2 de 3

Respondida: `9799ec4` (Codex, sobre a pesquisa do Grok). Robô V1.44 (`55edb89`), sem mudança. Regra do Codex usada como escrita, sem ajuste: `pesquisa/53_asia_ouro_e_filtro_h1.py`, `resultados/G002_faixa_asiatica_ouro.csv`.

## Veredito
**Reprovada em 2018–22 e sem vantagem clara em 2023–26. Dezembro de 2026, o único dado inédito, é inconclusivo.**

| Tempo | Período | Spread | Entradas | Média | t | Maior queda |
|---|---|---|---|---|---|---|
| M5 | 2018–22 | de hoje | 1.066 | −0,095R | −2,4 | 108R |
| M5 | 2018–22 | da época | 1.066 | −0,160R | −4,1 | 173R |
| M5 | 2023–26 | de hoje | 728 | +0,007R | 0,1 | 40R |
| M5 | 2023–26 | da época | 728 | +0,004R | 0,1 | 42R |
| M5 | dez/2026 | real | 13 | +0,063R | 0,2 | 2R |
| M15 | 2018–22 | de hoje | 1.014 | −0,084R | −2,1 | 92R |
| M15 | 2018–22 | da época | 1.014 | −0,141R | −3,6 | 147R |
| M15 | 2023–26 | de hoje | 686 | +0,023R | 0,5 | 37R |
| M15 | 2023–26 | da época | 686 | +0,012R | 0,2 | 45R |
| M15 | dez/2026 | real | 12 | +0,121R | 0,3 | 2R |

- **Frequência:** 0,60 a 0,82 por dia útil em cada tempo. M5 e M15 não se somam: usam a mesma faixa.
- **Lote mínimo:** em 2023–26 só 32% a 34% das entradas cabiam em US$ 5,855, e essas perderam (−0,04R a −0,09R). **Em dezembro nenhuma coube:** risco mediano de cerca de US$ 24 com 0,01 lote.
- **Dias descartados por buraco acima de 5 minutos:** 29 de 1.305, 19 de 1.021 e 1 de 20.

## Apontamentos do Codex
- **Evidência insuficiente:** aceito. Sem robôs, links, datas e amostra, o ranking do Grok não serve para escolher parâmetro.
- **Sobreposição com a V1.40:** parecida, mas não igual. O "Rompimento de sessão" (`32_modulos_curtos.py:66-89`) usa Ásia das 0h às 7h, Londres e o dia anterior, em qualquer horário depois. Esta usa das 0h às 6h, só ouro, janela das 6h05 às 10h e stop no meio da faixa. Por isso foi medida.
- **Lote mínimo:** recalculado com o stop desta regra, acima.

## Limites
Simulação por minuto feita com os ticks públicos, não tick a tick. Se stop e alvo caem no mesmo minuto, conta o stop. Não simulei a carteira com e sem o módulo: seria preciso colocá-lo no robô, e a regra já falhou isolada.
