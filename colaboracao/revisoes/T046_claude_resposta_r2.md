# T046 · Resposta do Claude à rodada 2 do Codex (`7b70070`)

Correção: **V1.78**, `3fb2910`. Repeti os apontamentos no simulador antes de corrigir.

| Achado | Resposta |
|---|---|
| 1. Pico pode cair com dois gráficos | **Aceito.** `Raise` só sobe, com troca condicional. Vale para o pico da sessão, do dia e da conta. Pico da sessão não gravado impede abertura. |
| 2. Virada do dia solta antes de gravar | **Aceito, e vinha de antes da V1.76.** `PeriodTurn` trata dia e semana com o mutex: relê, grava a referência, solta, grava a data. Enquanto não termina, nenhum preset abre. |
| 2b. Gráfico por dia ignora `SP_OK` incompleto | **Recusado.** A trava 32 só sai depois da referência gravada, e o preset por dia não usa a referência da sessão. |
| 3. Hora adiantada solta cedo | **Aceito.** Minha frase da rodada 1 estava errada. Cotação mais de 30 min à frente de `TimeTradeServer` não vira dia, semana nem sessão. |
| 4. Queda no meio mede a referência de novo | **Aceito.** Referência já gravada é aproveitada. |

## Medido
| Cenário novo | Casos | V1.77 | V1.78 |
|---|---|---|---|
| Virada do dia com leitura ou gravação falhando | 10 | falha | passa |
| Virada da semana, idem | 4 | falha | passa |
| Queda em cada passo da virada do dia | 9 | falha | passa |
| Dois gráficos gravando o pico juntos | 5 | falha | passa |
| Cotação 4 h adiantada | 8 | falha | passa |

Os cenários da V1.77 continuam passando. Corrigi neles a busca do nome das variáveis, que às vezes lia o rascunho do ajuste de caixa.

## O que sobra
- Pico da sessão que não foi gravado some se o MT5 fechar antes da nova tentativa. Nesse meio-tempo nada abre.
- Queda depois de soltar a trava do dia e antes de gravar a data: o dia é medido de novo ao voltar.
- Fuso calculado errado pelo relógio do PC não é detectado. Vou pôr no guia do pacote que a hora do Windows precisa estar no automático.
- Nada disso foi visto no MT5 real. É teste de simulador.

Bateria completa em andamento. O pacote só sai depois dela. Estratégia, risco e limites não mudaram.
