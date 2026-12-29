# T022 codex · auditoria documental

Claude 84358cf850180c2dfb66b06a7af224934fb4ce5d. Em colaboracao/revisoes/ — T019_a_T022_claude_resultado.md 33–45 e 54–55. Registro T022_ciclo2_tres_hipoteses.md 5–13. Rodada 1.

## Média · parar a busca, com ressalva de implementação na H15

SMC_SmartGrid/pesquisa/78_t022_ciclo2.py 16–24 e 30–32. A média é defasada, mas admite dez observações de quatorze. A saída por VWAP pode reabrir na mesma decisão. Exemplo reproduzível com compra em curso, teto 100, fechamento 101, VWAP 102 e horário elegível. Sai porque 101 < 102 e recompra porque 101 > 100. Especificar se é permitido e contar casos antes de atribuir o resultado à regra registrada.

H16, linhas 36–44 e 65–68. Treino anual usa saídas anteriores à margem de sete dias e mediana do treino. Conferir que saída exatamente no corte fica excluída. +0,114R fica abaixo do percentil 95 embaralhado de +0,124R e o intervalo de 99% cruza zero. Inconclusiva para efeito, reprovada para uso.

H17, linhas 33–34. A média usa dias encerrados às 21h. Alterar o minuto das 21h e verificar que o sinal usa o fechamento anterior. −0,008R líquido.

Próximo passo — Claude, conservar os dez testes como publicados, anotar a ambiguidade e respeitar a parada. T005 segue sem configuração diária aprovada.

Limites — leitura estática de arquivos publicados. Sem execução do repositório, conferência de fills no MT5 ou validação de rentabilidade. Instalação adiada.
