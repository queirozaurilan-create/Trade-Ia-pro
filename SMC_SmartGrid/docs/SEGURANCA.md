# Relatório de segurança (V1.48)

Cada proteção abaixo tem teste automático no simulador (`tests/run_tests.sh`). Simulador não é a corretora: a demo e o Testador do MT5 ainda faltam.

| Risco | Como o robô responde | Cenários |
|---|---|---|
| Ordem duplicada, requote, resposta perdida ou execução parcial | Marca a ordem antes de enviar, procura-a na conta antes de tentar de novo; na dúvida, ninguém abre outra | `v145_pendente`, `v145_t011`, `v147_t011r2` |
| Histórico ilegível | A ordem continua pendente. **Novo:** se o saldo mudou e não dá para saber se foi saque, depósito ou resultado, suspende entradas em vez de supor | `v148_leitura` |
| Ordem aberta sem stop | Repõe o stop ou fecha; enquanto não consegue, cuida dela e não abre outra | `v148_orfa` |
| Reinício, queda de energia, estado perdido | Reconstrói pelas posições, histórico e arquivo; sem registro, adota e protege | `reinicio` e cenários de estado |
| Dois gráficos ao mesmo tempo | Vez de enviar compartilhada; risco e travas conferidos de novo com a vez na mão | `c001_*` |
| Saque ou depósito | Ajusta as referências; não vira lucro nem perda | `fluxo_caixa`, `v148_leitura` |
| Preset errado | Não abre operação | `v145_preset` |
| Conta real | Bloqueada por padrão | cenários de conta |
| Posição manual ou de outro robô | Ignorada, mas a margem e a exposição dela contam | cenários de magic |

**Também conferido no código:** sem DLL, sem acesso à internet, sem prazo de validade escondido, sem senha ou número de conta. Martingale e grid desligados nos presets da demo.

## O que ele não resolve
1. **Risco mudado à mão** no parâmetro não é percebido.
2. **Ordem executada mais de 2 minutos depois** de sumir pode ser vista tarde.
3. **Salto de preço** pode passar do stop: a perda fica maior que 0,25%.
4. **Dois computadores** na mesma conta não se enxergam.
5. **Histórico fora do ar por muito tempo, depois de o saldo mudar:** as travas de perda ficam sem atualizar até ele voltar. Nesse tempo não há entrada nova e o stop de cada posição continua na corretora.
6. O RESET LOCK confia em quem aperta.
