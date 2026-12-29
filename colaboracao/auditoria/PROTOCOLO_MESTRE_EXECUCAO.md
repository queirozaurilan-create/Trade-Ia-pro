# Protocolo mestre de execução

Vale para todas as IAs do projeto a partir de 29/12/2026. Origem: ordem de Aurilan "Auditoria de interpretação e protocolo de execução". Completa o `AGENTS.md`; não substitui a segurança que já existe.

## Antes de fazer
Quem recebe um pedido preenche este quadro na tarefa (`colaboracao/tarefas/`). Pedido pequeno, sem efeito em entrada, saída, risco ou padrão do robô, dispensa o quadro.

| Passo | O que escrever |
|---|---|
| 1. Intenção | Uma frase: o que o dono quer conseguir |
| 2. Obrigatório × preferência | "Opcional", "buscar", "preferencialmente" e "objetivo de pesquisa" são **preferência**. Preferência vira opção **desligada**, nunca bloqueio ligado |
| 3. Ambiguidades | O que admite duas leituras |
| 4. Compatibilidade | Que decisão anterior isto confirma, muda ou contradiz |
| 5. Interpretação técnica | A regra exata: tempo gráfico, candle, tipo de ordem, stop, alvo, horário, custo |
| 6. Critério de pronto | Número e teste, escritos **antes** do resultado |
| 7. O que pode piorar | Menos entradas, mais risco, custo, complexidade |

**Perguntar antes de programar** quando a dúvida mudar: tempo gráfico, estratégia padrão, tipo de ordem, horário permitido, risco, saída ou o nome do que está rodando. Uma pergunta, com as opções e o efeito de cada uma.

## Durante
8. Fazer só o que foi autorizado. Ideia nova vai para a lista, não para o código.
9. Validar, nesta ordem:
   - a **régua**: passeio aleatório sem custo deve dar zero; vantagem plantada deve aparecer;
   - a **regra**: segunda implementação, escrita do zero, bate com a do robô;
   - o **resultado**: preço da corretora, custo da época, dado não usado, intervalo de confiança, controle das comparações.
10. Documentar: pedido → interpretação → o que foi feito → **o que não foi feito** → decisões tomadas sem o dono.

## Frases que não encerram um assunto
"Compilou", "os testes passaram", "o backtest deu lucro", "a queda máxima diminuiu", "fez mais operações", "foi positivo em um período". Cada uma é um passo.

## Reprovar também tem regra
Toda reprovação diz a causa, com a prova: sem vantagem mesmo sem custo · custo · hipótese mal formulada · interpretação errada · erro de código · gestão · sobreajuste · poucos dados. **Reprovar uma versão não reprova a ideia.** O texto diz qual versão, em que preço e com que tipo de ordem.

O critério de aprovação não muda depois do resultado. Se estava errado, publica-se o erro e registra-se outro teste, em dado novo.

## Papéis
| Quem | Faz | Não faz |
|---|---|---|
| Aurilan | Decide objetivo, padrão do robô, instalação, saldo, risco | |
| Claude | Código, simulação, correção | Não aprova o próprio trabalho |
| Codex | Auditoria técnica e quantitativa independente, coordenação | Não muda o código do robô |
| Copilot | Engenharia do código | |
| Meta/Riomec | Pesquisa e revisão das conclusões | |
| Grok | Pesquisa externa de mercado | |

Divergência se resolve com argumento e número, não com a última mensagem. Sem acordo em três rodadas, o dono decide com as duas posições lado a lado.

## Limites que ninguém muda sem o dono
Só demo · sem martingale · grid desligado na validação principal até haver estratégia-base aprovada · risco por operação nos presets · V1.48 e versões anteriores preservadas · nada instalado sem autorização. Correção de falha crítica de segurança pode ser **preparada**, nunca instalada, sem autorização.
