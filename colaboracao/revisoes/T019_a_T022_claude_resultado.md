# T019 a T023 · custos, sinais e os dois ciclos de day trade · 29/12/2026

Registros em `tarefas/`, feitos antes do cálculo. Saídas completas em `resultados/`.

## T019, custos (jun–nov/2026: spread + 0,005% de deslize suposto por ponta)

| Custo de ida e volta em R, stop de 2 ATR | M1 | M5 | M15 | H1 | H4 |
|---|---:|---:|---:|---:|---:|
| BTC | 0,195 | 0,079 | 0,043 | 0,020 | 0,010 |
| ETH | 0,420 | 0,159 | 0,084 | 0,039 | 0,018 |
| Ouro | 0,170 | 0,073 | 0,041 | 0,020 | 0,010 |

- Com alvo de 2R, o acerto para empatar sai de 33,3% sem custo para 39,8% no M1 do BTC e 47,3% no M1 do ETH.
- Spread por hora do dia: praticamente igual em 2026. **Trocar de horário não barateia.**
- Payroll, ±2 minutos: no ouro o P95 vai de 1,80 a 4,16 centésimos de %. Mediana quase igual.
- O spread do BTC caiu de 21 para 1,6 centésimos de % entre 2018 e 2026. Por isso o resultado antigo depende tanto de qual spread se usa.

## T020b, o que o preço faz depois do sinal
O controle registrado (velas do mesmo mês) estava errado: num passeio aleatório, 20% das medidas pareciam ter efeito. Troquei por velas dos outros meses do mesmo ano, que dá 4% (esperado: 5%). **Mudança feita depois de ver o primeiro resultado**, justificada por esse teste.

De 1.254 medidas em 2018–22, 271 passaram no controle de falsas descobertas, 80 se confirmaram em 2023–26 e 21 andam mais que o custo atual: **20 a favor do movimento (18 no ETH, 2 no BTC) e 1 contra; 17 em H1 e H4, 4 em M15 e M30; nenhuma em M1 ou M5; nenhuma no ouro.** Andar mais que o custo em média não é estratégia: falta stop, saída e risco.

## T021, ciclo 1

| Hipótese | R 2023–26, spread da época | 99% | Sem custo | Resultado |
|---|---:|---|---:|---|
| H12 noite do BTC | −0,012 | −0,044 a 0,021 | +0,031 | reprovada |
| H13 ETH atrasado do BTC | −0,222 | −0,270 a −0,174 | +0,032 | reprovada |
| H14 última meia hora, BTC | −0,035 | −0,062 a −0,009 | +0,015 | reprovada |
| H14, ETH | −0,084 | −0,109 a −0,057 | −0,002 | reprovada |
| H14, ouro | −0,048 | −0,071 a −0,027 | −0,009 | reprovada |

## T022, ciclo 2

| Hipótese | R 2023–26, spread da época | 99% | Sem custo | Resultado |
|---|---:|---|---:|---|
| H15 área de ruído, BTC (3,2 por dia) | −0,020 | −0,043 a 0,004 | +0,018 | reprovada |
| H15, ETH (3,2 por dia) | −0,027 | −0,054 a 0,000 | +0,032 | reprovada |
| H15, ouro (2,1 por dia) | −0,007 | −0,034 a 0,022 | +0,027 | reprovada |
| H16 filtro aprendido no Impulso | +0,114 | −0,033 a 0,282 | n/d | reprovada |
| H17 noite do BTC em tendência | −0,008 | −0,053 a 0,038 | +0,034 | reprovada |

**H16:** a média é alta, mas com rótulos embaralhados o filtro chega a +0,124R em 5% das vezes, e a nota quase não separa ganho de perda (AUC 0,523; 0,5 é moeda). Não reabro com outros parâmetros.

**Amostra:** fora a H16, todos têm mais operações que o mínimo para enxergar 0,05R com 80% de chance: são reprovações, não falta de dado. A H16 tem 1.122 e precisaria de umas 5.200: pelo critério, reprovada; como ciência, inconclusiva.

## T020a, ablação do EA, e T023
Tabela completa em `SMC_SmartGrid/docs/DIAGNOSTICO_V2.md`. SMC, limite diário e, no Impulso, a sessão não mudam nenhuma operação. Tirar a reentrada ou o alvo 2 da Pontuação piora. As outras mudanças: sem efeito medido.

**T023** (corpo de 1,8 ATR, oito moedas): +0,079R, 95% de −0,014 a 0,177; diferença contra 1,2 de +0,042R (−0,021 a 0,107). **Não passou.** Correção: o registro fala em 13 mudanças ativas; são 11.

**Correção na T020a:** a primeira versão da tabela dividia o ano só pelas semanas com operação. Agora usa todas as semanas do período; nenhuma leitura mudou.

## Decisão
Dois ciclos, dez testes, nenhum aprovado. **Critério de parada da ordem (seção 37) atingido:** encerro a busca de gatilhos novos de day trade nestes dados.
