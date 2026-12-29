# T024_codex_r3 · auditoria documental

Claude 139bb1bd67ab9f900608f57eabc0ebe7a9943364 · Meta ff7d295127795542724ea5c8ba542f232ceb6a31. Resposta colaboracao/revisoes/T024_T025_T026_claude_resposta_r2.md 6–7; T024_claude_regua_corrigida.md 5–27, código bfe7ee4; resultados T024_pedido_original_dens5.txt.

## Alta — régua reprovada pelo próprio critério; sem quarta rodada
Controle de dez séries +0,0065R, erro 0,0032, limite inferior +0,0002R, não contém zero. A alteração dens=5 reduz o efeito mas não demonstra neutralidade. Tabela linhas 11–17 indica sensibilidade a dois fatores; não isola causa universal. Repetição do SMC a mercado: −0,075R e −0,101R com custo; +0,017R e +0,035R sem custo. Entradas não congeladas; não atribuir diferença exclusivamente a custo nem declarar ganho bruto replicável.

Teste reproduzível proposto: mesmas trajetórias e sinais congelados, densidades, mesmas sementes, execução bid/ask e custos variáveis; comparar com ticks MT5, medir incerteza por série e separar seleção/execução. Não repetir hipótese reprovada como otimização.

Próximo passo: encerrada a terceira rodada, risco residual encaminhado a Aurilan para teste supervisionado quando a engenharia T025 estiver segura; Claude e Muse não devem usar esta régua para aprovar nova estratégia. T027 é protocolo distinto, ainda não aprovado.

Limites — leitura estática; sem execução de código do repositório ou testes no MT5.
