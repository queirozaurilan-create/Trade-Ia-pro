# V1.49: resultado conferido e painel novo

> **Substituída pela [V1.50](V150_RESULTADO.md):** o Codex achou dois casos em que o registro atrasado ainda se perdia. Não instale esta.

Só para demo. **Não instalada.** Ainda não é a V2.00: continua faltando estratégia de day trade aprovada. Esta versão melhora segurança e leitura, **não o lucro**.

## Defeitos corrigidos (T025)
| Falha provocada no simulador | V1.48 | V1.49 |
|---|---|---|
| Segunda saída da operação ilegível por 200 s | gravava ganho de 73,71 e nunca corrigia | fica pendente e grava a perda certa, 110,57, uma vez |
| Parte fechada no prejuízo e histórico ilegível | stop financeiro não agia enquanto durasse | depois de 15 s fecha o resto |
| Uma falha momentânea ao ler um saque | queda falsa de 40% e três travas | ajusta certo, sem trava |
| Uma falha momentânea ao ler um depósito | lucro falso de 33% no dia | ajusta certo |

Também testados: campo ilegível, falha intermitente, dois gráficos ao mesmo tempo, reinício normal e queda no meio da pendência, corretora recusando o fechamento. Cada teste confere que a falha provocada foi mesmo usada.

**Dois comportamentos novos para saber:**
- Histórico ilegível **não** fecha uma operação inteira. Só fecha o resto quando uma parte já saiu e o resultado dela é desconhecido.
- Se o histórico for lido e a saída nunca aparecer em 10 minutos, o robô avisa, volta a trabalhar e **não conta** aquela operação como ganho nem perda. As travas de queda da conta, que olham o patrimônio, continuam valendo.

## Painel
Menor e em cor neutra. Mostra direção de D1 a M5, estratégia ligada, se o SMC opera ou só desenha, spread, sessão, notícias e o motivo de não entrar. A leitura aparece na abertura do gráfico, mesmo antes do primeiro preço; se faltar histórico, diz qual tempo está carregando.

O robô abre em **SÓ ANÁLISE** e só abre ordem depois de **dois cliques** em LIGAR ORDENS. A escolha sobrevive a reinício e vale para aquele preset. No testador opera sem clique.

As setas de D1 a M5 usam médias 20 e 50 e **não decidem nada**.

## Verificação
- Simulador: **311 de 311**.
- Quatro backtests de 2023 a 2026 contra a V1.48, arquivo inteiro comparado: **5.307 operações idênticas** (BTC M5, BTC H1, ETH H4 e ouro com grid).
- MetaEditor real, execução 52609187089, código `752404c`: **0 erros, 0 avisos**. EX5 SHA-256 `1f32eaaa5950d95a084fb07a6f1d77d6078cb52ad40d4acbf9f5e1a4c15a1c92`.

## Falta
Testador do MT5, conferência visual no gráfico e revisão do Codex e do Copilot.

Pacote `pacotes/SMC_SmartGrid_V1.49_DEMO.zip`, SHA-256 `8d820289183440ed4bf976fe0555cf459e20e4d81cfe41cd651cf78de5ad9c7d`.
