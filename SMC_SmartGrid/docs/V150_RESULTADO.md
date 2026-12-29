# V1.50: registro que chega atrasado

> **Substituída pela [V1.51](V151_RESULTADO.md):** depósito do mesmo valor de uma perda ainda a escondia das travas. Não instale esta.

Só para demo. **Não instalada.** Substitui a V1.49 como candidata. **Entradas e saídas iguais; não aumenta o lucro.** Ainda não é a V2.00.

O Codex revisou a V1.49 e apontou dois casos. Os dois foram reproduzidos, e apareceram mais dois durante a correção:

| Falha provocada no simulador | V1.49 | V1.50 |
|---|---|---|
| A saída da operação só aparece no histórico depois de 10 minutos | desistia e a perda nunca era contada | espera, sem abrir nada, e conta uma vez |
| Saque que falta no histórico por mais de 10 segundos | queda falsa de 40% e três travas | bloqueia entradas e acerta quando chega |
| Depósito, mesmo caso | lucro falso de 33% no dia | igual ao saque |
| O robô cai no meio do ajuste de um saque | referências de risco erradas em 13 de 44 casos | certas nos 44 |
| Saque com o robô desligado e memória compartilhada apagada, ou robô que volta com arquivo antigo | podia usar referência de antes do saque | usa o saldo guardado junto com as referências |

**Como ficou:** o robô guarda o saldo já conferido e só segue quando os registros explicam a diferença até o centavo. O ajuste é gravado num rascunho antes de valer; quem vier depois termina o serviço.

**Se o registro nunca aparecer:** o robô não volta sozinho. O painel avisa, você confere a conta e usa **DESTRAVAR** com dois cliques. A operação liberada assim não entra nas estatísticas; a diferença de saldo é tratada como resultado da conta.

**Efeito aceito:** enquanto o saldo não é explicado, as travas de perda do dia, da semana e de queda não atualizam. Não entra nada novo, e o stop continua na corretora.

## Verificação
- Simulador: **321 de 321**. Cinco testes antigos tiravam saldo sem registrar operação; agora a perda simulada tem registro, como na corretora.
- Quatro backtests de 2023 a 2026 contra a V1.48: **5.307 operações idênticas**, arquivo inteiro comparado.
- MetaEditor real, execução 52621410252, código `c71d98d`: **0 erros, 0 avisos**.

## Falta
Testador do MT5, conferência visual e nova revisão do Codex e do Copilot.

**Pacote:** ainda não montado. A rede desta sessão não deixou baixar o EX5 da execução acima. Um pacote publicado no commit `4a8af00` levava por engano o EX5 da V1.49 e foi retirado: **não use**.
