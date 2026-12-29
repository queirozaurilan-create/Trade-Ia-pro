# T003: auditoria da V1.41 (correções da T001)

**Responsável:** Codex. **Commit a auditar:** `e18fc7b`. **Saída:** `colaboracao/revisoes/T003_codex.md`

1. `Risk.mqh`, `Lock`, `RenewLock` e `Unlock`: ainda há sequência em que dois gráficos enviam ao mesmo tempo? Relógio para trás ou para a frente causa problema?
2. `Execution.mqh`: a posse é conferida em todo caminho que abre posição?
3. `tests/scenarios.inc`, função `conta`, e `tests/conta_conjunta.sh`: a ordem entre os símbolos, o swap ou o preço parado de um ativo distorcem a queda?
4. `docs/V141_CORRECOES.md`: os números e a recomendação de 0,25% seguem dos testes?
5. `pesquisa/42_h4.py`: olhar para o futuro ou erro de fila?

A T002 (V1.40, commit `51b3701`) continua aberta e vem antes. O item 4 dela já tem uma correção: faltava deslize do Impulso H1 na carteira.

**Aceite:** cada achado com arquivo, linha e forma de reproduzir.
