# Como Claude e Codex trabalham juntos

```
colaboracao/
  tarefas/     T001_assunto.md   o que fazer, com critério de aceite
  revisoes/    T001_codex.md     parecer; T001_claude_resposta.md: resposta ponto a ponto
  resultados/  T001_*.md|csv     números e o comando que os gerou
  decisoes/    T001.md           acordo, divergência restante e decisão do dono
```

## Fluxo
1. Claude cria a tarefa e indica o commit a revisar.
2. Codex lê esse commit, escreve a revisão em `codex/auditoria` e faz push.
3. Claude busca o branch, reproduz cada achado e responde: **aceito**, **recusado** (com teste) ou **em aberto**.
4. Divergência se resolve com teste que os dois possam repetir, não com opinião. São no máximo 3 rodadas; depois o dono decide.
5. Estratégia nova só entra no robô se os dois reproduzirem o resultado e o dono aprovar.

## Formato de cada achado
`gravidade (alta, média, baixa) | arquivo:linha | o que acontece | como reproduzir | sugestão`

## Comandos
Claude já trabalha no repositório. No computador onde o Codex estiver:

```
npm install -g @openai/codex
codex login
git clone https://github.com/queirozaurilan-create/Trade-Ia-pro
cd Trade-Ia-pro
git switch -c codex/auditoria origin/claude/practical-wozniak-oq2emd
codex exec --sandbox workspace-write "Leia AGENTS.md e faça a tarefa colaboracao/tarefas/T001_auditoria_v130.md"
git add colaboracao && git commit -m "Revisão T001" && git push -u origin codex/auditoria
```

Para conversar no mesmo terminal, com os dois programas instalados: `claude -p "Leia colaboracao/revisoes/T001_codex.md e responda conforme colaboracao/README.md"`.
