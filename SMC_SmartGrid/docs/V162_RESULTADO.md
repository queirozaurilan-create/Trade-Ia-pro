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

@@RES@@
