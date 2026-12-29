# As 15 respostas, com os números

Posição em 29/12/2026. Simulação própria com preços públicos da Exness; **não é o Testador do MT5 nem conta demo**.

1. **Melhor versão:** V1.51, candidata à demo. Entradas e saídas iguais às da V1.44; o que mudou foi segurança e painel.
2. **Estratégia mais robusta:** nenhuma está comprovada. A Pontuação e o Impulso em BTC e ETH têm os melhores números, mas com o spread de cada época o intervalo de 95% da carteira inclui prejuízo.
3. **Melhor tempo para day trade:** nenhum de M1 a M15 mostrou vantagem líquida. A vantagem, quando aparece, está em H1 e H4.
4. **Melhor ativo:** em 2023–26, Bitcoin por operação e Ethereum em quantidade. Ouro quase não abre com esta banca.
5. **Operações por dia útil:** 0,9 a 1,1 em 2023–26, com 52% a 58% dos dias úteis sem nenhuma. Nunca 10 num dia.
6. **Expectativa por operação em 2023–26:** entre +0,02R e +0,17R nos quatro presets de cripto com o spread da época.
7. **Fator de lucro:** 1,17 com o spread da época e 1,29 com o de hoje. O seu alvo de 1,30 não foi atingido.
8. **Maior queda do patrimônio:** 6,9% a 9,0%.
9. **Banca mínima com 0,25% de risco:** ver tabela abaixo.
10. **Grid:** não melhorou de forma comprovada e fica desligado. No Bitcoin, preset SmartGrid: −0,028R em 2021–jun/2025 (454 cestas) e +0,233R em jul/2025–nov/2026 (130 cestas, intervalo de −0,01 a 0,47). No ouro, +0,024R (−0,06 a 0,10) no primeiro período. Os sinais trocam de período para período ([TESTES.md](TESTES.md)).
11. **Descartadas:** H5 a H10, expansão (C1), aceleração, reversão em faixa, Breaker, topos iguais, semana anterior, zona em desconto as três combinações novas de H4 e H12 a H17 (T021, T022). Lista completa: [DIAGNOSTICO_V2.md](DIAGNOSTICO_V2.md). Motivos em `colaboracao/revisoes/`.
12. **Erros corrigidos:** [CHANGELOG.md](../CHANGELOG.md).
13. **Confirmado fora da amostra:** nada. As quatro ideias novas repetidas em oito moedas inéditas **não passaram** (T016, T017). O próprio robô, com os presets do ETH, também não: +0,037R no Impulso e +0,026R na Pontuação, com zero dentro do intervalo (T018). Trate o ganho esperado como perto de zero até a demo mostrar outra coisa.
14. **Falta:** demo, Testador do MT5, dados a partir de 30/12/2026 e uma vantagem intradiária de verdade.
15. **Preset para começar na demo:** os quatro de BTC e ETH da pasta Risco_025, juntos.

## Banca: o que o saldo muda
Mesma carteira, 0,25% por operação, spread da época, mar/2023 a nov/2026:

| Saldo inicial | Ao ano | Maior queda |
|---:|---:|---:|
| US$ 2.342 | 3,9% | 6,9% |
| US$ 5.000 | 9,3% | 8,2% |
| US$ 10.000 | 10,8% | 9,3% |
| US$ 25.000 | 12,4% | 10,2% |

O motivo é o lote mínimo: com US$ 2.342 a maior parte dos sinais do BTC é recusada. **Ganho maior com banca maior é resultado de simulação no mesmo período, não promessa, e a perda em dólar cresce junto.**

Banca para o lote mínimo caber em 0,25% em metade dos sinais (stop de 2 ATR, jun a nov/2026):

| | M5 | M15 | M30 | H1 | H4 |
|---|---:|---:|---:|---:|---:|
| ETH | 307 | 580 | 852 | 1.260 | 2.662 |
| BTC | 823 | 1.527 | 2.236 | 3.231 | 6.650 |
| Ouro | 3.646 | 6.527 | 9.451 | 13.742 | 27.530 |

**Com US$ 10, 25, 50, 100 ou 200 não há configuração responsável em conta padrão.** Um stop de ETH no M5 custa US$ 0,77 no lote mínimo: 7,7% de uma conta de US$ 10. Com US$ 500, só ETH em M5 cabe em metade dos sinais, e nesse tempo não há vantagem. O caminho para banca pequena é conta cent, que ainda não foi testada na demo.

## Por que não faz 10 a 15 por dia
Sem descontar nada de custo, as doze regras testadas de M1 a M15 já ficam em zero ou negativas. O spread só piora. Mais operações sem vantagem é perder mais vezes.

## Como repetir
`tests/run_tests.sh` para o robô; `pesquisa/` para as hipóteses; `tools/desempenho.py` para o relatório de desempenho.
