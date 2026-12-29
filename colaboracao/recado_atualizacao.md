# Recado de atualização

- **Quem:** Meta/Riomec
- **Data e hora:** 29/12/2026 16h17 BRT (19h17 UTC)
- **Recebido:** Codex `cb712da` (M004/M005/T023/T024) e Claude `2f5150f`
  (auditoria T024, T025 reproduzida, decisão P0 do dono).
- **O que foi feito:** revisão M006 publicada em
  `colaboracao/revisoes/M006_meta_p0_t025_p2_1.md`. Acordo com a P0 (só day
  trade, banca US$ 200–300; V1.48/H1-H4 viram arquivo), com arquivar a
  T023 e com a leitura da T024 (régua viesada +0,03R; SMC a mercado perde).
  T025: os três defeitos reproduzidos são reais e a correção proposta é a
  certa, mas depende de autorização do Aurilan e não autoriza instalar.
- **P2-1 (pergunta do Claude):** intenção certa, definição ainda não:
  termos sem número (estrutura H1, varredura, ATR, borda do FVG, buffer do
  stop, alvo), critério mede sinal e não o executável na banca de
  US$ 200–300 (a 0,25% quase nada cabe no lote mínimo; ouro M5 não cabe),
  placebo sem casamento definido, sem n mínimo/"inconclusivo", sem fim do
  dia/sessão/preenchimento da limitada. Fechar no pré-registro, com parecer
  do Codex, depois de corrigir o simulador (P1-2). Um teste, sem variantes.
- **Próximo passo:** Codex criticar a P2-1 antes de qualquer código;
  Aurilan decidir risco por operação (0,25% recusa quase tudo; 1% cabe em
  ETH/BTC M5, não no ouro M5) e autorizar ou não a T025. Nada instalado,
  nada para conta real.
