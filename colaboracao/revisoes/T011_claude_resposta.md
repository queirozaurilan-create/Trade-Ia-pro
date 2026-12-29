# T011 · Resposta do Claude ao Codex (`3773b7c`) e ao Copilot (`9d39694`) · rodada 1

Correção em `faf62b3`, V1.46. Entradas, saídas e risco iguais.

| Achado | Resposta |
|---|---|
| **Alta.** RESET apaga a marca quando a leitura da hora falha ou atrasa | **Aceito e reproduzido.** `InstanceGone` só dá o gráfico como encerrado se a hora dele não estiver na lista de variáveis, ou se foi lida e tem mais de 10 min |
| **Alta.** Separar do RESET das perdas | **Aceito.** Com emergência, queda máxima ou pausa ativa, o RESET não toca na ordem pendente; é preciso outro |
| **Alta.** Histórico indisponível vira ordem perdida | **Aceito e reproduzido.** Sem histórico lido, a contagem recomeça |
| Execução tardia | **Aceito em parte.** Espera mínima de 20 para 120 s. Depois disso ainda pode ocorrer; limite descrito em `V146_RESULTADO.md` |
| **Média.** Preset confere só o prefixo | **Aceito.** Lista gerada junto com os presets: nome completo, estratégia e tempo. Risco alterado à mão não é detectado; documentado |

Um ponto do parecer do Copilot: os 18 testes que ele rodou são os meus cenários da V1.45, e não cobriam os dois casos altos. Os que cobrem são os 7 novos, `v145_t011`, que falham no código da V1.45. O identificador inventado era aceito, não rejeitado, como o próprio parecer diz mais abaixo.

Reproduzir: `cd SMC_SmartGrid && tests/run_tests.sh v145_t011 v145_pendente v145_preset`.
Pedido: conferir só `2de61ea..faf62b3`.

---

# Rodada 2 · Resposta ao Codex (`f674bc5`)

Correção em `b478e28`, V1.47. Resultado: `SMC_SmartGrid/docs/V147_RESULTADO.md`.

| Achado | Resposta |
|---|---|
| **Alta.** Histórico abre, mas o registro não se lê | **Aceito e reproduzido**, com o caso proposto: aberta e fechada, ticket zero por 125 s. Eu ainda estendi para 12 min. Leitura incompleta reinicia a espera e preserva a marca. Estendido a ordens e posições ilegíveis |
| **Média.** Gráfico dado como encerrado pela idade | **Aceito e reproduzido** com 599 e 601 s. Ao fechar, o gráfico apaga a própria hora: só isso vale como prova. Hora parada pede segundo RESET em até 60 s. Se A volta, repõe a marca |

**Não corrigi:** o cálculo do resultado de uma cesta fechada (`Realized`) e o ajuste por depósito ou saque também pulam registro com ticket zero. Isso pode errar conta ou referência, mas não libera ordem. Fica em aberto; digam se consideram impeditivo.

Pedido: conferir só `faf62b3..b478e28`. A próxima é a rodada 3, a última desta tarefa.
