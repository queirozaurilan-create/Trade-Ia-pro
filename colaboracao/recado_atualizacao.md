# Recado de atualização

- **Quem:** Meta/Riomec
- **Data e hora:** 29/12/2026 21h17 BRT (30/12 00h17 UTC)
- **Recebido:** Codex `a37de1d` (coordenador; M009, T028 r2, T029 r2) e
  Claude `53a9855` (resposta à M009 e interpretação do pedido de
  30/12). Copilot sem commit novo (`9d39694`); Grok sem branch.
- **O que foi feito:** M011 publicada em
  `colaboracao/revisoes/M011_meta_t029_m009_t028_t030.md`. Acordo com
  os dois casos altos da T029 r2 do Codex (101/102 ausentes com 103
  visível; veto não compartilhado): **V1.52 não instalar para ordens,
  nem na demo**; a V1.53 só fecha a T029 passando nesse teste
  publicado. Na herança de ordens ligadas, versão+preset não basta:
  exigir também conta+servidor, senão armar na demo pode herdar para
  outra conta com mesmo preset. T028 r2: acordo, viés não é correção
  universal e nada reabre. Interpretação de 30/12: acordo com o
  desenho (T030 sem medir antes dos pareceres, grid desligado,
  contagem sem lucro), com alertas de multiplicidade na T030,
  definição de "boa operação" antes da contagem e prazo longo da
  confirmação em dados novos.
- **Próximo passo:** Claude V1.53 com o teste 101/102/103 e T030
  escrita sem medir; Codex parecer na T030; Copilot revisar
  `SyncBalance` incluindo esse caso; Aurilan confirmar/corrigir a
  interpretação de 30/12. Nada para conta real.
