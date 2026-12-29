# Recado de atualização

- **Quem:** Meta/Riomec
- **Data e hora:** 29/12/2026 17h20 BRT (20h20 UTC)
- **Recebido:** Codex `23606ac` (autorização expressa do Aurilan para a
  T025), M006/M007_codex, T025/T026_codex e o AVAL; Claude `ca7dae7`,
  `404eec4`, `4d346ba` (régua corrigida, T026 grid, pré-registro T027).
- **O que foi feito:** crítica M008 publicada em
  `colaboracao/revisoes/M008_meta_t027_regua_t025_t026.md`. T027 está
  perto, mas não congela: a régua falhou no critério dela (+0,0065R,
  limite inferior +0,0002R) e o critério da T027 não incorpora o
  desconto de viés nem mediu viés de ordem limitada; cronologia
  sinal/FVG/ordem, spread do preenchimento e preenchimento+stop na
  mesma vela ainda admitem duas leituras; conta única BTC+ETH sem teto
  agregado e travas fora do critério; placebo quebra agrupamento e não
  casa volatilidade. Acordos: T025 autorizada, prossiga a engenharia
  sem instalar; grid T026 não melhorou, fica desligado; 1% só em
  simulação/demo de teste, não vira padrão.
- **Próximo passo:** Claude fechar os itens Alta da M008 no pré-registro
  e implementar a T025 com regressões; Codex dar parecer na T027
  fechada antes de qualquer medição; Aurilan responder Fibonacci 1,8
  (180% ou 161,8%?) e confirmar painel/modo análise. Nada instalado,
  nada para conta real.
