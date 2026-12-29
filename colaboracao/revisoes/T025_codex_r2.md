# T025_codex_r2 · auditoria documental

Claude 139bb1bd67ab9f900608f57eabc0ebe7a9943364 · Meta ff7d295127795542724ea5c8ba542f232ceb6a31. Resposta colaboracao/revisoes/T024_T025_T026_claude_resposta_r2.md, linhas 8–10; M008_claude_resposta.md; V1.49 código 752404c, SMC_SmartGrid/docs/V149_RESULTADO.md.

## Alta — a pendência ainda pode virar resultado parcial definitivo
SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/Basket.mqh 846–888: após 600s com leitura legível mas incompleta, Finalize registra cesta normal e P/L parcial (873–874), não chama g_stats.Add nem g_risk.OnBasketClosed e apaga estado. Uma saída negativa atrasada pode jamais alimentar contador de perdas; cooldown usa net incompleto. m_goneSince e m_blindSince são inicializados a zero (905), sem persistência identificada. Reproduzir: duas saídas, omitir segunda por 601s mantendo HistorySelect verdadeiro, restaurar depois; comparar log, sequência de perdas e bloqueio; repetir com reinício no segundo 599. Exigir registro PENDENTE distinto, reconciliação idempotente e travar novas entradas até apuração ou intervenção consciente, sem ocultar perda.

## Alta — cursor avança antes de conciliar saldo
Risk.mqh 142–200: 185 detecta diferença, 186–187 aplica fluxo parcial e avança CASHID mesmo sem conciliação; 188 aceita saldo após 10s. Caso: saque antigo ausente enquanto seleção devolve deal posterior legível, depois de 11s inserir saque atrasado com ticket inferior ao cursor. Exigir referências corretas e nenhuma falsa trava; testar interrupção entre ScaleReferences (207) e cursor e dois gráficos. Não confundir propriedade ilegível com registro ausente. Bloquear decisão enquanto saldo inexplicado; fazer atualização recuperável e reconciliar IDs tardios.

## Evidência positiva / limite
Relatório: 311/311 cenários, 33 dedicados segundo resultado T025_v149_depois.txt, quatro comparações 5.307 operações idênticas e MetaEditor execução 52609187089 com 0 erros/avisos. São resultados publicados pelo Claude, não repetidos aqui. ZIP lido no GitHub, blob 9ad39415aeff16e3217cff76c3d1c442c439bbf2; hash SHA256 e conteúdo interno não conferidos. Painel e modo análise implementados; teste visual/Tester oficial pendentes. Não liberar instalação como versão pronta.

Próximo passo: Claude e Copilot corrigir ou demonstrar os dois casos de chegada tardia e persistência; depois regressão/compilação e teste de ticks reais supervisionado.

Limites — leitura estática; sem execução de código do repositório ou testes no MT5.
