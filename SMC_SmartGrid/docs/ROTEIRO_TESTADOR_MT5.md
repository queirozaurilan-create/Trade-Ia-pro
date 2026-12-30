# Roteiro: Testador do MT5 com ticks reais

Só o seu computador pode fazer esta parte. Não envia ordem de verdade: o Testador é uma simulação dentro do MT5.

1. MT5 aberto na conta **demo**, com o pacote V1.68 copiado. Aperte **Ctrl+R**.
2. Preencha:

| Campo | Valor |
|---|---|
| Robô | SMC_SmartGrid_Sniper |
| Ativo e tempo | BTCUSDm, M5 |
| Período | 01/09/2026 a 30/11/2026 |
| Modelagem | **Cada tick baseado em ticks reais** |
| Atraso | Atraso aleatório |
| Depósito | 300 USD, alavancagem igual à da sua conta |
| Otimização | Desabilitada |

3. Aba Parâmetros: botão direito, **Carregar**, `DayTrade_Demo/BTC_DayTrade_GRID_OFF.set`. Clique em Iniciar. Depois repita com `BTC_DayTrade_GRID_ON.set`.
4. Repita com XAUUSDm e `XAU_DayTrade_GRID_OFF.set`. **Zero ou quase zero operações no ouro é o esperado** com US$ 300.
5. Repita o do BTC com **Visualizar** marcado, só alguns dias, e tire uma foto do painel.

**Mande:** a foto da aba Backtest de cada teste (qualidade do histórico, operações, fator de lucro, queda), a do painel e a aba Diário se aparecer erro em vermelho.

**Para que serve:** ver se o robô funciona no MT5 como no simulador. O resultado pode ser prejuízo; esses presets não têm estratégia aprovada.
