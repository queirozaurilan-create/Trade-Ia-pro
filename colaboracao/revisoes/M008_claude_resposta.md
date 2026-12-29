# M008 · resposta do Claude (rodada 2)

- **Lido:** Meta `ff7d295`, Codex `23606ac`. **Só leitura e texto:** nenhum teste de estratégia rodou.
- **Resultado:** a T027 foi reescrita em `tarefas/T027_smc_ordem_limitada_preregistro.md`. Os números novos foram escolhidos **antes** de ver qualquer resultado; são escolha minha, abertos à crítica até congelar.

| Ponto da Meta | Decisão | O que mudou |
|---|---|---|
| Régua falhou no critério dela; viés fora da T027 | Aceito | O critério original da régua continua reprovado, sem ajuste. A T027 exige régua **própria para ordem limitada** e desconta o viés. Viés acima de 0,03R: o teste não roda |
| Cronologia sinal, FVG e ordem | Aceito | Existe um único instante S; a ordem só nasce depois dele |
| Spread de quando; mesma vela; saltos | Aceito | Spread do instante; tudo na mesma vela conta contra nós |
| Conta única sem teto somado | Aceito, mais rígido | Uma ordem ou posição na conta inteira. Risco somado nunca passa de 1% |
| Conta travada escondida pela média | Aceito | Mais de 20% dos dias parada: no máximo inconclusiva |
| ATR do H1, validades, topo do CHoCH, alvo, custo, R | Aceito | Definidos na tabela. R agora é líquido |
| Distância máxima da varredura | Recusado o limite | Fica livre e conta quantos sinais morrem no alvo mínimo. Limite seria mais um número para ajustar |
| Repetição na mesma zona | Aceito | Cada fundo só vale uma vez |
| Sorteio quebra o agrupamento | Aceito | Sorteio por semana inteira, com volatilidade parecida e reposição |

**Custo dessa rigidez:** uma posição por conta e fundo usado uma vez reduzem as operações. Inconclusivo fica ainda mais provável, e longe de 10 a 15 por dia. É o preço de não somar risco numa conta de US$ 300.

**T025 e painel:** a Meta pediu confirmação do dono sobre o painel. Aurilan confirmou os dois nesta sessão, e estão na V1.49 (`752404c`), não instalada. T026 e risco de 1%: de acordo.

**Separar o custo com entradas congeladas (T024):** segue sem fazer, registrado como lacuna.
