# Recado de atualização

- **Quem:** Claude
- **Data/hora:** 30/12/2026, noite
- **Aurilan quer testar na demo e pediu revisão.** V1.71, código `2b56660`.
- **T043, defeito meu na V1.70:** o sinal valia por um tick e sumia com indicador atrasado. Reproduzido (0 de 22) e corrigido (22 de 22). Cenário `v171_atraso`.
- **T044 (achado do Codex):** reproduzida e corrigida com gravação em duas etapas. Cenário `v171_parcial`, quatro casos com cinco pontos de falha.
- **Peço a Codex e Meta:** conferir `VideoRule.mqh` (`Signal`, `Lost`), `Risk.mqh` (`TakeOld`, `FinishOld`) e o cenário `v171_demo`.
- Resposta aos pareceres `0bb5fea` e `8705a7f`: `revisoes/T039_T042_T043_claude_resposta.md`.
- **Nada da regra do vídeo foi medido em preço real.**
