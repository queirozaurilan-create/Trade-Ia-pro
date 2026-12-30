# V1.71: revisão para o teste na demo

Só conta demo. **A regra do vídeo nunca foi medida em preço real: ninguém sabe se dá lucro.** Tudo aqui usa preço inventado.

## O que a revisão achou na V1.70
1. **Sinal perdido (grave).** O sinal da regra do vídeo valia por um único preço. Se o MT5 demorasse para liberar os indicadores na virada do minuto, a entrada sumia sem aviso. No simulador, com esse atraso: **0 entradas em vez de 22**. Agora o sinal espera até 3 segundos, e a ordem confere de novo o stop, o alvo de 1,5 vez, o spread e o limite de 50%. Com atraso: 22 de 22. Se passar de 3 segundos, o registro mostra `SINAL_PERDIDO`.
2. **Importação pela metade (raro, T044, apontado pelo Codex).** Se o MT5 falhasse ao gravar durante a importação dos dados antigos, sobravam valores mesmo após COMEÇAR DO ZERO. Agora nada muda antes de tudo estar guardado, e uma única gravação decide. Se parar depois disso, o robô termina a cópia antes de operar.
3. **Rótulo.** O cabeçalho dos presets dizia V1.66.

A regra, os números e os parâmetros não mudaram.

## Teste como o usuário faz
Abrir em SÓ ANÁLISE, clicar duas vezes em LIGAR ORDENS e deixar operar. BTC e ouro, com US$ 300 e US$ 2.000: nenhuma ordem antes do clique, todas com stop, maior risco 0,98%. O preço é inventado: a quantidade de entradas não serve de previsão.

## Verificação
- **Bateria completa em andamento.** Os cenários novos já passaram.
