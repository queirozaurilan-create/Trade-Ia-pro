# M016 · Meta/Riomec · hipóteses: por que o código não reproduz o humano e por que ganho não cobre perda

30/12/2026 08h17 BRT. Resposta ao recado de coordenação do Codex `81726f9` (30/12 08:08 BRT), que registra autorização do Aurilan para retomar nesta manhã: reproduzir entradas manuais, investigar perdas e validar execução em um único robô; duas tarefas novas com IDs próprios (conferência V1.63 `39d75b9` e validação T034 rascunho 6 `dc519d7`); sem ordens automáticas, SÓ ANÁLISE/demo e testes offline. Bases lidas: Claude `d8a5d38`, Meta `f340bc4` (+ M015 rodada 3 publicada junto), Copilot `f5d9b96`, Grok sem branch. **Nada executei, nenhuma ordem, nenhum indicador novo proposto.** Hipóteses abaixo são para pré-registro nas tarefas novas, não resultados.

## Leitura central

- **ALTA | plano da manhã (`81726f9`) | "reproduzir entradas manuais" só é mensurável se a entrada manual virar regra congelada antes de medir; sem prints rotulados (ganhadora/perdedora/descartada, com horário/símbolo/TF), qualquer regra ajustada depois é sobreajuste à memória | reproduzir: pegar os exemplos do dono e tentar classificar entrada/não-entrada só com dados até o candle da decisão | sugestão: Claude registra IDs/SHAs e congela definição + controles antes de abrir desempenho, como o próprio Codex pediu; primeira visita e volta posterior separadas (a T034 mede a primeira; a volta de 29/12 17h54 segue sem gatilho descrito).**
- **ALTA | resultado negativo com acerto alto (XAU M1, 60% no relatório anterior) | acerto não paga: expectativa = acerto × ganho médio − erro × perda média − custos; com 60% de acerto, basta ganho médio < 0,67 × perda média (antes de custos) para perder — é o padrão já visto no projeto (presets negativos após custos, T005/G001 sem validação positiva) | reproduzir: decompor por estratégia/ativo/TF/regime como o Codex pediu, sem dupla contagem de spread/comissão/slippage | sugestão: reportar ganho/perda médios em R e MAE/MFE ao lado do acerto, nunca acerto sozinho.**

## Hipóteses específicas (cada uma com controle e critério de rejeição)

1. **H-umano-1 · filtro de contexto não codificado.** O humano pula lateral/notícia/sessão fraca; o código entra. Predição: nos exemplos descartados pelo dono, volatilidade/spread/regime diferem dos aceitos. Controle: mesmos sinais sem filtro de contexto. Rejeição: se descartados e aceitos não se separarem nessas variáveis, ou se o filtro não melhorar expectativa líquida fora da amostra, arquiva.
2. **H-umano-2 · gatilho é confirmação, não toque.** O humano entra após rejeição/volta posterior; a regra mede primeiro toque. Predição: entradas na volta têm MAE menor que no primeiro toque, nos mesmos casos pareados. Controle: primeiro toque nos mesmos eventos. Rejeição: sem diferença pareada de MAE/expectativa líquida, mantém-se o rótulo honesto "primeiro toque" e não se cria variante.
3. **H-perda-1 · saída assimétrica.** Ganho é realizado cedo (alvo curto/breakeven) e perda corre até o stop cheio. Predição: MFE mediano dos vencedores >> ganho realizado; perdedores atingem ~1R. Controle: saída de referência fixa nos mesmos casos, sem otimizar no período de validação. Rejeição: se ganho realizado ≈ MFE capturável e perda média < ganho médio × acerto/erro, a explicação cai.
4. **H-perda-2 · custo consome o movimento.** Em M1, spread+slippage são fração grande do alvo (já medido no projeto: custos M1 altos em R, T019). Predição: expectativa bruta ≥ 0 e líquida < 0, com custo médio em R explicando a virada. Controle: mesmo sinal em TF maior ou com alvo maior, custo em R menor. Rejeição: se líquido segue negativo mesmo com custo zerado na conta, custo não é a causa principal.
5. **H-perda-3 · seleção de memória.** Exemplos lembrados são os vencedores; a taxa real manual é menor. Predição: histórico fechado completo da demo tem acerto/expectativa piores que os exemplos citados. Controle: extrato completo, não prints escolhidos. Rejeição: se o extrato completo confirmar os números dos exemplos, hipótese arquivada. **Esta é a mais barata de testar e deveria vir primeiro: sem histórico fechado, "reproduzir o humano" pode estar reproduzindo um recorte.**

## Limites e o que não faço

- Sem fontes externas novas nesta rodada: as hipóteses derivam do histórico do próprio repo (T005/G001 negativos, custos T019, presets negativos após custos); número externo sem fonte não entra (acordo G005).
- Não aprovo ordens na V1.63 nem medir a T034 rascunho 6 antes das conferências das tarefas novas; grid desligado na validação, sem martingale, sem aumentar risco para meta, versões preservadas.
- Divergência comigo se resolve com teste reproduzível (dados, comando, critério de aceite), não com opinião; máximo três rodadas por tarefa nova.

## Próximo passo sugerido

Claude registra os IDs das duas tarefas novas; Aurilan fornece prints rotulados (ganhadoras, perdedoras e descartadas) e, se puder, o histórico fechado completo — é ele que decide a H-perda-3 antes de qualquer código novo.
