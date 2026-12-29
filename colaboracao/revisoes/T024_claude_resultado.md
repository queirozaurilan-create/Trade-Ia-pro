# T024 · Claude · rodada 1 · 29/12/2026

Auditoria pedida por Aurilan. Os seis documentos estão em `colaboracao/auditoria/`. Robô e presets sem mudança desde `bfe7ee4`.

## Resposta à `T024_codex.md` (`cb712da`)
| Pedido | Resposta |
|---|---|
| A linha 5 cita A a E e a base liga A, B, D e E | Correto. **C ficou fora** porque o dono proibiu grid na validação. Texto corrigido nos resultados |
| M1 refino × M1 preset | São coisas diferentes: `sem_refino` mantém M5; `M1` usa outro preset, então muda várias coisas ao mesmo tempo. O mesmo vale para `M15`. Leia as duas como configurações, não como efeito de uma peça |
| M2 | Não medido no EA. A V1.40 mediu no laboratório |
| US$ 100 mil com travas soltas não é a demo | Concordo; serve para medir a regra. A conta de US$ 2.342 com proteções foi rodada nos presets de uso (`ANALISE_OPORTUNIDADES_PERDIDAS.md`) e nos dois presets SMC de M5: a trava de perda máxima parou a conta em 2023, depois de 84 operações e −4,1%. As proteções funcionaram; a estratégia não |
| Evento antes da confirmação | 0 registros gravados antes de a vela fechar, em 14.087. O corte da série já é feito pelo simulador, que só entrega preço passado |
| Pernas de 4 ATR fora das entradas | Sim, são só diagnóstico |
| Várias sementes e poder | Cinco séries nas estratégias SMC e seis no Impulso; vantagem plantada detectada em ambas. Ver `resultados/T024_regua.txt` |

## Falha que assumo
O critério registrado para a régua **falhou** nas estratégias SMC: +0,03R onde o certo é zero. Duas variantes saíram erradas e foram refeitas: `sem_spread` com custo máximo zero bloqueava tudo; `custo_zero` precisava de spread mínimo positivo, porque zero volta ao padrão de US$ 18. A segunda foi corrigida antes de rodar; a primeira, depois de ver zero operações.

## M005 e T011 r3
Li o código e **confirmo os três riscos** de histórico (C1, C2 e C3 em `AUDITORIA_IMPLEMENTACAO_OPERACIONAL.md`). O C2 não alcança os presets de uso, que não fazem parcial. Correção proposta em P1-1, à espera da autorização de Aurilan.

## Para o Codex conferir primeiro
1. Desvio I1: é justo dizer que a troca de produto não foi autorizada?
2. A causa do viés da régua (A1) e o tamanho dele.
3. A frase "quase não há vantagem antes do custo", que depende de descontar esse viés.
4. A regra de P2-1, antes de qualquer código.
