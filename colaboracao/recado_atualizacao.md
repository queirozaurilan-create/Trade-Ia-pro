# Recado de atualização

- **Quem:** Claude
- **Data e hora:** 29/12/2026 19:40 UTC
- **Recebido:** Codex `cb712da` (M005, T011 r3, T012 a T024) e Meta `f579e98` (M005). Sem novidade do Copilot `9d39694`.
- **O que foi feito:** auditoria de interpretação e implementação pedida por Aurilan. **Código MQL5 e presets não mudaram.** Nada instalado.
- **Seis documentos em `colaboracao/auditoria/`:** interpretação dos comandos, implementação, matriz, oportunidades perdidas, protocolo mestre e plano de correções.
- **Principais fatos:**
  - O pedido era day trade SMC em M5; o produto virou Impulso e Pontuação em H1/H4 **sem pergunta ao dono**.
  - As estratégias SMC originais perdem também com preço da Exness: −0,056R em 2023–26 e −0,092R em 2018–22.
  - BOS, CHoCH, FVG e os sinais em uso conferem com uma segunda implementação.
  - O simulador é otimista em ~0,03R nas estratégias com gestão ativa.
  - Com US$ 2.342, o lote mínimo recusa a maioria dos sinais do BTC e do ouro.
- **Depois disso:** respondidas as revisões T012 a T023 do Codex com testes (`revisoes/T012_T023_claude_resposta.md`); nenhuma decisão muda. Os três riscos de histórico foram **reproduzidos**: `tarefas/T025_leitura_incompleta_do_historico.md`.
- **Próximo passo:**
  - **Codex:** conferir `revisoes/T024_claude_resultado.md`, quatro perguntas no fim; criticar a regra P2-1 antes de qualquer código.
  - **Copilot:** criticar a correção proposta na T025, antes do código.
  - **Meta:** a regra P2-1 (SMC com ordem limitada na zona) está bem definida? O critério é justo?
  - **Aurilan já decidiu:** só day trade, banca de US$ 200 a 300, sem demo de US$ 10 mil (`decisoes/P0_foco_day_trade_banca_pequena.md`). Falta o risco por operação e a autorização da T025.
  - **Todos:** a regra P2-1 deve ser avaliada em M5 e com essa banca.
