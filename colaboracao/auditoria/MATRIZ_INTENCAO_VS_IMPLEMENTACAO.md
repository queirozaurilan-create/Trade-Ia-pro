# Matriz: o que Aurilan quer × o que existe

Base: código da V1.48 (`bfe7ee4`) e presets `Risco_025`. **Pronto** = existe e está ligado nos presets de uso. **Existe, desligado** = está no código, mas não atua. **Falta** = não existe.

| Intenção | No robô | Situação | O que os testes dizem | Causa |
|---|---|---|---|---|
| Operar BTC, ETH e ouro | Cinco presets | **Pronto no papel**: o ouro quase não abre com US$ 2.342 | 5 operações de ouro em 3,7 anos com esse saldo; 281 com US$ 100 mil | Limitação operacional: lote mínimo |
| Day trade e scalping em M1, M5 e M15 | Estratégias A, B, D, E e H | **Existe, desligado** | Negativo com preço da Exness: ver T024 | Sem vantagem nas versões testadas |
| Contexto em H1 e H4 | Média de 50 do H4 no Impulso H1 | **Pronto** | Tirar não mudou o resultado de forma comprovada | — |
| Contexto D1 e análise diária | Só um seletor de tempo `InpMacroTimeframe`, desligado | **Falta** | Contexto D1 foi testado no laboratório, sem ganho estável | Não entregue |
| SMC decidindo entradas | Motor completo: BOS, CHoCH, FVG, OB, varredura, premium/discount | **Existe, desligado** | Leitura certa em 100% dos eventos conferidos; entradas perdem | Hipótese, não erro de leitura |
| Entrada na zona (ordem limitada no FVG ou no Order Block) | O robô só entra a mercado | **Falta** | **Nunca testado** nas zonas. Testado em recuo de vela e Fibonacci para a Pontuação | Hipótese não testada |
| Reentradas | Pontuação: sim. Impulso: só com novo impulso | **Pronto em parte** | Sem reentrada, a Pontuação piora nos dois períodos | — |
| Saídas eficientes | Trailing longo; alvos da Pontuação | **Pronto** | Trailing curto, parcial e breakeven não criaram vantagem | — |
| Escolher a estratégia pelo regime | Regime calculado e usado só pelas estratégias A a E | **Existe, desligado** | O seletor não superou as estratégias isoladas | Não há o que escolher entre estratégias sem vantagem |
| Grid inteligente | Estratégia C, com stop global | **Existe, desligado**, como mandado | Não superou a entrada única | Espera uma estratégia-base aprovada |
| 10 a 15 operações por dia, sem forçar | Cerca de 1 por dia | **Não atingido** | A configuração original dá de 6,6 a 10,4 por dia somando os três ativos, com prejuízo | Sem vantagem |
| Crescer com o patrimônio | Lote pelo risco sobre saldo ou patrimônio | **Pronto** | Com US$ 2.342 o lote mínimo impede | Limitação operacional |
| Proteção de capital | Stop no servidor, travas, reserva entre gráficos | **Pronto**, falta conferência independente da V1.47 e V1.48 | 277 de 277 cenários no simulador | — |
| Relatório diário | Há relatório por período (`tools/desempenho.py`) | **Falta** no robô | — | Não entregue |
| Notícias | Calendário do MT5 | **Pronto** | Nos backtests fica desligado, porque não há calendário no simulador | Diferença simulador × MT5 |
| Testador do MT5 com ticks reais | Roteiro e comparador prontos | **Falta** | Nunca rodou | Depende do PC do dono |

## Compatibilidade das exigências entre si
| Par | Conflito? |
|---|---|
| "10 a 15 por dia" e "só com vantagem comprovada" | **Sim, hoje.** Vale a segunda: a frequência é resultado |
| "SMC" e "usar o que tem melhor resultado" | **Sim, hoje.** O menos ruim não usa SMC. Só o dono decide o que o produto deve ser |
| "Assertividade alta" e "deixar o lucro correr" | **Sim.** Trailing longo acerta menos de metade e ganha em poucos negócios grandes |
| "Banca de US$ 2.342", "BTC e ouro" e "risco de 0,25%" | **Sim.** O lote mínimo não cabe |
| "Romper a estrutura" e "comprar no lado barato" (nota de 0 a 100) | **Sim.** Uma pede preço esticado, a outra preço recuado: a correlação entre as duas parcelas vai de −0,25 a −0,48 |
