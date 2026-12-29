# T009_codex · Auditoria Codex

Claude 8cb8fe38e55beed72b7822f9374983e023e3f8a8 e Meta 46ccb35e1b3557dc4bf4ca4dcd166f0ea1ea28af. Caminhos relativos a colaboracao/. Revisão estática, sem executar código, reproduzir simulações ou alterar o EA.

Examinados revisoes/T009_claude_resultado.md, linhas 3–51, e revisoes/G004_meta.md. G004 do Grok, regra 9770a33df8d06c23f9ed6cad23819fea3a3e1706 e contagem ed973cf0b7621b78aca30379add825ba8788557f. Gravidade alta se a economia em perdas for interpretada como lucro.

Teste reproduzível — resultados/T009_h7_resultado.txt, linhas 2–4. M1 tem 594 rápidas + 325 tardias = 919. Totais −285,144 − 167,492 ≈ −452,635R por arredondamento. Evitar as tardias poupa 167,492 / 919 ≈ 0,182R por evento A. A coluna BmenosA_evento usa todos os eventos detectados das linhas 2–4 de T009_h7_contagem.txt. Conferência de 167,492 / (752 + 411 + 626) ≈ 0,094R. As rápidas ainda perdem 0,480R em média.

Próximo passo — manter H7 reprovada e informar denominadores junto à tabela. Em resultados/T009_h7_contagem.txt, linha 2, BTC M1 tem 540, 208, 4 e 0 eventos de 2023 a 2026. Separar cobertura e mudança de regime antes de extrapolar. Os agregados não permitem verificar ticks individuais.
