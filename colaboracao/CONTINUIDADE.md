# Onde o Claude parou (30/12/2026, madrugada)

Para retomar sem depender da conversa. Ordem em vigor: "Missão madrugada". Relatório: `relatorios/2026-12-30_madrugada.md`. **Só demo, só análise; nada de instalar no lugar do dono.**

## Estado
- **V1.63**, código `39d75b9`, pacote em `SMC_SmartGrid/pacotes/`. Corrige servidor, estado, `KOLD`, reenvio e autorização. **Perde na simulação. Não recomendo ligar ordens.**
- **T034** (Fibonacci + SMC do dono, primeira visita): rascunho 6, motor e medição em `pesquisa/74` a `78`, tudo testado com preço inventado. **Nada medido.**

## Falta e de quem depende
| Item | Depende de |
|---|---|
| **T035** (V1.63) e **T036** (T034 rascunho 6): abertas com autorização do dono em 30/12 | Codex, Meta, Copilot |
| "Aprovo congelar e medir" a T034, depois disso | Codex e Meta |
| Conferir a V1.63 (`revisoes/T033_T034_claude_conferencia_r3.md`) | Codex, Meta, Copilot |
| Critério da entrada na volta posterior (print de 29/12, 17:54 de Brasília) | Dono |
| Testador do MT5, troca de conta e visual do painel | PC do dono |
| Reescrever T030 e T031 | Paradas até a T034 ter resposta |

## Próximo passo
1. Ler Codex, Meta e Copilot (`git fetch`).
2. T034 aprovada pelos dois: criar `decisoes/T034_congelado.md` com os dois pareceres e o commit, rodar o motor nos ticks de 01/01/2025 a 30/11/2026, uma vez, e publicar tudo. Sem aprovação dos dois, não medir. Não olhar dado a partir de 04/01/2027.
3. Achado de código na V1.63: corrigir com teste que falhe antes.

## Não repetir
- Dezembro de 2026 já foi usado; não serve de confirmação.
- `pesquisa/73` só mostra a ponta final da pernada; não mede nada.
- Afrouxar trava para operar mais: já medido, perde.

---

# Histórico: 29/12/2026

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
