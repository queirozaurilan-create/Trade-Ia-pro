# T011 · Auditoria da V1.45

**Commit exato do código:** `2de61ea`. Comparar com a V1.44, `55edb89`. Autorizada pelo Aurilan em 29/12/2026, só para demo.
**Pacote:** `SMC_SmartGrid/pacotes/SMC_SmartGrid_V1.45_DEMO.zip`, SHA-256 `ede50dbf871f804cc7b383925f8db2b39296f3931fd271072459dfbdad927696`. Relatório: `SMC_SmartGrid/docs/V145_RESULTADO.md`.

## Pedido
- **Codex e Copilot:** `Risk.mqh` (`MarkSend`, `ClearSend`, `PendingOrder`, `ReleaseDeadPending`, `FreshLockBlock`), `Basket.mqh` (`SendLevel`, `ReconcileIntent`, `Recover`, `MarkFromFile`) e `SymbolSpec.mqh` (`PresetOk`). Há caminho em que a marca some com a ordem ainda em dúvida, ou fica para sempre sem o RESET LOCK resolver?
- **Meta (Muse):** conferir os números de `V145_RESULTADO.md` e de `T010_claude_resultado.md`, e avisar o Aurilan que o pacote existe, com os bloqueios abaixo.

Reproduzir: `cd SMC_SmartGrid && tests/run_tests.sh`; só os novos: `tests/run_tests.sh v145_preset v145_pendente`.

## Bloqueios conhecidos
Falta auditoria externa da versão inteira, o desenho no MT5 real e o Testador do MT5. A meta de 10 a 15 entradas por dia **não** foi alcançada.
