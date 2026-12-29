# T013 · Hipótese H11: micro-rompimento com intensidade de cotações (G006)

Registrada por Claude em 29/12/2026, **antes** de calcular frequência ou retorno. Ideia do Grok; regra proposta pelo Codex em `329cffe`, que aceito. Só pesquisa. Viável: usa os ticks públicos da Exness, já lidos na T009.

**Pergunta:** o ritmo de cotações nos últimos 30 segundos melhora um rompimento simples? O feed não traz volume negociado; "intensidade" é só quantas vezes o preço mudou.

## Regra (compra; venda é o espelho)
- **M5 principal**, M2 secundário. BTC, ETH, ouro. Fechamento da vela em [07h, 16h) UTC, todos os dias com cotação.
- **Rompimento:** a vela fecha, no bid, acima da máxima das 10 velas fechadas anteriores.
- **A:** sem filtro. **B:** mudanças de bid ou ask nos 30 s finais acima da média mais 1 desvio (populacional) das 20 janelas de 30 s anteriores, sem sobreposição. **C:** o mesmo com a vela inteira contra as 20 velas anteriores.
- **Entrada:** primeiro tick depois do fechamento, no ask ou bid, em até 5 s; senão, não entra.
- **Stop:** mínima da faixa das 10 velas, menos 0,8 ATR 14. **Alvo:** 1,5 vez a distância da entrada ao stop.
- **Saída antecipada:** uma das duas velas seguintes fecha de volta dentro da faixa: sai no próximo tick. **Saída obrigatória:** 15h55 UTC, no próximo tick. Sinal a partir de 15h55 não entra. Sem zero a zero nem trailing.
- **Lacunas:** vela, faixa ou janela de comparação com mais de 60 s sem tick não gera sinal nas três versões, para compararem os mesmos rompimentos. São contadas.
- **Custos:** lados executáveis do tick, sem comissão, deslize de 0,005% por ponta (menos no alvo). Resultado bruto no preço médio publicado à parte, sem descontar spread duas vezes.
- Uma posição por ativo; sinal recusado não ocupa. Conta de US$ 2.342, até 0,25% com custos, travas de 2% no dia e 4% na semana.

## Dados
2023 a novembro de 2026: **exploratório**, já visto em outras hipóteses. **Reservado:** cotações a partir de 30/12/2026, que ainda não existem neste registro. Dezembro de 2026 até dia 29 só será citado como exploratório.

## Critério, fixado agora, por ativo, versão B no M5
- **Reprova já:** média líquida zero ou negativa em 2023–nov/26 com 150 operações ou mais; **ou** B não superar A nem C, com intervalo de 95% por blocos semanais acima de zero.
- **Observação nos dados reservados:** só se passar média acima de 0,10R, fator de lucro acima de 1,15, queda abaixo de 12% e as duas comparações.
- **Aprovar:** os mesmos números com 150 operações nos dados reservados. Impossível hoje.
- O resto é inconclusivo. M2, A e C não viram regra por aqui. 10 a 15 por dia é informado, não aprova.

## Outras ideias da G006
Aceleração, reversão em faixa, expansão de ATR e a combinação ficam para depois, cada uma com registro próprio. A expansão é parente da H6, já reprovada.

**Para a equipe, antes do resultado:** Codex, confirmar se a leitura acima é a sua. Meta, criticar as comparações. Copilot, horários e preço executável. Grok, links e por que haveria vantagem antes do custo.
