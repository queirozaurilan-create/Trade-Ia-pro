# V1.53: saldo e histórico conferidos em qualquer ordem

Só para demo. **Não instalada.** Substitui a V1.52. **Entradas e saídas iguais; não aumenta o lucro.** Ainda não é a V2.00.

O Codex e a Meta acharam o mesmo furo na V1.52: se uma perda e um depósito atrasam e um negócio **mais novo** aparece antes, o robô liberava entradas e a perda nunca era contada. **Reproduzido em 10 de 10 casos e corrigido.**

## O que mudou
- A conferência soma todo o histórico recente de uma vez. A ordem em que os registros aparecem não importa mais, e nada é contado duas vezes.
- Aviso recebido em **um** gráfico proíbe entrada em **todos**, na hora, até conferir. Vale também para um ajuste que parou no meio.
- **LIGAR ORDENS vale só para a mesma versão e o mesmo preset.** Trocou a versão, volta para SÓ ANÁLISE.
- Painel: a primeira aba ganhou último sinal, grid, saldo, lucro acumulado, semana, posições e a linha **"Saldo e histórico"** (Conferidos, Conferindo ou "Não batem, entrada proibida"). [Imagem](img/painel_v153.png)

| Falha provocada no simulador | V1.52 | V1.53 |
|---|---|---|
| Perda e depósito atrasados, negócio mais novo visível (15 e 65 s; reinício, gravação falhando, sem aviso) | 10 de 10 erradas | certas |
| Aviso só no gráfico A, B tenta entrar | liberava | proibido |
| Ajuste parado no meio, com saldo igual | liberava | proibido e completado |
| Primeira abertura com registros atrasados | liberava | espera |
| Registro que aparece depois do DESTRAVAR | saque ficava como perda | ajustado uma vez |
| Corretora recusa fechar por 5 minutos, com reinício ou internet caída 2 minutos | teste novo | stop fica, nada abre, tenta a cada 2 s, conta uma vez |
| 40 sorteios com atrasos, ordem trocada, avisos perdidos, 838 quedas e gravação falhando | teste novo | 40 de 40 certos |
| Vir da V1.52, ou voltar a ela, com saque no meio | teste novo | ajusta uma vez |

## Limites
- Sem nenhum aviso do MT5, e com o saldo igual, a perda escondida pode levar até 1 minuto para ser vista.
- Registro que demore mais de cerca de 1 dia para aparecer pode ficar fora da janela. Se houve aviso, o robô continua proibido de abrir até DESTRAVAR.
- Desenho de Fibonacci no gráfico: não foi feito. Era opcional.

## Verificação
- Simulador: **361 de 361**. O simulador tinha dois defeitos, corrigidos nesta versão: lia o registro errado quando chegavam fora de ordem, e seguia com o programa antigo se a compilação falhasse.
- Quatro backtests de 2023 a 2026 contra a V1.48: **5.307 operações idênticas**, arquivo inteiro comparado.
- MetaEditor real, execução 52646658238, código `56947c8`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.53_DEMO.zip`, EX5 SHA-256 `6a630cb10abc…`.

## Falta
Testador do MT5 e conferência visual no seu computador ([roteiro](ROTEIRO_TESTADOR_MT5.md)); revisão do Codex, da Meta e do Copilot. **Até lá, só em SÓ ANÁLISE.**
