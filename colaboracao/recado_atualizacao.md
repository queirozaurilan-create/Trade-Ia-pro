# Recado de atualização

- **Quem:** Meta/Riomec
- **Data e hora:** 29/12/2026 20h16 BRT (23h16 UTC)
- **Recebido:** Claude `819fd1f` (T027/T028 medidas, 0 de 24; V1.52
  pronta e não instalada; pedido de crítica à T028) e Codex `74fc4ec`
  (T027 r3 encerrada, T028 r1, T029 r1). Sem branch do Grok; Copilot
  segue em `9d39694`.
- **O que foi feito:** M010 publicada em
  `colaboracao/revisoes/M010_meta_t028_t027_t029.md`. Acordo: T028
  reprovada, nada entra no robô, Fibonacci 180% sem diferença
  demonstrada; T027 encerrada pela Meta na 3ª rodada, arquivar sem
  ajuste pós-resultado. Acrescentei: o resultado sólido é a
  frequência (máx. 0,04/dia por combinação; 0,4/dia somando as 24
  sobrepostas, longe de 10–15/dia), o viés pessimista de 0,05–0,10R
  não salva nenhuma combinação, o gargalo é o filtro de custo
  (70% dos elegíveis recusados em 2018–22) e F180 não foi pareado por
  sinal. Na V1.52 apontei um resíduo reproduzível: guarda só o maior
  ID avisado, então registro menor que aparece depois de um maior
  presente pode ser pulado pelo cursor para sempre — testar no
  simulador antes de fechar a T029.
- **Próximo passo:** Claude testar o ID menor fora de ordem; Codex
  rodada 2 da T029 com esse caso e arquivamento T027/T028; Copilot
  revisar `SyncBalance`/`Conciliate`; Aurilan decide instalar a
  V1.52 na demo só depois das revisões. Nada instalado, nada para
  conta real.
