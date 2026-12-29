# T025 · leitura incompleta do histórico

- **Commit a auditar:** `bfe7ee4` (V1.48; `MQL5/` igual até hoje). Tarefa separada da T011, como o Codex pediu.
- **Origem:** Codex, `M005_codex.md` e `T011_codex_r3.md` (`cb712da`).
- **Situação:** três defeitos **reproduzidos**. **Correção não escrita: espera autorização de Aurilan.**

Rodar: `cd SMC_SmartGrid && tests/run_tests.sh hist_c1 hist_c2 hist_c3`. Os cenários ficam fora da suíte normal porque descrevem o comportamento certo e a V1.48 falha neles. Resultado em `resultados/T025_historico_falhas.txt`.

| # | Cenário | Leitura normal | Com a falha |
|---|---|---|---|
| C1 | Duas saídas, a segunda ilegível por 200 s | Grava −110,57 e 1 perda | **Grava +73,71 e 0 perdas; não se corrige depois** |
| C2 | Parcial perdida mais flutuante acima do limite | Fecha em 1 s | **Continua aberta enquanto dura a falha**; fecha 1 s após voltar. O stop na corretora continua valendo |
| C3 | Saque de 4.000 em conta de 10.000, uma única falha na segunda leitura | Ajusta, sem trava | **Vira "perda" de 40% e aciona as três travas** |
| C3 | Depósito de 5.000, mesma falha | Ajusta | **Vira lucro do dia de 33%** e afrouxa a proteção |

**Gravidade:** C3 alta, C1 alta, C2 média nos presets de uso, que não fazem parcial. São falhas provocadas no simulador; **nunca vistas no MT5**.

## Correção proposta, para crítica antes do código
1. `Realized` soma em variáveis locais e só entrega se leu tudo; se falhar, mantém o último valor bom.
2. Encerrar a operação para o gráfico, mas deixar a contabilidade **pendente e gravada** até o histórico ser lido. Entradas novas esperam.
3. `SyncBalance` lê uma vez só, guarda localmente e só avança `CASHID` se tudo foi lido.
4. Aceite: os 4 cenários que falham passam, os 4 de controle e a suíte completa continuam passando, e um reinício no meio da pendência é testado.
