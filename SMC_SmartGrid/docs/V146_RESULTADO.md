# V1.46: auditoria da V1.45 corrigida

Só para demo. Código no commit `faf62b3`. **Substitui a V1.45, que não deve ser instalada.** O que a V1.45 trouxe continua valendo: [V145_RESULTADO.md](V145_RESULTADO.md).

## Achados do Codex (`3773b7c`) e do Copilot (`9d39694`)
Os sete cenários de `tests/run_tests.sh v145_t011` falharam no código da V1.45 e passam agora.

| Situação | V1.45 | V1.46 |
|---|---|---|
| RESET em B enquanto a leitura da hora de A falha (2 casos) | apagava a marca de A | mantém |
| RESET em B com a hora de A atrasada 60 s | apagava | mantém |
| Histórico fora do ar por 25 s; a posição aparece aos 30 s | marca liberada, ordem não reconhecida | marca fica, ordem reconhecida |
| Histórico no ar, sem a ordem; ela aparece aos 60 s | liberada aos 20 s | marca fica, ordem reconhecida |
| Histórico fora do ar por 10 minutos | liberada | espera; confere quando volta |
| Emergência e ordem pendente juntas | um RESET liberava as duas | um RESET para cada |
| Preset com nome inventado, ou com estratégia ou tempo trocados | aceito se começasse com o ativo | recusado |

O tempo mínimo antes de dar uma ordem como perdida passou de 20 para 120 segundos, contados só com internet e histórico no ar.

## Compilação e testes
- MetaEditor real no GitHub Actions, execução 52558097707: **0 erros, 0 avisos**. EX5 SHA-256 `7d120f88a65ad71494718e8c3f12a047a268ec7852b280cd2f2aaec55e39280a`.
- Simulador: **266 de 266**. O Copilot rodou por conta própria os 255 da V1.45; os da V1.46 ainda não.
- Backtests: **os quatro da carteira deram as mesmas operações da V1.45, uma por uma, e iguais aos da V1.44**

| US$ 2.342, cinco presets de 0,25% | Spread de hoje | Spread da época |
|---|---|---|
| mar/2023 a nov/2026 | 8,4% ao ano, queda 7,3% | **3,9% ao ano, queda 6,9%** |
| mar/2018 a dez/2022 | 15,3% ao ano, queda 9,0% | **0,2% ao ano, queda 7,8%** |

Pacote `pacotes/SMC_SmartGrid_V1.46_DEMO.zip`, SHA-256 `66f424a16e1c896347efe7d92517981489b4b9bf86b14004d8fd2294c8cfc613`.

## Limites
- Uma ordem executada pela corretora mais de 2 minutos depois, sem aparecer antes, ainda escapa da espera. Nesse caso o robô adota a posição, mantém o stop e não abre outra naquele gráfico, mas outro gráfico pode ter aberto.
- O preset confere nome, estratégia e tempo. Mudar o risco ou outro parâmetro à mão não é detectado.
- Falta ver o desenho no MT5, rodar o Testador do MT5 e a demo.
