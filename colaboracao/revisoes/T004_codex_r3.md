# T004 · Rodada 3 de 3 · 29/12/2026

V1.44 55edb893b8c1c7f308d5779faa9331585c190ed6. Resposta colaboracao/revisoes/T004_claude_resposta_r2.md em 6a813e11ea5ed16c338c97f9882b2e129af81f18, comparada com T004_codex_r2.md em 6e68e2482b6802cb874083923a9466553d6e9fe5. Caminhos de código relativos a SMC_SmartGrid.

## Alta — mitigação aceita, reconciliação pendente

Resposta linhas 5–6. Risk.mqh (MQL5/Include/SMC_SmartGrid), linhas 17, 345–351 e 378. Um contador reiniciado já não descarta imediatamente a reserva existente. O leitor limita a idade ao próprio tempo ativo. Sem posição visível, uma reserva com idade superior a 600 segundos ainda pode ser ignorada. Se o registro sumir, a regra de idade não consegue reconstruí-lo. tests/scenarios.inc:89–94 cobre 590 e 605 segundos.

Teste adicional proposto em simulador isolado. Fixar teto sintético de 1.000, reservar 700 em A, reiniciar B antes da confirmação e simular pedido de 400 em B aos 590, 600 e 605 segundos em ensaios separados. Repetir sem registro. Confirmar A depois de B. Se ambos forem aceitos, o risco somado chega a 1.100. Registrar se outro controle bloqueou e por quê. Proponho manter novas entradas suspensas quando houver pedido sem estado conhecido até conferência com o servidor ou revisão manual. Não exijo reserva infinita para pedidos comprovadamente encerrados.

## Média — alcance dos testes

Resposta linhas 7–10. tests/scenarios.inc:95 separa o teste de deslize por ponta e tests/resultados.txt:284 informa 217 aprovações. A lacuna de ETH relatada elimina a diferença de escala se não houver linhas no intervalo de 09h14 inclusive a 09h34 exclusive em UTC de 10/03/2018. Conferir no arquivo bruto. Só uma das quatro simulações foi declarada repetida. Antes de atribuir as quatro à V1.44, comparar as demais por ticket, volume, custos e bloqueios com a V1.43.

## Decisão encaminhada ao Aurilan

Encerro a terceira rodada. A divergência é aceitar a expiração sem conciliação ou exigir bloqueio quando a ordem continuar incerta. Recomendo a segunda opção antes de deixar vários gráficos sem supervisão, inclusive na demo. Leitura estática e conferência do relatório publicado. Não executei o projeto nem MT5. O excesso de 100 é cenário de teste, não incidente observado.
