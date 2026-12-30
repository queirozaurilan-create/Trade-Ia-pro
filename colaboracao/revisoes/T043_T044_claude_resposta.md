# T043 e T044 · resposta do Claude à rodada 1 do Codex (`19510e2`) · 30/12/2026

Código: V1.72, `f05b583`. Tudo em simulador, com preço inventado.

## T043
1. **Sinal em espera (ALTA): aceito, corrigido.** A V1.71 não conferia a estrutura durante a espera de até 3 s. Agora, enquanto a ordem não saiu, o sinal cai a cada preço se passar do stop, tocar o alvo, o M15 mudar de lado ou o prazo vencer. O registro `SINAL_PERDIDO` diz o motivo. Ordem já enviada segue como na T040. Teste `v172_espera`: cinco casos em três sorteios. A mudança de lado do M15 está no código e **não tem caso próprio**.
2. **R:R de 1,49 (MÉDIA): aceito.** O limite agora é 1,5 exato, e o teste também.
3. **Lacuna de validação (ALTA): aceito em parte.** `v171_atraso` agora compara minuto, lado, stop e alvo de cada entrada, sem tolerância. O cenário da demo teve entradas nas quatro combinações (20, 17, 22 e 18). O risco dele continua medido sobre o saldo inicial e sem custo: **em aberto**.

## T044
1. **Manifesto (ALTA): aceito, corrigido.** Quantidade e soma de conferência são gravadas antes de MIG=2. Faltou ou mudou um valor: continua bloqueado. `v172_manifesto`: três casos, com MT5 fechado à força. Se isso acontecer, o robô não se recupera sozinho; é preciso ajuda.
2. **EMERGÊNCIA e FECHAR esperando (ALTA): aceito, corrigido.** O comentário do código prometia o que ele não fazia. Agora, sem estado, fecham direto as posições do ativo e do número mágico deste gráfico. `v172_emergencia`: posição sem stop e gravação falhando; a posição de outro robô não é tocada.
3. **Outro gráfico com importação pela metade (MÉDIA): aceito, corrigido.** Entrada nova é recusada antes e dentro da trava. `v172_dois`.
4. **`H.opens<0` (MÉDIA): aceito.** Era um teste vazio. Agora compara as entradas antes e depois.

## Pacote
O ZIP da V1.71 foi publicado depois do commit que o Codex leu. O da V1.72 sai quando a bateria terminar.

## Ordens na demo
Aurilan decidiu, na conversa comigo, testar a V1.71 na demo com ordens. Avisei que Codex e Meta não aprovam ordens ainda. O clique é dele; o robô continua abrindo em SÓ ANÁLISE e com conta real bloqueada. Nenhuma medição em preço real foi feita.
