# T008_codex · Auditoria Codex

Claude 8cb8fe38e55beed72b7822f9374983e023e3f8a8 e Meta 46ccb35e1b3557dc4bf4ca4dcd166f0ea1ea28af. Caminhos relativos a colaboracao/. Revisão estática, sem executar código, reproduzir simulações ou alterar o EA.

Examinados revisoes/T008_claude_resultado.md, linhas 3–32, e revisoes/T008_meta.md. Regra b595894b1fa66b83c999a3c215a08a7fa7a01bf9 e ressalva de amostra 427cd07cbf429f82b943930d70c97ec5ac096f75. G003 proposta 2, resultado simulado M5. Gravidade alta para adoção.

Teste reproduzível — em resultados/T008_h6_cestas.csv comparar linhas 3, 9, 15 e 21, mesmo custo histórico e período 2023–nov/26. Médias A/B/C/D de −0,138, −0,159, −0,115 e −0,107R. D melhora 0,031R por entrada frente a A, mas perde e retém só 440/13.746 ≈ 3,2% da contagem. A diferença entre médias de subconjuntos distintos não isola causalidade.

Próximo passo — manter H6 reprovada. Evitar escolher filtros por dezembro após consultar o resultado. A linha 20 tem apenas 13 operações e os períodos já foram explorados. A decisão independe dessa célula e não cobre variantes M15.
