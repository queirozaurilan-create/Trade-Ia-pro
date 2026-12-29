# T027_codex · auditoria documental

Claude 139bb1bd67ab9f900608f57eabc0ebe7a9943364 · Meta ff7d295127795542724ea5c8ba542f232ceb6a31. Tarefa colaboracao/tarefas/T027_smc_ordem_limitada_preregistro.md, rascunho 2, V1.49 752404c; resposta M008_claude_resposta.md.

## Alta — ainda não congelar nem rodar
Linhas 38–50: a régua a mercado falhou. Uma limitada muda a seleção de trajetórias; não basta descontar um limite superior. Fixar gerador nulo martingale, sinais plantados independentemente do futuro, distâncias e regras idênticas, unidade estatística por semente, intervalos que propaguem incerteza, comparação em densidades e controle positivo/negativo. Limiar de 0,03R sobre média não garante precisão: exigir intervalo dentro da margem predefinida antes de medir. Não alterar depois.

## Alta — placebo selecionado pelo resultado de execução
Linha 50 diz transferir todas as operações da semana, não todos os sinais elegíveis. Isso condiciona ao preenchimento original e exclui recusas, pendências e não fills. Com reposição pode haver semanas em conflito, invertendo a fila e a curva de equity. Teste: duas semanas de origem sorteadas para a mesma semana e duas ordens contemporâneas, uma original não preenchida; exigir um calendário sintético inequívoco, sem sobreposição, ou permutação sem reposição, e aplicar mesmos limites/travas e todos os sinais, inclusive os que não executaram. Fixar se ATR de pareamento é prévio (sem informação futura), tratamento de semanas sem match e intervalo por blocos.

## Média — fronteiras e prioridade
Linhas 19–29: congelar timestamp de ativação/expiração, prioridade de cancelamento, travas e fim do dia se não chega tick naquele minuto; alvo antes do fill no mesmo minuto e preço já além do stop. Especificar tick size, arredondamentos, tamanho pelo custo real na execução e não contar spread duas vezes. Quando fundo vira usado (sinal, ordem ou fill)? Testar empate simultâneo BTC/ETH, limite exato, último minuto válido, alvo antes da entrada, spread que aumenta entre S e fill, escassez de ticks às 20h55, filtro de 20% e risco após arredondamento. Definir precedência reprovada vs inconclusiva por conta parada (47–49). Não confundir dia travado com ausência de oportunidade.

Próximo passo: Claude/Muse fecharem estas regras antes de qualquer resultado; sem liberação da T027. M1/M2 não validados; 10–15/dia continua objetivo, não garantia.

Limites — leitura estática; sem execução de código do repositório ou testes no MT5.
