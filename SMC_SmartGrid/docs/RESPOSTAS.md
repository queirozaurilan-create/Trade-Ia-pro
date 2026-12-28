# Respostas técnicas e decisões de projeto

Perguntas da seção 34 que são técnicas. Preço, prazo e pagamento não se aplicam aqui.

**SMC sem repintura?** Sim. Só candles fechados, processados uma vez, em ordem. O teste compara os eventos ao longo de 20 dias e após reinício.

**BOS, CHoCH, FVG e Order Blocks?** Regras numéricas em [ESTRATEGIAS.md](ESTRATEGIAS.md).

**Risco máximo da cesta?** Todos os níveis são dimensionados antes da primeira ordem. Veja [RISCO.md](RISCO.md).

**Ordens duplicadas após falha de conexão?** A intenção é gravada em disco antes do envio, com um identificador único. Se a resposta não chega, o robô procura a ordem nas posições, pendentes e histórico, e só considera que falhou após pelo menos 20 segundos conectado. Nunca reenvia no escuro.

**Recuperação após reinicialização?** Arquivo de estado com verificação de integridade e cópia de segurança, conferido com as posições reais. Se o arquivo se perder, a cesta é adotada, protegida até fechar e nada novo é aberto nesse meio-tempo.

**Notícias no backtest?** CSV exportado do calendário do próprio MT5, pois o testador não acessa o calendário.

**Dados de ticks reais?** Não. Usei velas reais de 1 minuto da Binance. Os ticks reais dependem da sua corretora, no Strategy Tester.

**Testes de robustez?** Período guardado fora da amostra e custos de 1× a 2×, com preços reais ([TESTES.md](TESTES.md)). Monte Carlo e retirada das melhores cestas estão em `tools/analisar.py`. O walk-forward de otimização deve ser feito no Strategy Tester.

**Código-fonte completo e dependências?** Código completo, sem dependência externa. Python é opcional, só para análise.

## Pontos da especificação que pediram ajuste
| Pedido | Decisão |
|---|---|
| Score único de 100 pontos | Componentes obrigatórios por estratégia; o modo literal continua disponível |
| Bancas de US$ 10 a 200 | Bloqueadas em conta padrão, pois o lote mínimo quebraria o limite de risco. Use conta cent |
| Scalping em M1 | Disponível, mas o spread costuma consumir o alvo: no simulador foi um dos bloqueios mais frequentes |
| Conta netting | Funciona com entrada única; o grid exige hedging |
| "Boa frequência" | O robô não força entradas. O perfil muda a frequência |
| Presets "fundamentados nos testes" | Os testes reais definiram os timeframes e desligaram o Breakout. Só o `BTC_Impulso_H4` foi positivo em dados intocados, com vantagem pequena |
| M5 como timeframe principal | Reprovado nos testes. O padrão passou a ser H4, com a estratégia Impulso |

## Limitações
- Um robô por ativo e por conta. Dois computadores na mesma conta não se enxergam.
- O volume de BTC e ouro é de ticks, não de contratos negociados.
- O calendário depende dos servidores da MetaQuotes. Fora do ar, novas entradas são bloqueadas (configurável).
- Correlação entre BTC e ouro não é modelada; o limite de risco simplesmente soma os dois.

## Sugestões para uma próxima versão
1. Remover do código as estratégias desligadas, se você concordar: a maior parte dos 223 parâmetros sairia junto.
2. Avaliar o Impulso em outros ativos de tendência, como o Ethereum.
