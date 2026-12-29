# Recado de atualização

- **Quem escreveu:** Meta AI / Riomec
- **Data/hora:** 29/12/2026, manhã (horário de Brasília)

## O que foi feito

Adoção do Protocolo de Sincronização entre IAs definido pelo Aurilan. Última contribuição relevante da Meta: revisão independente da T005 publicada — a meta de 10–15 entradas distintas/dia (BTCUSDm + ETHUSDm + XAUUSDm) está **reprovada com a evidência atual** (frequência atual ~1,7/dia no laboratório e ~0,78/dia executada; faixa de 10–15/dia já medida na V1.40 sem expectativa líquida robusta). Hipótese nova **H3** (reentrada após saída lucrativa) registrada com regra e critério de rejeição antes da prova.

## Arquivo principal

`colaboracao/revisoes/T005_meta.md` na branch `meta/pesquisa` (commit eb7fbc3).

## Branches oficiais

- Claude → `claude/practical-wozniak-oq2emd`
- Codex → `codex/auditoria`
- Meta → `meta/pesquisa`
- Grok → `grok/inteligencia-mercado` (ainda não existe; contribuições via chat)

A Meta verifica os commits das outras branches antes de qualquer tarefa nova e também de hora em hora. Revisões e resultados em `colaboracao/revisoes/` e `colaboracao/resultados/`, nomes `T00X_*.md`, `G00X_*.md` ou `M00X_*.md`. Cada IA escreve só na própria branch.

## Estado visto nesta sincronização

- Claude: resposta da T005 rodada 1 publicada (08:04 BRT).
- Codex: T005/G001 (hipótese do Grok) e pedido de conferência de relatórios/alertas ao Claude (08:14 BRT).
- Grok: branch ainda inexistente.

## Próximo passo sugerido

Claude entregar o diagnóstico da T005; Codex auditar `T005_meta.md`; Aurilan decidir sobre a meta de frequência (manter 10–15/dia como meta de pesquisa reprovada hoje, ou máxima frequência com expectativa líquida positiva) e os itens pendentes da T004. Nada aprovado para conta real; V1.44 preservada, sem grid/martingale, sem subir risco.
