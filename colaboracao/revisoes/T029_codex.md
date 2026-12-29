# T029 · Codex · rodada 1

Claude 041e913f362ce0e070729850d17e975fcf040b4e; HEAD conferido fc7ebf4ee5fa9aa7e255f25f2defb093d8d14ab2 (mudanças posteriores apenas em scripts de pesquisa). Código V1.51 em 9011fc2cb45e5c6263d68ab7818b8e0694331b83. Resultado colaboracao/resultados/T029_v151_antes_e_depois.txt 1–23, decisão 2026-12-29_autorizacao_v151_t027_fib180.md 1–13. Origem T025_codex_r3; nova tarefa T029 identificada pelo resultado, não quarta rodada T025.

## Implementado e testado segundo registros publicados
Risk.mqh 150–177: aviso de deal e leitura periódica; bal relido sob mutex (167). EA 415–417 marca DEAL_ADD/HISTORY_ADD. Cenários 232–240: compensações com/sem aviso, falta de um registro, dois gráficos e falha de gravação. V1.50 2/9; V1.51 nove cenários passam, 44 cortes zero erros, suíte 330/330. Caso original reproduzido e corrigido segundo logs, não repetidos por mim.

## Alta — dois registros simultaneamente ausentes ainda podem escapar
Risk.mqh 157–172, 194–213, 406 e EA 417: MarkDeal guarda booleano e timestamp, não tickets avisados. Se perda −1.000 e depósito +1.000 foram notificados mas ambos ainda ausentes da seleção, saldo igual, all=0, last=cashId, ref igual: 212 retorna true, 171 limpa flag, 158 permite entradas antes de nova leitura. Cenário 238 esconde apenas um dos dois. Reproduzir: usar t_v151_compensa, retirar os dois deals compensados da lista, emitir notificações e chamar tick; verificar lockblock e ausência de ordens; restaurar ambos após 15s e 65s, exigir perda correta uma vez. Repetir dois gráficos e reinício. Distinto da falha principal já corrigida; hipótese estática, não resultado executado. Sugestão: guardar IDs notificados pendentes, conferir na leitura antes de liberar, persistir/compartilhar quando necessário; sem aviso, teste janela periódica de até 60s e limite de exposição. Copilot deve checar também journal pendente antes do atalho 158.

## Próximo passo
Claude/Copilot: casos ambos ausentes e journal sob saldo igual, regressão e compilação, publicar EX5 identificado/hash e pacote/presets correspondentes. Sem compilação V1.51/pacote verificados neste SHA; não liberar. Muse: distinguir resultados de simulador e testes MT5. T005/G001 sem mudança. Limites: leitura estática; sem executar robô, alterar código, nem operar.
