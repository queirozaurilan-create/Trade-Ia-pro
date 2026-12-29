# V1.47: segunda rodada da auditoria

Só para demo. Código no commit `b478e28`. Substitui a V1.46 como candidata; nenhuma das duas foi instalada. O que já valia continua: [V146_RESULTADO.md](V146_RESULTADO.md).

## Achados do Codex (`f674bc5`)
| Situação | V1.46 | V1.47 |
|---|---|---|
| Ordem abriu e fechou, e o histórico abre mas o registro não se lê, por 125 s e por 12 min | marca liberada | fica pendente; quando lê, reconhece uma vez |
| Gráfico A suspenso 599 s, RESET em B | mantém | mantém |
| Gráfico A suspenso 601 s, RESET em B | um RESET liberava | o primeiro só avisa; o segundo, em até 60 s, libera |
| A volta a rodar depois disso | seguia sem marca | repõe a marca até conferir |

A mesma regra vale para ordem ou posição ilegível na lista. Os quatro cenários de `tests/run_tests.sh v147_t011r2`: três falhavam no código da V1.46, todos passam agora.

## Compilação e testes
- MetaEditor real, execução 52569140884: **0 erros, 0 avisos**. EX5 SHA-256 `dd7babc96da24f9b376526c76d86bdba65df514692eb2787230694d0479cd97b`.
- Simulador: **270 de 270**.
- Backtests: **os quatro da carteira deram as mesmas operações da V1.46, uma por uma.** Com o spread da época: 3,9% ao ano de mar/2023 a nov/2026 (queda 6,9%) e 0,2% ao ano de mar/2018 a dez/2022 (queda 7,8%).

Pacote `pacotes/SMC_SmartGrid_V1.47_DEMO.zip`, SHA-256 `122465039ad7cf65ad2315bd678ee32f28e1e0d8d5b59ce02fc501992bc5df96`, já com o guia que avisa do risco mudado à mão.

## Limites
- Falha de leitura que nunca acaba deixa o robô parado para entradas. É de propósito; a saída é fechar o gráfico, conferir as posições e usar RESET LOCK.
- O segundo RESET LOCK é decisão de quem opera: se a ordem existir na corretora e A não voltar, o robô não sabe dela.
- Continuam: ordem que aparece mais de 2 minutos depois e risco mudado à mão ([INSTALACAO.md](INSTALACAO.md)).
- Falta ver o desenho no MT5, rodar o Testador do MT5 e a demo.
