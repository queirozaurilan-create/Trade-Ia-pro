# V1.40: estratégias de tempos menores

## Resposta curta

1. **Nenhum módulo foi aprovado para o robô principal.** Foram 505.935 configurações de M1 a H1. Os 35 finalistas foram registrados no GitHub (commit `da18376`) antes de abrir os preços de 2018 a 2022, e nenhum passou no critério.
2. **Um chegou perto e entrou desligado, para demo:** o **Day trade M15/M5 no BTC**, com cerca de 0,4 operação por dia.
3. **De 5 operações por dia para cima, por módulo, nada deu lucro.** Das 37.643 configurações nessa faixa, 2 foram positivas em 2023-24 e nenhuma nos três períodos.
4. As estratégias da V1.30 não mudaram: os 4 testes repetidos deram resultado idêntico.

## Como foi testado

- Ticks reais da Exness resumidos por minuto, com bid e ask. A triagem usa o spread de hoje em todo o histórico, que é a chance mais favorável, mais deslize de meio spread e swap.
- Escolha em 2023-24, conferência em 2025, teste em 2026. **Prova final em 2018 a 2022**, baixados para este estudo.
- 21 módulos em M1, M2, M3, M5, M15, M30 e H1, e as 9 combinações pedidas (contexto, preparo e gatilho). 18 saídas.
- Olhar o futuro: 0 mudanças em 291 milhões de valores.
- Stop e alvo no mesmo minuto conta como stop. Se contasse sempre como alvo, o resultado de M1 a M5 mudaria no máximo 0,008R. A conclusão não depende disso.

## 1. Por tempo

Média por operação em 2023-24 e parcela de configurações positivas nos três períodos:

| Tempo | Média | Positivas nos 3 |
|---|---|---|
| M1 | −0,218R | 0,04% |
| M2 | −0,160R | 0,07% |
| M3 | −0,140R | 0,2% |
| M5 | −0,113R | 0,5% |
| M5+M2+M1 | −0,177R | 0,3% |
| M15+M5+M1 / M15+M5+M2 | −0,128R / −0,119R | 0,6% / 0,8% |
| H1+M5+M1 / H1+M5+M2 | −0,128R / −0,120R | 0,8% / 1,1% |
| H1+M15+M5 | −0,070R | 3,9% |
| H4+M15+M1 | −0,067R | 4,7% |
| H4+H1+M5 / H4+H1+M15 | −0,006R / −0,009R | 9,7% / 12,5% |
| M15 / M30 / H1 | −0,064R / −0,038R / −0,023R | 4,0% / 9,8% / 11,1% |

O contexto maior ajuda muito, mas não cria vantagem sozinho.

## 2. Por módulo

Quanto o preço anda a favor em 60 minutos, antes do custo, em centésimos de 1%. O custo de hoje é 1,2 no BTC, 4,5 no ETH e 0,7 no ouro.

| Módulo | M1 | M5 | M15 | M30 |
|---|---|---|---|---|
| Impulso e continuação | −0,3 | +0,3 | +0,9 | +0,3 |
| Continuação após correção | −0,3 | +0,2 | +1,1 | +1,0 |
| SMC completo (varredura e deslocamento) | −0,4 | −0,2 | +1,2 | +1,4 |
| BOS | −0,5 | +0,1 | +0,4 | +0,4 |
| CHoCH | −0,3 | −0,1 | +0,6 | +0,6 |
| Tendência (EMA 9/20/50) | 0,0 | +0,3 | +0,4 | +0,4 |
| Pullback na EMA 20 | +0,1 | +0,4 | −0,2 | 0,0 |
| Rompimento de sessão | +0,1 | +0,4 | +0,3 | +0,1 |
| Rompimento de consolidação | −0,4 | −0,1 | +0,7 | +0,7 |
| Rompimento e reteste | −0,6 | −0,5 | +0,4 | +0,2 |
| Compressão e expansão | −0,4 | −0,6 | −0,5 | +1,0 |
| Falso rompimento | 0,0 | 0,0 | +0,3 | −0,4 |
| Suporte e resistência | +0,1 | −0,1 | −0,2 | −0,3 |
| FVG | −0,2 | +0,2 | +0,1 | −1,0 |
| Varredura de liquidez | +0,1 | −0,3 | −0,6 | −0,6 |
| VWAP a favor | −0,9 | −1,0 | −0,8 | +1,0 |
| Captura nas máximas e mínimas da sessão | −0,6 | −0,6 | −0,9 | −1,1 |
| Retorno à VWAP | −1,1 | −1,2 | −1,7 | −1,6 |
| Reversão após exaustão | −0,5 | −0,6 | −2,0 | −3,0 |
| Retração após expansão | −0,4 | −1,4 | −4,1 | −2,7 |
| Order Block | −1,8 | −0,3 | −0,7 | −2,7 |

**Módulos a favor do movimento têm alguma vantagem; quase todos os de reversão perdem até antes do custo.** De M1 a M5, nenhum anda mais que o custo do ativo mais barato.

## 3. Frequência

Carteira refeita a cada trimestre, só com o passado, de julho de 2024 a novembro de 2026:

| Meta por dia | Janela de 12 meses | Janela de 18 meses |
|---|---|---|
| 1 | +0,012R | +0,064R |
| 3 | −0,002R | +0,042R |
| 5 | −0,007R | +0,043R |
| 10 | −0,021R | +0,014R |
| 15 | −0,020R | +0,008R |
| 20 | −0,010R | +0,002R |

Nenhuma linha tem significância estatística (t até 1,6). **Quanto mais operações, menor o ganho de cada uma**, e o sinal muda com a janela.

## 4. Regimes

Regime medido no H1 já fechado: alta, baixa ou lateral, com volatilidade alta ou baixa.

- Carteira trimestral a 5 por dia: **−0,030R sem regime e +0,037R com regime** (t +1,3). Ajuda, mas não chega a provar.
- O melhor módulo de cada regime em 2023-24 piorou depois na maioria dos casos. Exemplo: SMC em baixa volátil no H1, de +0,15R para −0,17R.

## 5. Gestão

Mesmas entradas, média de 2026: stop de 3 ATR com alvo de 5R **+0,004R**; 3 ATR com 2R −0,029R; saída por mudança de estrutura −0,031R; perda de força −0,051R; trailing −0,054R; stop de 2 ATR com 2R −0,065R; parcial −0,069R; breakeven −0,070R; estrutural com 2R −0,090R; alvo de liquidez −0,097R; stop de 1 ATR com 1R −0,165R.

**Stop largo e alvo longo perdem menos. Breakeven, parcial e alvo curto pioram.** As reentradas usadas foram os novos sinais após cada saída; não foi testada uma regra separada de reentrada.

## 6. Múltiplas comparações

- Melhor t em 2023-24: 3,98. O acaso, com 432 mil tentativas, produz 4,32 em mediana.
- As 20 melhores de 2023-24 renderam +0,26R, depois +0,07R em 2025 e **−0,05R em 2026**.
- Os 35 finalistas foram de +0,10R (2023-26) para **−0,02R** (2018-22) com o custo de hoje, e −0,19R com o spread da época.

## 7. O módulo em observação: Day trade M15/M5

**Regra (BTC):** candle do M15 fechado com corpo acima de 1,2 ATR; até 45 minutos depois, o primeiro candle do M5 com corpo acima de 1,2 ATR na mesma direção; preço e inclinação a favor da EMA 50 do H1; entradas das 7h às 20h UTC (4h às 17h de Brasília). Stop de 3 ATR do M15, alvo de 5 vezes o stop, no máximo 24 horas.

| Prova, com o custo de hoje | 2018-22 | 2023-26 |
|---|---|---|
| Média por operação | +0,26R | +0,23R |
| Anos positivos | 4 de 5 (2022: −0,11R) | 4 de 4 (2025: +0,01R) |
| Variações positivas (parâmetros, atraso, custo dobrado, saídas) | 43 de 43 | 43 de 43 |
| Só compra / só venda (média de 4 saídas) | +0,32R / +0,04R | +0,28R / +0,05R |

**Por que não foi aprovado**
- Na média das 18 saídas, t de 2,3 na prova. O critério fixado era 2,9.
- Com o spread de 2018 a 2022, até 18 vezes maior que o de hoje, **perde** 0,18R (média de 4 saídas). Ele depende do spread continuar baixo.
- Não funcionou nos índices nem no petróleo; no ETH e no ouro ficou perto de zero.
- É 1 escolhido entre 35.

### Na carteira, com o custo de hoje

| | 2018-22 ao ano | Queda | 2023-26 ao ano | Queda |
|---|---|---|---|---|
| V1.30, 0,5% cada | +32% | 19% | +43% | 21% |
| V1.30 0,5% + day trade 0,25% | +44% | 23% | +55% | 21% |
| V1.30, 0,25% cada | +16% | 10% | +21% | 11% |
| V1.30 0,25% + day trade 0,25% | +27% | 14% | +31% | 11% |
| Só day trade, 0,25% | +10% | 8% | +9% | 4% |

Tabela corrigida na V1.41 (faltava o deslize do Impulso H1) e **sem a trava de 15%**; com ela, ver [V141_CORRECOES.md](V141_CORRECOES.md).

Correlação semanal com a V1.30: 0,35 e 0,46. No sorteio, os 5% piores casos da V1.30 a 0,5% com o day trade chegam a 38% de queda.

### Com US$ 2.342, dezembro de 2025 a novembro de 2026, sem swap

| Risco | Operações | Resultado | Queda |
|---|---|---|---|
| 0,25% (preset) | 77 | +US$ 116 | 2,0% |
| 0,5% | 153 | +US$ 787 | 4,8% |

Com 0,25%, 125 avaliações foram recusadas porque o lote mínimo arriscaria demais. Foi o melhor ano do módulo e não serve de projeção.

## 8. O que os preços novos dizem sobre a V1.30

Ticks da Exness de 2018 a 2022, que a V1.30 nunca tinha visto, com o custo de hoje:

| | 2018-22 | 2023-26 |
|---|---|---|
| Impulso H1, BTC | +0,15R | +0,11R |
| Impulso H1, ETH* | +0,13R | +0,11R |
| Pontuação H4, BTC | +0,10R | +0,16R |
| Pontuação H4, ETH | **+0,04R** | +0,14R |
| Pontuação H4, ouro | **+0,04R** | +0,19R |

*Sem uma operação causada pela mudança de escala do ETH no arquivo, corrigida na V1.42 ([V142_CUSTO_REAL.md](V142_CUSTO_REAL.md)).

**A Pontuação H4 é mais fraca do que parecia no ouro e no ETH.** 2021 e 2022 foram negativos para a V1.30 (−8% e −6% com 0,5%). Com o spread real da época, quase tudo ficou perto de zero, e o ETH perdeu.

## 9. Conferência do robô

- Day trade M15/M5: 606 operações em 4 testes anuais, contra 607 do laboratório, correlação dos resultados de 0,998 ou mais.
- 202 de 202 testes técnicos. MetaEditor: 0 erros e 0 avisos.
- **Não feito:** Strategy Tester do MT5, que exige a conta do usuário, e ordens limitadas nestes módulos (no quinto parecer elas não resolveram).

Scripts: `pesquisa/32` a `40`. Finalistas e prova: `colaboracao/resultados/`.
