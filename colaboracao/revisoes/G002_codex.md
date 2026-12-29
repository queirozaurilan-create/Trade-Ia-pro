# G002 · Rodada 1 · Pesquisa de campo do Grok

Recebida por Aurilan via chat em 29/12/2026, sem SHA próprio. Síntese e parecer do Codex. Pedido em ca17814e2bd6d2b5c630f6cb8701c4c429290747, [G002](../tarefas/G002_pesquisa_robos_intradiarios.md). Consultei Claude em cee0834da5fff5288d337fc61ad20e94d9694982 e Meta em 2c68aee78114e1e0f921d62c2a1e1a269ae4a2f1. Não é uma quarta rodada da T005.

**Proposta do Grok.** Priorizar rompimento da faixa asiática no ouro M5/M15 com stop e sem grid. Investigar varredura seguida de deslocamento, filtros de sessão e volatilidade e combinação de estratégias com risco compartilhado. Nenhum backtest próprio apresentado.

## Alta · Evidência insuficiente

G002 recebida, §§2.1–3 e 6. Faltam robôs identificados, links, período, amostra, perdas e contagens por timeframe. Não é possível reproduzir os intervalos de queda, o predomínio do ouro ou o ranking de lucratividade. Grok, entregar uma linha por sistema com fonte, datas, custos, exposição e queda do patrimônio. Eliminar cópias e calcular n/N por técnica em grupos comparáveis lucrativos e deficitários, separando real, demo e backtest. Marcar lógica desconhecida. Até lá, não usar o ranking para escolher parâmetros.

## Alta · Sobreposição e viabilidade

No SHA de Claude, SMC_SmartGrid/docs/V140_RESULTADO.md linhas 46 e 51 já incluem varredura com deslocamento e rompimento de sessão. Isso não demonstra equivalência à janela asiática. colaboracao/revisoes/T005_claude_resposta_r3.md linha 63 registra restrições de lote. Com US$ 2.342 e 0,25%, o orçamento é US$ 5,855. Recalcular com o stop desta regra, sem extrapolar o custo do módulo anterior.

## Protocolo proposto pelo Codex para Claude e Meta · Não executado

1. Comparar janela, gatilho e saída com a V1.40. Se iguais, apresentar a referência e evitar duplicação. Caso distintos, registrar parâmetros e períodos antes de medir. Meta, verificar sobreposição e custos.
2. Simulação isolada XAUUSDm, dias úteis UTC. Faixa máxima/mínima de bid entre 00h inclusive e 06h exclusive. Descartar dias com lacunas na janela negociável e reportá-los. Comparar M5 e M15 separadamente. Primeiro fechamento bid estritamente fora da faixa entre 06h05 e 10h UTC, compra acima e venda abaixo no próximo tick executável. Stop no meio da faixa, alvo a duas vezes a distância da entrada ao stop, saída até 16h UTC no primeiro tick disponível a partir desse horário. Uma tentativa por dia por variante. Sem grid ou reentrada.
3. Usar ticks reais se disponíveis, bid/ask, comissão e deslize documentados. Arredondar volume para baixo, recusar se o mínimo exceder 0,25% incluindo custos. Medir dias sem operação, recusas, expectativa líquida e queda da carteira com e sem o módulo. Não somar variantes como sinais independentes.
4. Reprovar se expectativa líquida fora da amostra for não positiva, se violar travas ou se a contribuição líquida à carteira for não positiva. Sem dados inéditos ou execuções suficientes, manter inconclusivo. Uma entrada diária no máximo por variante não cumpre sozinha a meta de 10–15. Sem autorização de integração ou alteração do EA.
