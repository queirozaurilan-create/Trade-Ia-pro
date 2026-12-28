# Histórico de versões

## 1.10 — 28/12/2026
Resposta ao parecer técnico ([docs/PARECER_RESPOSTA.md](docs/PARECER_RESPOSTA.md)).

- **Nova estratégia F, Impulso (BTC H4)**, a única que passou em dados intocados. Passa a ser o padrão.
- As cinco estratégias anteriores vêm desligadas; os 14 presets antigos foram para `Presets/Estudo`.
- Simulador corrigido: stop e alvo são executados no nível. Os números da V1.00 estavam piores do que deveriam.
- Simulador com spread variável, slippage, swap e caminho pessimista. Testes de sobrevivência sem rearmar a trava.
- `analisar.py` com Sharpe, Sortino, fator de recuperação, sequências, MFE/MAE, ano, trimestre e curva de saldo.
- Pasta `pesquisa/` com o laboratório de entradas.

**Quem usava a V1.00:** os valores padrão mudaram. Recarregue o preset depois de atualizar, com o robô sem posição aberta.

## 1.00 — 28/12/2026
Primeira versão completa.

- Cinco estratégias (Scalping, Trend, Smart Grid, Breakout, Reversal), regime de mercado e score explicável.
- Smart Grid em cinco modos, com stop global, break-even, trailing e overlap; pirâmide a favor da tendência.
- Risco por operação, cesta, dia, semana e drawdown, compartilhado entre os gráficos da conta.
- Recuperação após reinício, painel com 4 abas, 14 presets, registros em CSV.

- Presets em timeframes maiores e Breakout desligado, por causa dos testes com preços reais.

Erros encontrados pelos testes e corrigidos antes da entrega:

- Saque ou depósito durante o dia era lido como prejuízo ou lucro e podia acionar as travas. Agora as referências são ajustadas na mesma proporção.
- Com uma trava ativa, o painel continuava mostrando a decisão anterior. Agora mostra a trava e o que fazer.
