# V1.62: conta, servidor e saldo

Só para demo. Substitui a V1.61. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.**

| Falha | Antes | V1.62 |
|---|---|---|
| Mesmo número de conta em dois servidores dividia travas, quedas e arquivo de estado | misturava | cada servidor tem o seu; ida e volta conferida |
| Atualizar a versão poderia usar o estado de outra conta | não conferia | só usa se um negócio ou posição guardada existir nesta conta; se não, abre pausado e avisa. O estado antigo nunca é apagado |
| Versão antiga e nova juntas na mesma conta | possível | a nova não inicia |
| Duas diferenças de saldo aceitas com DESTRAVAR e registros voltando depois (`KOLD`) | podia travar ou contar errado | até quatro guardadas em separado; voltam em qualquer ordem, até 30 dias depois |
| Servidor muda entre a recusa da corretora e a nova tentativa | sem conferência naquele ponto | conta e servidor conferidos em toda tentativa. Fechar e proteger continuam permitidos |
| Risco mudado à mão nos parâmetros com ordens autorizadas | autorização continuava | volta para SÓ ANÁLISE |
| GRID ligado depois de LIGAR ORDENS | valia direto | pede LIGAR ORDENS de novo |
| Fibonacci desenhado com o motor desligado | parecia ativo | "Fib 61,8% (só desenho)" |
| Grid ligado, mas só coube 1 posição | dizia só "Ligado" | "Ligado, só coube 1 posição" |

## Resultado dos presets, 01/09 a 30/11/2026
**Operação por operação igual ao da V1.61** nas 24 medições. Com as travas semanal e de queda total afrouxadas:

> **Correção, 30/12/2026:** as colunas de operações por dia e acerto contavam cada parcial e cada nível do grid como uma operação. Os números certos da V1.63, que faz as mesmas operações da V1.61 e da V1.62, estão em `colaboracao/resultados/T033_decomposicao_perdas.md`. O resultado em dinheiro não muda.

| Preset | Banca | Operações por dia | Depois dos custos |
|---|---|---|---|
| BTC GRID OFF | US$ 300 | 4,9 | **-28,9%** |
| BTC GRID ON | US$ 300 | 5,4 | **-29,7%** |
| BTC M1 | US$ 300 | 8,8 | **-50,0%** |
| Ouro, os três | US$ 300 | 0 | 0% |
| Ouro GRID OFF | US$ 2.000 | 5,2 | **-15,4%** |
| Ouro GRID ON | US$ 2.000 | 6,0 | **-24,4%** |

Com todas as travas, o BTC para em cerca de 10 dias com queda de 10%.

## Limites
- 1% é o risco **planejado**, com todos os níveis, comissão e preço da tentativa somados. No teste mais duro o máximo foi 0,994%. Um salto de preço pode passar disso.
- Se duas gravações do MT5 falharem ao mesmo tempo, o aviso entre gráficos só aparece na conferência periódica.
- Falta o Testador do MT5, trocar de conta de verdade em SÓ ANÁLISE, ver o painel no MT5 e a conferência das outras IAs.

## Verificação
- Simulador: **446 de 446**. Presets antigos: **5.307 operações idênticas** às da V1.48.
- MetaEditor real, execuções 52675226322 e 52675392863, código `915aaca`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.62_DEMO.zip`, EX5 SHA-256 `dca187274e88…`.
