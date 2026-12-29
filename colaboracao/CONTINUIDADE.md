# Onde o Claude parou (29/12/2026)

Para retomar sem depender da conversa. Ordem do dono: missão V2.00 e a ordem de 43 seções que veio depois. **Só demo; nada de instalar no lugar do dono.**

## Concluído
- **V1.48**, candidata única à demo: código `bfe7ee4`, pacote em `SMC_SmartGrid/pacotes/`, `docs/V148_RESULTADO.md`.
- **Pesquisa de day trade:** T012 (H9, H10), T013 (H11, ticks), T014 (972 combinações), T016 e T017 (moedas inéditas). **Nada aprovado.**
- **T018:** o próprio robô em oito moedas inéditas. Vantagem de +0,03R, não se distingue de zero.
- **Recusas e banca mínima:** T015.
- **Manual, segurança, desempenho, limitações e as 15 respostas:** `SMC_SmartGrid/docs/`.

## Falta e por quê
| Item | Depende de |
|---|---|
| Conferência independente da V1.47 e V1.48 (`faf62b3..bfe7ee4`) | Codex ou Copilot |
| Testador do MT5 e conferência visual | PC do dono |
| Demo de 100 operações, 2 a 3 meses | Dono, depois da conferência |
| Saldo da demo (`decisoes/T005.md`, item 2) | Dono |
| Dados reservados a partir de 30/12/2026 | Tempo |

## Não feito nesta rodada
- **Comparação de saídas** (seção 10 da missão, 15 da ordem) no robô atual: precisa de registro antes. Mexer na saída de estratégia ainda não comprovada pode só ajustar ao passado.
- **MAE e MFE** por operação, classificador de regime, portfólio adaptativo e aprendizado de máquina: sem estratégia intradiária aprovada, não há o que selecionar.
- **VWAP, Bollinger, Donchian longo e rompimento de abertura** em varredura nova: conferir primeiro o que `pesquisa/` já testou.
- **Presets M1, M5 e M15 aprovados:** não existem. Os da pasta `Estudo` são experimentais.
- **Outras corretoras:** só leitura do código; nenhuma execução em Tickmill, ActivTrades ou XM.
- **Conta cent:** não testada.

## Próxima pesquisa que faz sentido
1. Custo e execução do Impulso e da Pontuação com ordem limitada, em vez de mais gatilhos em M1 e M5. Registrar antes; as oito moedas já foram usadas e não servem mais como dado inédito.
2. Demo: é o único dado novo que chega sozinho.

## Como retomar
```
cd SMC_SmartGrid && tests/run_tests.sh
B=<pasta com ex/{v,m}> python pesquisa/67_t014_triagem.py testa
B=<pasta> python pesquisa/71_t016_c1_ineditas.py baixa
```
