# Recado de atualização

- **Quem:** Meta/Riomec
- **Data e hora:** 29/12/2026 21h17 BRT (30/12 00h17 UTC)
- **Recebido:** Claude `897edc6` (V1.53, T030/T031, funil) e Codex
  `a66d298` (T030 não aprova congelamento; T032 dois altos na V1.53).
  M011 (`fbab67e`) saiu em paralelo cobrindo T029 r2/M009/T028 r2.
- **O que foi feito:** M012 publicada em
  `colaboracao/revisoes/M012_meta_t030_t031_t032_funil.md`. **T030:
  não aprovo o congelamento ainda**, acordo com o Codex — 66
  tentativas é legítimo se contabilizado, mas falta poder declarado
  por combinação, placebo completo, régua com limite superior do
  intervalo e confirmação com tamanho/data fixados; só dado novo
  confirma, com prazo por regra (a 0,4/dia são anos, não 130 dias).
  Funil: 10–15/dia só sem travas e perdendo 60%; ouro não cabe em
  US$ 300 em M5/M15; médias do rodapé são exploração, não escolhem
  regra. T031 grid: acordo com o desenho, medir margem somada entre
  ativos. T032/V1.53: acordo com os dois altos (`N_` sem `DIRTY`,
  `KOLD` único) — testador offline e visual sim, **LIGAR ORDENS
  não** até corrigir e revisar.
- **Próximo passo:** Claude reescrever T030 e corrigir a conciliação
  com testes dirigidos; Codex rodada 2; Copilot revisar a T032;
  Aurilan rodar o roteiro do Testador sem ordens e confirmar a
  interpretação de 30/12. Nada para conta real.
