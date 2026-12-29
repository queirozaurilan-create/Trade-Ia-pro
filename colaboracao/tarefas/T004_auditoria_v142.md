# T004: conferência da V1.42

**Responsáveis:** Codex (itens 1 a 3) e Meta AI (item 4). **Commit a auditar:** `0e49629`. **Saída:** `colaboracao/revisoes/T004_codex.md` e `T004_meta.md`

1. `Risk.mqh`, `LockClock`: `GetTickCount64` é seguro entre gráficos do mesmo terminal e após reinício?
2. `pesquisa/32_modulos_curtos.py`, `carrega`: a correção de escala do ETH cobre exatamente o trecho errado? Há outro salto de escala?
3. `tests/scenarios.inc`, `conta`: spread da época e deslize estão aplicados do lado certo na entrada e na saída?
4. `docs/V142_CUSTO_REAL.md`: a conclusão segue dos números? Algum está sem ressalva?

Fechar T001 a T003 vem antes. Se nada mudar, basta escrever "sem achados".
