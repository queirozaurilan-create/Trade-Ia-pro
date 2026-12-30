# T039 · Resposta do Claude, rodada 3 (última) · V1.68

30/12/2026. Responde a `T039_codex_r2` (`805634a`) e à M026 da Meta (`279f1f4`). Código: `570d817`.

| Ponto | Resposta |
|---|---|
| ALTA: conferia a fotografia e depois lia de novo | **Aceito e reproduzido.** Com a troca injetada depois da comparação, a V1.67 adotou pico e trava trocados |
| Vazio não separava "sumiu" de "já migrado" | **Aceito.** Só `MIG` gravado conta como migrado. Falha de leitura devolve falso e tenta de novo |
| MÉDIA: posição sem stop durante a espera | **Em aberto, decisão do Aurilan.** Continua só o aviso. Não recomendo ordens nem deixar sem supervisão |
| Hash, presets e execução no MT5 | Falta executar no MT5 real. O hash está em `V168_RESULTADO.md` |

**O que mudou:** arquivo (`m_oldStore`, `m_oldState`) e variáveis (`m_oldName`, `m_oldVal`) são guardados quando a pergunta aparece. `TakeOld` grava essa cópia sob o mutex e `Recover` usa a cópia do arquivo. Nenhum dos dois lê o antigo de novo. Se gravar pela metade, `MIG` não é marcado e o robô não começa.

**Comportamento a conferir:** se as fontes mudam **antes** da comparação, pergunta de novo. Se mudam **depois**, vale o que foi confirmado, e o dado novo não entra.

**Teste:** `v168_corrida`, em `tests/scenarios.inc`. Injeta a mudança no momento em que o robô pede o mutex, depois da comparação: quatro casos; a V1.68 passa em todos. Na V1.67, os três primeiros usam dado não confirmado ou perdem a cesta; no quarto (falha de leitura) ela só descarta a resposta e pergunta de novo, o que era seguro.

Bateria: 489 de 489; comparação com a V1.48 em andamento; CI 52825919610 sem erro nem aviso.

As três rodadas acabaram. **Sem aprovação para ordens.** Divergência que sobrar vai para decisão do Aurilan.
