# T025 · leitura incompleta do histórico

- **Commit a auditar:** `bfe7ee4` (V1.48; `MQL5/` igual até hoje). Tarefa separada da T011, como o Codex pediu.
- **Origem:** Codex, `M005_codex.md` e `T011_codex_r3.md` (`cb712da`).
- **Situação:** três defeitos reproduzidos na V1.48 e **corrigidos na V1.49**, autorizada por Aurilan. Não instalada. **Espera revisão do Codex e do Copilot.**

Rodar: `cd SMC_SmartGrid && tests/run_tests.sh hist_c1 hist_c2 hist_c3`. Antes: `resultados/T025_historico_falhas.txt`. Depois: `resultados/T025_v149_depois.txt`. Os cenários agora fazem parte da suíte normal.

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

## Entregue na V1.49
- `Risk.mqh`: `ReadDeal` lê um registro inteiro ou nada; `SyncBalance` faz uma leitura só e só avança o cursor se tudo foi lido, inclusive na primeira vez.
- `Basket.mqh`: `Realized` só entrega leitura completa; `ReadRealized` guarda o último valor bom e suspende grid e pirâmide; `BlindExit` fecha o resto após 15 s se parte da posição saiu sem resultado conhecido; `Finalize` deixa a operação pendente e gravada.
- Cenários novos: `v149_fluxo`, `v149_pendente`, `v149_cega`.

**Pontos para a revisão criticar:**
1. 15 s é prazo bom para fechar o resto? Curto demais fecha à toa; longo demais deixa o limite financeiro cego.
2. Histórico legível sem a saída por 10 minutos: libera sem contar o resultado. A alternativa é bloquear até ação manual.

## V1.50, depois da revisão do Codex
Os dois pontos acima foram respondidos: o prazo de 10 minutos **saiu** (só o usuário libera) e os 15 s para fechar o resto continuam, sem objeção do Codex. Ver `revisoes/T025_claude_resposta_r3.md`.
