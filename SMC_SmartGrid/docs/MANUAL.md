# Manual de configuração, painel e emergência

Instalar: [INSTALACAO.md](INSTALACAO.md). Todos os parâmetros: [PARAMETROS.md](PARAMETROS.md). Cada bloqueio: [CODIGOS_DE_BLOQUEIO.md](CODIGOS_DE_BLOQUEIO.md).

## 1. Configuração
**Para usar na demo não é preciso mudar nada:** carregue o preset e confira `InpRiskPercent = 0.25`.

| Preset | Situação |
|---|---|
| ETH_Pontuacao_H4_R025, ETH_Impulso_H1_R025, BTC_Pontuacao_H4_R025, BTC_Impulso_H1_R025 | Candidatos à demo |
| XAU_Pontuacao_H4_R025 | Opcional: com US$ 2.300 quase nunca abre |
| BTC_DayTrade_M5 | Observação: **não aprovado** |
| Risco_050 | Não usar agora: na simulação a trava parou a conta |
| Estudo (M1, M5, M15, SmartGrid, Conservative, Moderate, Aggressive) | Só pesquisa no Testador: **sem vantagem comprovada** |

**O que não mexer:** `InpAllowRealAccount` (falso), `InpRiskPercent`, `InpMaxDailyLossPercent` (2), `InpMaxWeeklyLossPercent` (4), `InpEnableSmartGrid` (falso), magic, estratégia e tempos gráficos. Mudou a estratégia ou o tempo: o robô recusa o preset. Mudou o risco: ele **não percebe**.

**O que pode mexer sem afetar as operações:** `InpShowSMCZones`, `InpCleanZones`, cores e posição do painel.

A trava de queda dos presets é de 15%. A sua regra de parar e reavaliar em **10%** é manual: acompanhe "Drawdown atual / máximo" na aba CONTA.

## 2. Painel
- **PAINEL:** estratégia, tendência por tempo, regime, pontuação, risco e última decisão.
- **GRID:** cesta aberta, perda máxima planejada, próximo nível.
- **CONTA:** saldo, lucro da semana, do mês e acumulado, margem, queda, risco disponível, spread, ATR, ADX, próxima notícia, **última entrada** e último bloqueio.
- **STATS:** acerto, fator de lucro, expectativa, sequência de perdas.

"Última entrada" mostra estratégia, lado e hora desde que o robô foi ligado; depois de reiniciar volta a "-". O histórico completo fica em `MQL5/Files/SSG`.

Fechar, EMERGENCY e RESET LOCK pedem segundo clique em 5 segundos. O robô só mexe nas posições com o magic dele.

## 3. Mensagens que pedem atenção
| Painel | O que fazer |
|---|---|
| SEM PRESET | F7, Carregar, preset desta versão e deste ativo |
| Lote mínimo excede o risco | Normal com banca pequena. Não aumente o risco |
| Confirmando ordem enviada | Espere 2 a 3 minutos com internet. Veja a seção 4 |
| Aguardando histórico de dados | Internet, histórico ou memória compartilhada fora do ar. Entradas suspensas até voltar |
| Estado recuperado parcialmente | Há posição do robô sem registro. Ele mantém o stop e não abre outra até ela fechar |

## 4. Emergência
**Parar tudo agora:** botão EMERGENCY, dois cliques. Fecha as posições do robô e trava todos os gráficos. Se o painel não responder: aba Negociação do MT5, feche à mão e desligue **Algo Trading**. Pelo celular também dá para fechar posições.

**Caiu a internet, a luz ou o Windows reiniciou**
1. As posições continuam com o stop na corretora.
2. Abra o MT5, espere conectar e veja a aba **Negociação**: toda posição do robô precisa ter stop.
3. Posição sem stop: o robô tenta pôr ou fechar. Se em 1 minuto não resolver, feche à mão.
4. Reabra os mesmos gráficos com os mesmos presets. Não apague `MQL5/Files/SSG`.

**"Confirmando ordem enviada" que não some**
1. Reabra o gráfico daquela ordem com o mesmo preset e espere 3 minutos.
2. Se não puder, confira na aba Negociação e no Histórico se a ordem abriu.
3. Só depois use RESET LOCK. Com emergência ativa, o primeiro libera a emergência; o segundo, a ordem.

**Trava de perda diária ou semanal:** espere o novo dia ou semana. **Trava de queda ou 10% de queda:** pare, guarde a pasta `MQL5/Files/SSG` e reavalie antes do RESET LOCK.

**Voltar à versão anterior:** com o robô sem posição, remova-o dos gráficos, copie de volta a pasta `MQL5_ANTIGA` e carregue os presets daquela versão.
