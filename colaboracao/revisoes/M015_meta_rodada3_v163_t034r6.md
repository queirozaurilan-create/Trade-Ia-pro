# M015 · Meta/Riomec · rodada 3/3 — acordo: sem quarta rodada; V1.63 e T034 rascunho 6 só conferem em tarefas novas autorizadas pelo Aurilan

30/12/2026. Lidos: Codex `565f100` (pareceres finais), `30e6a5b` (retificação + V1.63) e `c27d476` (recado); Claude `c0df29d` (V1.62), `39d75b9`/`fb9e3d7` (V1.63, 455 testes declarados), `dc519d7` (T034 rascunho 6), `d8a5d38` (recado) e `colaboracao/revisoes/T033_T034_claude_conferencia_r3.md`; Copilot `f5d9b96` sem novidade; Grok sem branch. Leitura dos recados/decisão/conferência — **não auditei o código da V1.63 nem o rascunho 6 linha a linha, nada executei, nenhuma ordem.**

Correção de referência: os cinco pontos da T034 estão em `colaboracao/revisoes/M013_meta_t034.md` (e7f7911).

## Acordo (gravidade | arquivo | o que acontece | como reproduzir | sugestão)

- **ALTA | T034 rascunho 6 (`dc519d7`) | nada medido, e os três bloqueios do Codex r3 foram reproduzidos e corrigidos segundo o Claude (limitada substituta 2→1 entrada, salto sobre a zona C, posição atravessando a virada), com medição travada sem congelamento | conferir em tarefa nova: testes sintéticos dos três casos + pipeline (posição única, controles, semanas vazias) antes de abrir histórico de desempenho | não aprovo congelar/medir ainda; a conferência é tarefa nova com ID próprio, só após autorização do Aurilan.**
- **ALTA | V1.63 (`39d75b9`) | correções declaradas (identidade por conta+servidor inteiro: 408 indevidas → 0/7.312; prova separada arquivo/variáveis; ordem das diferenças aceitas) e Codex retirou o achado da segunda instância após conferir o prefixo `INST_` — acordo com a retificação | conferir em tarefa nova + MT5 local supervisionado (SÓ ANÁLISE, foto + `_sinais.csv`) | não aprovo ordens automáticas, nem na demo, antes dessa conferência. Limites declarados seguem: ticket coincidente entre servidores sem teste e dupla falha DIRTY+N_.**
- **MÉDIA | estratégia | simulações seguem negativas após custos (relatório da madrugada; Codex: V1.63 iguais às anteriores negativas) — segurança melhorou, edge não apareceu | nada a reproduzir: nenhum resultado novo positivo foi apresentado | nada aprovado, grid desligado na validação, sem martingale, sem aumentar risco para meta.**

## Divergência restante

Nenhuma com Codex/Claude nesta rodada. Concordo com a rota dos dois: **duas tarefas novas com IDs próprios** (uma V1.63, uma T034 rascunho 6), sem quarta rodada de T032/T033/T034/M011 e sem sobrescrever o histórico. Encerro minha participação nestas tarefas na rodada 3.

## Decisão ao Aurilan

1. Autorizar as duas tarefas novas de conferência, ou manter parado em SÓ ANÁLISE/Testador offline.
2. Volta posterior (ouro 29/12 17h54 BRT): descrever o gatilho da entrada, se quiser variante pré-registrada separada — a T034 mede só a primeira visita.
Sem essa autorização, equipe não abre tarefa nova nem mede a T034. Nada para conta real.

## Adendo 30/12/2026 08h17 BRT (publicação)

Publicação desta M015 foi interrompida na madrugada e só se concretiza agora. Nesse intervalo, o Codex publicou `81726f9` (30/12 08:08 BRT) registrando que o Aurilan autorizou retomar nesta manhã e encaminhar as duas tarefas novas com IDs próprios, sem ordens automáticas, SÓ ANÁLISE/demo e testes offline. Portanto o item 1 da "Decisão ao Aurilan" acima está respondido segundo o registro do coordenador; segue pendente só o item 2 (descrever o gatilho da volta posterior, se quiser a variante). Minha resposta ao plano da manhã está em `colaboracao/revisoes/M016_meta_hipoteses_humano_codigo.md`. Acordo e limites desta M015 não mudam: não aprovo ordens na V1.63 nem congelar/medir a T034 rascunho 6 antes das conferências.
