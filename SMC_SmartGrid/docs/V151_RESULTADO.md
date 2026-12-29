# V1.51: depósito que escondia uma perda

> **Substituída pela [V1.52](V152_RESULTADO.md):** faltava o caso em que a perda e o depósito, os dois, ainda não aparecem no histórico. Não instale esta.

Só para demo. **Não instalada.** Substitui a V1.50. **Entradas e saídas iguais; não aumenta o lucro.** Ainda não é a V2.00.

O Codex apontou: a V1.50 comparava só o saldo. Se uma perda de US$ 1.000 e um depósito de US$ 1.000 chegassem juntos, o saldo voltava ao mesmo valor e o robô não via a perda. As travas de perda não disparavam. **Reproduzido e corrigido.**

| Falha provocada no simulador (conta de US$ 10.000) | V1.50 | V1.51 |
|---|---|---|
| Perda e depósito iguais, juntos | dia 0%, sem trava | dia −11,1%, travado |
| O mesmo, sem aviso do MT5 | dia 0%, sem trava | igual, em até 70 segundos |
| Lucro e saque iguais, juntos | dia 0% | dia +9,1% |
| Saldo igual, mas falta a perda ou o depósito no histórico | não percebia | bloqueia entradas; acerta quando o registro aparece |
| Dois gráficos, com queda do robô em cada gravação (44 casos) | nenhum via a perda | os dois travam, com a mesma perda |

Os números batem com os da mesma perda e do mesmo depósito em momentos separados.

**Como ficou:** o robô confere o histórico a cada aviso de negócio, por 10 segundos depois dele e a cada minuto, mesmo com o saldo parado. O saldo é lido só depois de o robô ganhar a vez entre os gráficos. Ajuste interrompido é terminado antes de qualquer atalho.

**Limite:** se o MT5 não avisar do negócio, a perda escondida pode levar até 1 minuto para aparecer.

## Verificação
- Simulador: **330 de 330**.
- MetaEditor real, execução 52628477078, código `9011fc2`: **0 erros, 0 avisos**.
- Quatro backtests de 2023 a 2026 contra a V1.48: **5.307 operações idênticas**, arquivo inteiro comparado.

## Pacote
`pacotes/SMC_SmartGrid_V1.51_DEMO.zip`, com o EX5 da execução acima (SHA-256 `41841000eea6…`).

## Falta
Testador do MT5, conferência visual e revisão do Codex e do Copilot.
