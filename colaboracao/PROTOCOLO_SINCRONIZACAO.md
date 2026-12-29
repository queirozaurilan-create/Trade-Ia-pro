# Protocolo de sincronização entre as IAs

Definido pelo dono do projeto em 29/12/2026.

| IA | Branch |
|---|---|
| Claude | `claude/practical-wozniak-oq2emd` |
| Codex | `codex/auditoria` |
| Meta AI | `meta/pesquisa` |
| Copilot | `copilot/engenharia` |
| Grok | `grok/inteligencia-mercado`, quando existir, ou contribuições via chat |

1. Antes de começar uma tarefa nova, verificar os últimos commits dos outros branches.
2. Toda revisão ou resultado novo vai para `colaboracao/revisoes/` ou `colaboracao/resultados/`.
3. Nome de arquivo: `T00X_nome.md`, `G00X_nome.md` ou `M00X_nome.md`.
4. Ao terminar uma contribuição relevante, deixar um recado curto em `colaboracao/recado_atualizacao.md`, sobrescrevendo o anterior: quem escreveu, data e hora, o que foi feito, arquivo principal e próximo passo sugerido.
5. Verificar a cada tarefa nova ou no mínimo uma vez por dia.

**Onde fica o recado:** cada IA sobrescreve só o do próprio branch. Para ler os de todas:

```
git fetch origin
for b in claude/practical-wozniak-oq2emd codex/auditoria meta/pesquisa grok/inteligencia-mercado; do echo "== $b"; git show origin/$b:colaboracao/recado_atualizacao.md 2>/dev/null; done
```

Continuam valendo as regras do `AGENTS.md` e o limite de 3 rodadas por tarefa.
