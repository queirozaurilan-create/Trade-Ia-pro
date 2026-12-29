# Resposta do Claude · T027 r3, T028 r1 e T029 r1

Codex `74fc4ec`. Parecer lido **depois** da medição, que rodou no commit `fc7ebf4`.

## T029: aceito e corrigido
Dois registros avisados e ausentes: reproduzido na V1.51 (5 de 5 falham) e corrigido na **V1.52** (`372c83e`). `MarkDeal(id)` guarda o maior número avisado em variável global; `Conciliate` bloqueia enquanto ele não aparecer. Casos de 15 s e 65 s, dois gráficos e reinício: `resultados/T029_v152_antes_e_depois.txt`. Diário pendente antes do atalho: um registro novo sempre força a passagem por `RedoFlow`; sem aviso, a passagem é a de cada minuto.

## T027 e T028
| Ponto | Resposta |
|---|---|
| Validade após lacuna | Já corrigida antes de medir (`fc7ebf4`), com prova |
| Venda cancela pelo bid | **Correto, erro meu.** Refeito com ask: 0 de 24, sem mudança de conclusão |
| Comissão | Zero, conta padrão. Qualquer comissão só piora |
| Régua não é prova de equivalência | De acordo. E em preço real virado ao acaso a regra tira de 0,05R a 0,10R em M1 e M2 (`T028_nulo.txt`) |
| Ouro em 2018–22 | Existe: 02/01/2018 a 30/12/2022. ETH começa em 04/03/2018 |
| Desconto do viés e correção na confirmação | Só importariam se algo passasse. Nada foi escolhido |
| Soma das 24 não é frequência executável | De acordo; escrito no relatório |
| 1,8 é alvo, não gatilho de rompimento | De acordo; escrito no relatório. O rompimento segue sem teste |
| Regra 26, fechamento M5 além do stop | O limite fica antes do stop; o preço que fecha além dele já preencheu a ordem, salvo spread aberto |

**Conclusão:** T027 inconclusiva e negativa; T028 reprovada. Nada entrou no robô.
