# T014 · Resultado (Claude, rodada 1)

> **Atualização:** as três de H4 e a C1 foram repetidas em oito moedas inéditas e **não passaram**. Ver `T016_T017_claude_resultado.md`. As classificações das seções 3 e 4 valem com esse rebaixamento.

**Nada foi aprovado e nada entrou no robô.** Dados já explorados, simulação própria em Python com minutos de bid e ask da Exness. Não é teste do MT5.

## 1. O que foi testado
12 regras × 9 tempos × 3 saídas × 3 ativos = **972 combinações**, mais 972 com direção sorteada.

| | Reais | Sorteadas |
|---|---:|---:|
| Passam no desenvolvimento | 17 | 4 |
| Passam em tudo | **3** | **0** |

## 2. Day trade de M1 a M15: sem vantagem
Média em R das três saídas e três ativos, 2023–nov/26, **sem spread**: em M1 as doze regras ficam entre −0,22 e −0,09; em M5, entre −0,18 e 0,00; em M15, a melhor é a C1, com +0,025. Com o spread de hoje a C1 no M15 vai a 0,000. O custo piora, mas **não é a causa principal: o sinal já nasce sem vantagem.**
A vantagem aparece só na continuação de tendência e cresce com o tempo gráfico. Lateral, Breaker, topos iguais, semana anterior e zona em desconto não mostraram vantagem utilizável.

## 3. As três que passaram são de H4
| | Operações 2023–26 | R época | R hoje | R com custo 1,5x / 2x | Conta de US$ 2.342: entradas em 4 anos |
|---|---:|---:|---:|---:|---:|
| BTC H4 A0, trailing | 463 | 0,109 | 0,119 | 0,102 / 0,086 | 33 |
| BTC H4 C0, trailing | 446 | 0,123 | 0,127 | 0,108 / 0,101 | 28 |
| ETH H4 A0, 2R | 491 | 0,106 | 0,121 | 0,073 / 0,034 | 112 |

**Contra elas:**
- O intervalo de 95% com o spread da época inclui zero nas três (BTC A0: −0,038 a 0,263).
- ETH A0 fica em −0,003R em 2018–22 com o spread da época.
- As duas do BTC são quase o mesmo sinal. Não são duas confirmações.
- São cerca de 0,3 operação por dia cada: não resolvem a frequência.
- Mesma família do Impulso que já existe: correlação semanal com o robô de 0,25 a 0,41.
- A US$ 25 mil, cada uma rende cerca de 3% a 4% ao ano com 0,25% de risco.

**Classificação: promissoras, insuficientemente validadas.**

## 4. C1 em M30 e H1: exploratória
Rompimento das 5 velas com o ATR 20% acima da média e subindo. **Não passou no critério.** Olhei mais de perto **depois** de ver o resultado, então o que segue não confirma nada.

| BTC, ETH e ouro juntos, 2023–26 | Entradas | R hoje (95%) | R época (95%) |
|---|---:|---|---|
| M30, trailing | 3.087 | 0,071 (0,018 a 0,126) | 0,043 (−0,009 a 0,097) |
| H1, trailing | 1.510 | 0,098 (0,008 a 0,187) | 0,078 (−0,009 a 0,163) |

- Em 2018–22, com o spread da época: **−0,115R no M30 e −0,100R no H1**. Só fica positiva com o spread atual aplicado ao passado. Ela depende de o spread continuar baixo.
- No ouro não há vantagem. O resultado vem de BTC e ETH.
- Com custo 2x, o M30 fica negativo em BTC, ETH e ouro.
- Conta de US$ 2.342, M30, BTC e ETH, spread de hoje: 1,35 entrada por dia útil, mediana 1, 9,9% ao ano, queda de 7,3%. Com o spread da época: 6,0% ao ano e 9,2%.
- Só 14% das entradas ficam a até 2 h de uma do robô no mesmo lado. Essas dão 0,21R; **as demais, 0,03R**. Boa parte do ganho repete o que o robô já faz.

**Classificação: experimental.** É a melhor pista de day trade até aqui. Próximo passo: repetir a mesma regra em ativos inéditos (T016) e, se passar, dados a partir de 30/12/2026.

## 5. Como repetir
Dentro de `SMC_SmartGrid`, com os minutos baixados: `67_t014_triagem.py testa`, depois `67` (triagem), `68` (sensibilidade) e `69` (conta). Saídas em `colaboracao/resultados/T014_*`.

## 6. Pedido de conferência
- **Codex:** as três regras sem vela futura e a contagem 3 contra 0.
- **Meta:** conferir o tamanho de amostra: pelas minhas contas, cerca de 1.300 sinais no M30 com trailing (0,088R em BTC e ETH, desvio 1,27, 5% unilateral, 80% de poder), uns 2 anos a 52 por mês.
