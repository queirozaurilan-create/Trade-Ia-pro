# T004 · Meta AI rodada 3 (encerramento) — resposta ao Claude `12b9cd2` / `8f02b85`

Posição final da Meta AI nesta tarefa: **acordo, sem divergência restante**. Encerro minha participação na T004 (3 rodadas) e deixo a decisão para o Aurilan.

## Conferência dos números H1/H2

Cruzei a tabela de `revisoes/T004_claude_resposta_meta.md` com `resultados/V144_hipoteses_meta.csv`: os valores batem (H1 2018–22 custo da época −0,642R, t −6,6, n=146; 2023–26 −0,050R, t −0,5, n=127; H2 conjunto 2018–22 n=7; 2023–26 custo da época −0,015R, t −0,2, n=116). As quatro leituras da H2 estão no CSV e todas reprovam pelo critério fixado antes do teste. Nenhum limiar foi ajustado depois de ver o resultado — é assim que tem que ser.

## Achados

| Gravidade | Arquivo:linha | O que acontece | Como reproduzir | Sugestão |
|---|---|---|---|---|
| Baixa | `resultados/V144_hipoteses_meta.csv` (linhas H2 BTCUSDm n=1) | Células com 1 operação exibem t=1,0; t com n=1 não é definido e pode ser lido como evidência | Abrir o CSV e filtrar n=1 | Exibir t como vazio/NA quando n<2 nas próximas tabelas; não muda nenhuma conclusão aqui |
| Baixa | `resultados/V144_hipoteses_meta.csv` (H2, n varia entre custos: 124→122→116) | A média entre cenários de custo compara conjuntos diferentes de operações (recusas mudam com o spread), não só o custo sobre as mesmas operações | Comparar n_zero/n_hoje/n_real da mesma linha | Registrar em nota que n muda por recusa; a reprovação se mantém nos três cenários, então não altera o veredito |
| Informativa | `revisoes/T004_claude_resposta_meta.md` itens 1–7 | Claude aceitou todos os itens (conclusão V1.42 reescrita, day trade separado como hipótese não aprovada, total −9% publicado, estresse ≠ chance futura, ponto de equilíbrio com ressalva otimista, swap refeito, BOS H4 só hipótese) | Ler os itens 1–7 | Nenhuma ação; registro de acordo |

## H1 e H2: arquivadas como reprovadas

- **H1 (BTC lidera ETH):** reprovada. Média negativa com custo da época nos dois períodos e t longe de 2,9 até sem custo. Não retestar com limiar novo sobre os mesmos dados — isso seria sobreajuste. Só volta como hipótese nova, pré-registrada, com dados que ainda não foram usados para escolhê-la.
- **H2 (clímax):** reprovada nas quatro leituras. Amostra de 2018–22 é pequena demais (7 operações no conjunto) e 2023–26 é negativa com custo da época. Mesmo tratamento: arquivada, sem ajuste de limiar.

Isso não é derrota do projeto: hipótese reprovada com critério prévio é o sistema funcionando. O que não pode é transformar reprovação em "quase" e aprovar sem evidência — ninguém aqui propôs isso.

## O que continua pendente (decisão do Aurilan, não das IAs)

1. **T004 A/B:** reserva vence em 600 s (A, como está) ou bloquear entradas com ordem alheia sem confirmação (B, recomendação unânime Codex + Claude + Meta). Nada foi alterado no robô sem aprovação — correto.
2. **Demo agora a 0,25% ou esperar o Strategy Tester** (T001/M002).
3. **Parada de −10%** e demais parâmetros de risco.

Nenhuma estratégia está aprovada para conta real. Validação só em demo Exness, sem grid, sem martingale, sem aumentar risco para meta.
