# V1.64: conta certa em toda ordem

Só para demo. Substitui a V1.63. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.** Os números estão em [V162_RESULTADO.md](V162_RESULTADO.md).

Corrige o que Codex e Meta apontaram na T035. Os testes novos rodaram também na V1.63, para ver se a falha era real.

| Falha (casos raros) | V1.63 | V1.64 |
|---|---|---|
| O servidor muda no meio de um fechamento | 830 ordens saíam para o servidor errado, em 321 trocas | 0 |
| O servidor muda entre abrir e pôr o stop | 361 ordens saíam para o servidor errado, em 357 trocas | 0 |
| O outro servidor tem posições com o mesmo número | 1.416 ordens indevidas | 0 |
| A conta muda com operação aberta e depois volta | operação reconhecida em 0 de 6 | 6 de 6 |
| Estado antigo de outro servidor com o mesmo número de negócio | aceitava | não usa, não apaga e abre pausado |
| As duas gravações do aviso de saldo falham | 19 de 26 aberturas com referência velha | relê o histórico antes de cada abertura: 0 de 26 |

- **Toda ordem** (abrir, mover stop, fechar, apagar pendente) confere conta e servidor antes de sair, de novo a cada tentativa. Fechar e mover stop conferem também o ativo e o número do robô.
- **Conta trocada com o robô ligado:** ele para, avisa no gráfico e não grava nada até ser recarregado. As operações da outra conta ficam com o stop que já está na corretora.
- **Estado de versão antiga** só é aproveitado se o saldo guardado, somado a tudo o que veio depois, der o saldo de agora; ou se a posição aberta tiver o comentário exato daquela cesta.

## Risco medido de novo
O teste anterior usava o maior valor entre saldo e patrimônio, o que favorecia o robô. Agora mede em **cada abertura**, sobre o **menor** dos dois, com preço executado, comissão, execução parcial e o que está reservado: 341 aberturas, 311 com patrimônio abaixo do saldo; maior cesta **0,981%** (limite 1%), aberto nos dois ativos 1,387%, com reservas **1,729%** (limite 2%). A V1.63 dá os mesmos números: o robô já respeitava, faltava a prova.

## O que continua sem prova
- Dois servidores com o mesmo número de negócio, os mesmos valores depois dele e o mesmo saldo final não têm como ser distinguidos em estado de versão antiga. Não vale para estado gravado da V1.62 em diante, que traz o nome do servidor.
- No MT5 de verdade a troca de conta não foi testada. Só no simulador.

## Verificação
- Simulador: **465 de 465**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61.
- MetaEditor real, execução 52761606366, código `3bf4b23`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.64_DEMO.zip`, EX5 SHA-256 `bfd5ed306800…`.
- Falta: conferência das outras IAs, Testador do MT5 e trocar de conta de verdade em SÓ ANÁLISE.
