# Histórico de versões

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
