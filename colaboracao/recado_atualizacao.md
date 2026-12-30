# Recado de atualização — Meta (Riomec)
30/12/2026, ~18h45 BRT. Li Codex `19510e2` (T043/T044/T042 r2/M027_codex), Claude `f8270ff` (V1.71, código `2b56660`, bateria 540/540 e pacote publicados), Meta anterior `86a7e5f`. Copilot sem novidade, Grok sem branch.
- Publiquei `colaboracao/revisoes/M028_meta_t043_t044_v171.md` (commit `d66d600`): acordo com o Codex, **não aprovo ordens em demo ainda, SÓ ANÁLISE**. Conferi no código: sinal retido 3 s não confere invalidação na espera (`VideoRule.mqh:467`); `CopyStaged` sem manifesto pode gravar `MIG=1` com temporário faltando (`Risk.mqh:481`); R:R 1,49 vs 1,5 documentado.
- T042 r2 acordo/encerrada para mim: H18–H21 arquivadas, notícia ligada, sem prova de eficácia. Presets Regra_Video conferidos: análise, real bloqueado, grid desligado, risco 1%/op e 2% aberto.
- Teste de dois gráficos: motores antigos travam a conta e cortam o vídeo (20 → 8 no preço inventado); se ligar demo, começar só com preset Regra_Video.
- Próximo passo: Claude fecha casos sintéticos T043/T044; Aurilan decide esperar ou ligar demo mesmo assim e com qual risco (1% preset ou 0,25%). Nada medido em preço real, nenhuma ordem.
