# Conferir o simulador no MT5 e plano da demo

Não tenho acesso ao seu MT5, então **a equivalência não foi verificada**. Tudo o que está publicado vem do meu simulador. Este é o teste que decide se ele merece confiança.

## 1. Testador do MT5 (uns 30 minutos)
1. Compile a V1.48 numa pasta separada (`Experts/SSG_V148`), sem substituir a instalada.
2. Ctrl+R. Conta demo Exness, `BTCUSDm`, gráfico H1, **cada tick baseado em ticks reais**, 01/06/2026 a 30/11/2026, depósito de **US$ 100.000**. Esse saldo é só para o lote mínimo não atrapalhar a comparação.
3. Preset `Risco_025/BTC_Impulso_H1_R025.set`, com `InpEnableNewsFilter=false`.
4. Copie `Common/Files/SSG/tester/BTCUSDm_..._cestas.csv` **antes** de rodar outro teste.
5. Repita com BTC Pontuação H4, ETH Impulso H1 e ETH Pontuação H4.
6. Compare, com Python 3:

```
python tools/compara_mt5.py ../colaboracao/resultados/referencia_mt5/BTC_Impulso_H1_cestas.csv ARQUIVO_DO_MT5.csv
```

**Critério fixado antes:** 90% das operações iguais em hora e lado (5 minutos de folga) e diferença média de até 0,05R. Se não passar, os números do simulador ficam suspensos até eu achar a causa. Se preferir, me mande só os arquivos e eu comparo.

| Referência jun–nov/2026 | Operações |
|---|---:|
| BTC Impulso H1 | 87 |
| BTC Pontuação H4 | 48 |
| ETH Impulso H1 | 98 |
| ETH Pontuação H4 | 56 |

## 2. Demo
- Quatro gráficos: BTC e ETH, Impulso H1 e Pontuação H4, presets `Risco_025`. Notícias ligadas, grid desligado.
- Prazo: 100 operações ou 3 meses, o que vier depois. Nenhum parâmetro muda no meio.
- Toda semana: copiar os `_cestas.csv` e o Registro.

**Parar e me chamar:** operação sem stop, risco acima de 0,30% numa entrada, trava de drawdown, ordem repetida ou robô sem gerenciar uma posição.

**O que 100 operações dizem:** se spread, deslize e execução batem com o simulador. **O que não dizem:** se há lucro. Com vantagem de 0,03R e desvio perto de 1,5R, seriam precisas mais de 15 mil operações para ter 80% de chance de enxergá-la.
