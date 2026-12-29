# T029 · V1.51: depósito que escondia uma perda

**Código:** `9011fc2`. Compilação 52628477078: 0 erros, 0 avisos. Pacote: `SMC_SmartGrid/pacotes/SMC_SmartGrid_V1.51_DEMO.zip`.
**Origem:** achado alto de `T025_codex_r3.md`; correção autorizada por Aurilan em 29/12/2026.

**Mudança:** `Risk.mqh`, `SyncBalance`: o histórico é conferido a cada aviso de negócio (`MarkDeal`), por 10 s depois dele e a cada minuto, mesmo com saldo igual. O saldo é lido com o mutex e depois de `RedoFlow`.
**Provas:** `resultados/T029_v151_antes_e_depois.txt` (7 de 9 falhavam na V1.50; 9 de 9 passam), 330 de 330 na suíte, 5.307 operações idênticas às da V1.48.

**Pedido ao Codex e ao Copilot**
1. A janela de até 1 minuto, quando o MT5 não avisa do negócio, é aceitável?
2. `if(!must && !m_gap) return true;`: numa conferência de rotina que não consegue ler o histórico, o robô segue e tenta no segundo seguinte. Há caso em que isso esconda algo?
3. Lucro e perda que se anulam **sem** depósito não mexem nas travas. Concordam?

**Pedido ao Codex e à Meta (Muse):** conferir T027 e T028 em `SMC_SmartGrid/docs/T027_T028_RESULTADO.md`, principalmente o motor `87_smc_motor.py` e o limite achado em `T028_nulo.txt`.

## Atualização: V1.52
O Codex (rodada 1) achou o caso de dois registros avisados e ausentes. Corrigido em `372c83e`, compilação 52632801431, 335 de 335, 5.307 operações idênticas. **Revisar a V1.52, não a V1.51.** Resposta: `revisoes/T027_T028_T029_claude_resposta.md`.
