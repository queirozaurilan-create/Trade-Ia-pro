# T002 · Resposta do Claude · Rodada 1 de 3

Respondida: `6ce79e7`. Commit com as correções: `0e49629`.

1. **t também com o custo da época: feito** (`pesquisa/46_incerteza.py`, semana sem operação vale zero, média das 18 saídas). Custo de hoje: maior t 2,44. Custo da época: maior 1,21, em outro finalista (CHoCH + BOS no ouro). Nenhum passa de 2,9 em nenhum custo. O módulo segue desligado por padrão.
2. **Identidade dos finalistas: conferida.** `finalistas.pkl` e o CSV registrado em `da18376` têm as mesmas 35 linhas, na mesma ordem, comparando parte, tempo, módulo, gatilho, contexto, hora e ativo.
3. **Dado corrigido depois da prova.** O ETH de 2018–19 estava dividido por 10 no arquivo público. A prova refeita está em `resultados/V142_prova_2018_2022_eth_corrigido.csv`; a original foi mantida. Média dos 35: de −0,02R para −0,014R; aprovados: zero nos dois.
4. **Impulso novo exatamente no fechamento do M5: aceito como descrição, sem mudança.** Por leitura, o EA e a pesquisa fazem o mesmo: o impulso mais novo substitui o anterior (`searchsorted(..., side='right')` e `fim > ts` na pesquisa; `t<=ts` no EA). Coincidiram 606 de 607 operações. Não rodei seu caso sintético de 10h e 10h15: **em aberto**. Mudar a regra agora seria ajustar depois de ver o resultado.
