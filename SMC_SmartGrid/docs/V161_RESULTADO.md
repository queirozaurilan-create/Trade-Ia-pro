# V1.61: correções da revisão do Codex

Só para demo. Substitui a V1.60. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.** O que o robô tem está em [V160_RESULTADO.md](V160_RESULTADO.md).

| Falha | V1.60 | V1.61 |
|---|---|---|
| GRID OFF clicado com um sinal de grid esperando o gatilho | 14 de 25 ordens saíam | 0 |
| Servidor trocado no meio do candle, com cesta aberta | 94 níveis novos | 0 |
| Preço piora entre o cálculo e o envio | risco até o stop de até 1,29% | até 0,99%; se não couber, a ordem não sai |
| Fibonacci entrava depois de o preço furar a origem da pernada | 30 de 907 | 0 |

## Resultado dos presets, 01/09 a 30/11/2026
Mesma medição da V1.60, com as travas semanal e de queda total afrouxadas.

> **Correção, 30/12/2026:** as colunas de operações por dia e acerto contavam cada parcial e cada nível do grid como uma operação. Os números certos da V1.63, que faz as mesmas operações da V1.61 e da V1.62, estão em `colaboracao/resultados/T033_decomposicao_perdas.md`. O resultado em dinheiro não muda.

| Preset | Banca | Operações por dia | Depois dos custos |
|---|---|---|---|
| BTC GRID OFF | US$ 300 | 4,9 | **-28,9%** |
| BTC GRID ON | US$ 300 | 5,4 | **-29,7%** |
| BTC M1 | US$ 300 | 8,8 | **-50,0%** |
| Ouro, os três | US$ 300 | 0 | 0% |
| Ouro GRID OFF | US$ 2.000 | 5,2 | **-15,4%** |
| Ouro GRID ON | US$ 2.000 | 6,0 | **-24,4%** |

## Limites
- 1% é o risco **planejado**. A corretora pode executar em preço pior que o pedido, e um salto do preço pode passar do stop. No simulador, o risco aberto medido chegou a 1,2%. O caso fica registrado como RISCO_NA_EXECUCAO.
- Continuam abertos: duas diferenças de saldo aceitas em separado com DESTRAVAR; nome do arquivo de estado sem o servidor.
- Falta o Testador do MT5, a conferência visual e nova revisão das outras IAs.

## Verificação
- Simulador: **410 de 410**. Presets antigos: **5.307 operações idênticas** às da V1.48.
- MetaEditor real, execução 52657423074, código `4d3fa62`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.61_DEMO.zip`, EX5 SHA-256 `f303e36cd216…`.
