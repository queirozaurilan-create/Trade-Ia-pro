# Manual de configuração, painel e emergência

Instalar: [INSTALACAO.md](INSTALACAO.md). Todos os parâmetros: [PARAMETROS.md](PARAMETROS.md). Cada bloqueio: [CODIGOS_DE_BLOQUEIO.md](CODIGOS_DE_BLOQUEIO.md).

## 1. Configuração
Todos os presets de day trade são **experimentais, só demo** ([resultado](V160_RESULTADO.md)).

| Preset (pasta DayTrade_Demo) | Para que serve |
|---|---|
| BTC_DayTrade_GRID_OFF, XAU_DayTrade_GRID_OFF | Uma posição por vez. Vários motores SMC. Perdeu na simulação |
| BTC_DayTrade_GRID_ON, XAU_DayTrade_GRID_ON | Até 3 posições, 1% de risco no total |
| BTC_Regra_Video, XAU_Regra_Video | Regra do vídeo, uma posição por vez. **Comece por este**. Nunca medida ([V175](V175_RESULTADO.md)) |
| BTC_Rapido_M1, XAU_Rapido_M1 | Entradas em M1. O que mais perdeu na simulação |

Use **um** preset por ativo. Dois juntos dobram a exposição.

| Parâmetro | Vem | O que faz |
|---|---|---|
| InpRiskPercent, InpBasketRiskPercent | 1 | Risco por operação e da cesta inteira |
| InpMaxGridPositions | 3 | Máximo de posições no grid |
| InpDailyTargetMoney | 0 | Para no dia ao ganhar esse valor em dólar |
| InpDailyProtectMoney | 0 | Depois de ganhar esse valor, para se devolver 40% do pico |
| InpDailyLossMoney | 0 | Para no dia ao perder esse valor |
| InpMaxDailyLossPercent, Weekly, Drawdown | 3, 5, 10 | Perda máxima do dia, da semana e queda total |
| InpRefineMaxRunATR | 0,8 | Quanto o preço pode andar, em ATR, sem o M1 confirmar. 1,2 no `BTC_Fogo_GRID` |
| InpCommissionPerLot | 0 | Comissão da corretora por lote, ida e volta. **Preencha se a sua conta cobra** |
| InpVisualMode | 1 | 0 Limpo, 1 SMC essencial, 2 SMC completo |

**O que não mexer:** `InpAllowRealAccount` (falso), estratégia, tempos gráficos, magic. Não aumente o risco para compensar perda.

## 2. Painel
O robô abre em **SÓ ANÁLISE**. No testador do MT5 ele opera sem clique.

| Botão | Efeito |
|---|---|
| LIGAR ORDENS (2 cliques) | Autoriza ordens. Vale para esta versão, preset, conta, servidor e números de risco. Mudou um deles, volta sozinho para SÓ ANÁLISE. Se algo estiver errado, recusa e diz por quê |
| PAUSAR / RETOMAR | Não abre nada novo; continua cuidando do que está aberto. RETOMAR é um clique |
| SOMENTE ANÁLISE | Tira a autorização. O que está aberto continua com stop e saída |
| GRID ON / OFF | Liga ou desliga novas posições de grid. Ligar com as ordens ligadas pede LIGAR ORDENS de novo. No preset GRID OFF ele avisa para carregar o GRID ON |
| FECHAR POSIÇÕES (2 cliques) | Fecha as posições do robô neste gráfico |
| EMERGÊNCIA (2 cliques) | Fecha tudo do robô e trava todos os gráficos |

- **PAINEL:** saldo, patrimônio, lucro, acerto, risco, tendência, último sinal, motor, grid, conexão, conferência do saldo e o motivo de não entrar.
- **POSIÇÃO:** operação aberta, fechar por lado, modo do desenho e DESTRAVAR.
- **SINAIS:** quantos sinais apareceram, entraram e foram recusados hoje, e por quê.
- **CONTA** e **HISTÓRICO:** limites, margem, acerto, fator de lucro e sequência de perdas.

Cada sinal fica em `_sinais.csv`, em Arquivo > Abrir Pasta de Dados > MQL5 > Files > SSG. Abre no Excel. No Testador ele vai para a pasta comum do MT5.

Fechar, EMERGÊNCIA e DESTRAVAR pedem segundo clique em 5 segundos. O robô só mexe nas posições com o magic dele.

### O que cada desenho quer dizer
| No gráfico | Significa |
|---|---|
| Caixa azul (FVG, FVG + OB) ou laranja (OB) | Zona viva que o motor está acompanhando. **É candidata, não é entrada.** Some quando perde a validade |
| Caixa verde ou vermelha com "• sinal de compra" ou "• sinal de venda" | **A zona que o motor usou** no sinal. Passe o mouse para ver a estratégia e o motivo |
| BOS, CHoCH | Rompimentos do tempo de entrada. Com "i" = estrutura interna |
| LIQ tracejado e "× LIQ" | Liquidez ainda não tomada e já tomada |
| Fib | Nível da pernada que o motor calcula. **"(só desenho)" = o motor de Fibonacci está desligado e não abre ordem** |

## 3. Mensagens que pedem atenção
| Painel | O que fazer |
|---|---|
| SEM PRESET | F7, Carregar, preset desta versão e deste ativo |
| Lote mínimo excede o risco | Normal com banca pequena. Não aumente o risco |
| HISTORICO_PENDENTE (aba Experts) | A operação fechou, mas o MT5 ainda não mostrou o resultado. Entradas esperam. Se passar de alguns minutos, confira o Histórico do MT5 e use DESTRAVAR |
| O saldo mudou e o histórico não diz por quê | Confira a conta. Se estiver certa, use DESTRAVAR; a diferença conta como resultado |
| Confirmando ordem enviada | Espere 2 a 3 minutos com internet. Veja a seção 4 |
| Conferindo se o estado da versão anterior é desta conta | Só na primeira vez depois de atualizar. Espere até 30 segundos |
| ESTADO_DE_OUTRA_CONTA (aba Experts) | O robô não conseguiu provar que as travas guardadas são deste servidor. Não usou nem apagou. Confira perdas do dia e da semana antes de ligar ordens |
| Já existe neste MT5 o estado de outro servidor com a mesma marca | Muito raro. Use outra instalação do MT5 para essa conta |
| Há um gráfico com versão antiga do robô | Remova o robô de todos os gráficos e carregue a mesma versão em todos |
| Aguardando histórico de dados | Internet, histórico ou memória compartilhada fora do ar. Entradas suspensas até voltar |
| Estado recuperado parcialmente | Há posição do robô sem registro. Ele mantém o stop e não abre outra até ela fechar |

## 4. Emergência
**Parar tudo agora:** botão EMERGÊNCIA, dois cliques. Fecha as posições do robô e trava todos os gráficos. Se o painel não responder: aba Negociação do MT5, feche à mão e desligue **Algo Trading**. Pelo celular também dá para fechar posições.

**Caiu a internet, a luz ou o Windows reiniciou**
1. As posições continuam com o stop na corretora.
2. Abra o MT5, espere conectar e veja a aba **Negociação**: toda posição do robô precisa ter stop.
3. Posição sem stop: o robô tenta pôr ou fechar. Se em 1 minuto não resolver, feche à mão.
4. Reabra os mesmos gráficos com os mesmos presets. Não apague `MQL5/Files/SSG`.

**"Confirmando ordem enviada" que não some**
1. Reabra o gráfico daquela ordem com o mesmo preset e espere 3 minutos.
2. Se não puder, confira na aba Negociação e no Histórico se a ordem abriu.
3. Só depois use DESTRAVAR. Com emergência ativa, o primeiro libera a emergência; o segundo, a ordem.

**Trava de perda diária ou semanal:** espere o novo dia ou semana. **Trava de queda ou 10% de queda:** pare, guarde a pasta `MQL5/Files/SSG` e reavalie antes do DESTRAVAR.

**Voltar à versão anterior:** com o robô sem posição, remova-o dos gráficos, copie de volta a pasta `MQL5_ANTIGA` e carregue os presets daquela versão.
