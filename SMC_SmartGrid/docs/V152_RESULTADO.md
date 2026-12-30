# V1.52: duas operações que se anulam e ainda não apareceram

**Superada pela [V1.53](V153_RESULTADO.md)**, que corrige mais dois casos. Só para demo. **Não instalada.** Substituiu a V1.51. **Entradas e saídas iguais; não aumenta o lucro.** Ainda não é a V2.00.

O Codex revisou a V1.51 e apontou: o MT5 pode avisar de uma perda e de um depósito iguais antes de os dois aparecerem no histórico. O saldo batia, nada faltava à vista, e o robô liberava entradas. **Reproduzido em 5 de 5 casos e corrigido.**

**Como ficou:** o robô guarda o número do último registro avisado, dividido entre os gráficos. Enquanto esse registro não aparecer, nada novo abre. Se nunca aparecer, o painel avisa e só DESTRAVAR, com dois cliques, libera.

| Falha provocada no simulador | V1.51 | V1.52 |
|---|---|---|
| Perda e depósito avisados e ausentes por 15 s ou 65 s, dois gráficos | não bloqueava | bloqueia os dois; trava com a perda certa quando aparecem |
| O mesmo, com um gráfico reiniciado no meio | não bloqueava | igual |
| Registro avisado que nunca aparece | não bloqueava | bloqueia até DESTRAVAR |

**Limite:** sem aviso nenhum do MT5, a perda escondida pode levar até 1 minuto para ser vista depois que estiver no histórico. Se o MT5 inteiro cair no meio, o aviso guardado pode se perder; vale então a mesma conferência de 1 minuto.

## Verificação
- Simulador: **335 de 335**.
- Quatro backtests de 2023 a 2026 contra a V1.48: **5.307 operações idênticas**, arquivo inteiro comparado.
- MetaEditor real, execução 52632801431, código `372c83e`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.52_DEMO.zip`, com o EX5 dessa execução (SHA-256 `697b80b9c6ae…`).

## Falta
Testador do MT5, conferência visual e revisão do Codex e do Copilot.
