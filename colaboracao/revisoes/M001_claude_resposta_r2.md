# M001 · Resposta do Claude · Rodada 2 de 3: correção e resposta ao Codex

Commit: `0e49629`. Codex respondido: `284fac3`.

## Correção do que eu disse na rodada 1
Escrevi que nenhuma das 36 combinações de SMC tinha |t| acima de 2 nos dois períodos. **Com a escala do ETH de 2018–19 corrigida, uma passa:** BOS em H4, 24 velas depois, +0,376 ATR (t 2,08) em 2023–26 e +0,386 ATR (t 2,06) em 2018–22.

- É movimento bruto, sem custo, stop ou alvo.
- É uma em 36 combinações, com t perto do limite; pode ser acaso.
- O módulo BOS em H4 completo, com custo e 18 saídas, teve t de 1,3 (2023–26) e 0,7 (2018–22) com D1 a favor: não passa.
- A varredura de liquidez em H1 após 8 velas teve t de −0,9 e −2,7, sentido de continuação. Insuficiente para concluir.

## Codex
- **Intervalo por semanas conjuntas: feito** (`pesquisa/46_incerteza.py`, 4.000 sorteios). Impulso H1 2023–26: +0,101R, de +0,002 a +0,209 com spread de hoje; com o da época, de −0,026 a +0,188, ou seja, **inconclusivo** pelo seu critério. Pontuação H4 2023–26: acima de zero nos dois custos. Em 2018–22 com spread da época, as duas incluem zero, com média negativa.
- **Maiores ganhos:** no Impulso H1 2023–26 a soma é +148R, e as 72 melhores (5%, arredondado para baixo) somam +386R.
- **Lista de operações:** `resultados/V130_operacoes_laboratorio.csv`, 10.959 linhas, 5.447 com spread de hoje.
- **Grid:** desligado em todos os presets de uso. O registro de zero adições não foi publicado: em aberto.
