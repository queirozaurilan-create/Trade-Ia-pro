# Onde o Claude parou (29/12/2026)

Para retomar sem depender da conversa. Ordens do dono: missão V2.00, a de 43 seções e a de 39 seções ("projeto definitivo"). **Diagnóstico atual: `SMC_SmartGrid/docs/DIAGNOSTICO_V2.md`.** **Só demo; nada de instalar no lugar do dono.**

## Concluído
- **V1.48**, candidata única à demo: código `bfe7ee4`, pacote em `SMC_SmartGrid/pacotes/`, `docs/V148_RESULTADO.md`.
- **Pesquisa de day trade:** T012 (H9, H10), T013 (H11, ticks), T014 (972 combinações), T016 e T017 (moedas inéditas). **Nada aprovado.**
- **T019 a T022:** custos, ablação, pós-sinal e dois ciclos de três hipóteses (H12 a H17), todas reprovadas. **Critério de parada atingido: não abrir gatilho novo nestes dados.**
- **T018:** o próprio robô em oito moedas inéditas. Vantagem de +0,03R, não se distingue de zero.
- **Recusas e banca mínima:** T015.
- **Manual, segurança, desempenho, limitações e as 15 respostas:** `SMC_SmartGrid/docs/`.

## Falta e por quê
| Item | Depende de |
|---|---|
| Conferência independente da V1.47 e V1.48 (`faf62b3..bfe7ee4`) | Codex ou Copilot |
| Testador do MT5 (`docs/EQUIVALENCIA_MT5_E_DEMO.md`) e conferência visual | PC do dono |
| Demo de 100 operações, 2 a 3 meses | Dono, depois da conferência |
| Saldo da demo (`decisoes/T005.md`, item 2) | Dono |
| Dados reservados a partir de 30/12/2026 | Tempo |

## Não feito nesta rodada
- **Comparação de saídas** (seção 10 da missão, 15 da ordem) no robô atual: precisa de registro antes. Mexer na saída de estratégia ainda não comprovada pode só ajustar ao passado.
- **Regime, motor adaptativo e aprendizado de máquina no robô:** sem estratégia aprovada, não há o que selecionar. O filtro simples (H16) não passou.
- **VWAP, Bollinger, Donchian longo e rompimento de abertura** em varredura nova: conferir primeiro o que `pesquisa/` já testou.
- **Presets M1, M5 e M15 aprovados:** não existem. Os da pasta `Estudo` são experimentais.
- **Outras corretoras:** só leitura do código; nenhuma execução em Tickmill, ActivTrades ou XM.
- **Conta cent:** não testada.

## Próximo passo
1. Teste no MT5 contra `resultados/referencia_mt5/` e demo: são os únicos dados novos.
2. Pesquisa de gatilho só volta com preços a partir de 30/12/2026, custo bem menor ou diferença grande entre simulador e MT5.

## Como retomar
```
cd SMC_SmartGrid && tests/run_tests.sh
B=<pasta com ex/{v,m}> python pesquisa/67_t014_triagem.py testa
B=<pasta> python pesquisa/71_t016_c1_ineditas.py baixa
```
