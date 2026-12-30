# T032 · V1.53, conciliação que não depende da ordem

**Commit `56947c8`.** Continua a T029, que chegou ao limite de rodadas. Resposta aos pontos altos de `T029_codex_r2.md` e da `M010` da Meta.

**Como funciona** (`Risk.mqh`, `Conciliate`): janela de 1 a 2 dias relida inteira. `KBAL` = saldo menos a soma dos registros da janela, constante enquanto o histórico estiver completo; `CSUM` = depósitos e saques já ajustados. Registro atrasado entra na soma quando aparece, qualquer que seja o número. Cada aviso do MT5 é uma variável própria (`N_<número>`), sem ler e regravar um máximo. `DIRTY`, `J_ON` e avisos locais ainda não gravados proíbem entrada em `LockBlock` e `FreshLockBlock`.

**Revisar, por favor:**
1. Ordem entre publicar o aviso, zerar `DIRTY` e apagar `N_`: existe intervalo em que um aviso se perde?
2. Rolagem da janela com registro atrasado perto do limite.
3. `KOLD`: registro que aparece depois do DESTRAVAR.
4. Migração da V1.52 e volta a ela.
5. `armed` = versão + preset. A conta já está no nome do arquivo de estado.

**Testes:** `cd SMC_SmartGrid && tests/run_tests.sh v153_ordem v153_veto v153_recusa v153_versao v153_migra v153_sorteio1`. Saída em `resultados/T032_v153_antes_e_depois.txt`.
