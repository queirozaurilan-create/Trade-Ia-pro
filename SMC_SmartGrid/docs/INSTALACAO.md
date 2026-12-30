# Instalação, teste em demo e VPS

> **V1.60, day trade em demo:** siga o `LEIA-ME.txt` do pacote. Os presets de H1 e H4 citados abaixo ficam arquivados na pasta `Arquivo_H1_H4`.

## 1. Instalar (Windows)
1. No MetaTrader 5: **Arquivo → Abrir Pasta de Dados**.
2. Copie a pasta `MQL5` deste projeto por cima da `MQL5` que aparece. Os arquivos vão para `Experts/SMC_SmartGrid`, `Include/SMC_SmartGrid` e `Scripts/SMC_SmartGrid`.
3. Copie os arquivos de `Presets/Risco_025` para `MQL5/Presets` (no pacote zip eles já estão lá).
   Se havia versão anterior, remova o robô de todos os gráficos antes: versões diferentes não devem rodar juntas.
4. Aperte **F4** (MetaEditor), abra `Experts/SMC_SmartGrid/SMC_SmartGrid_Sniper.mq5` e aperte **F7**. O resultado esperado é *0 errors, 0 warnings*. Se aparecer outra coisa, copie a mensagem e peça a correção antes de usar.

O MetaTrader do celular não roda robôs. Ele só acompanha as posições; o robô precisa de um computador ou VPS com Windows.

## 2. Colocar no gráfico
1. Entre na **conta demo**, de preferência do tipo *hedging* (o grid precisa de várias posições; em *netting* o robô usa entrada única).
2. Abra o gráfico do ativo com o nome da sua corretora (`BTCUSD`, `BTCUSDm`, `XAUUSD`, `XAUUSDm`...). O timeframe do gráfico não importa: os timeframes vêm dos parâmetros.
3. Ligue **Algo Trading** e arraste o robô para o gráfico.
4. Na aba de parâmetros, clique em **Carregar** e escolha o preset. Use um gráfico para cada: `ETH_Pontuacao_H4_R025`, `ETH_Impulso_H1_R025`, `BTC_Pontuacao_H4_R025` e `BTC_Impulso_H1_R025`. O `BTC_DayTrade_M5` é opcional e está em observação.
   **Sem carregar o preset, o robô não abre operação** e o painel mostra "SEM PRESET". Preset antigo, de outro ativo, ou com estratégia ou tempo trocados também não serve.
5. O limite de risco é somado entre os gráficos. Não use `BTC_Impulso_H4` junto com estes.

Por que 0,25% e não 0,5%: [V141_CORRECOES.md](V141_CORRECOES.md).

Se usar só o `BTC_Impulso_H4`: ele abre cerca de 5 operações por mês, cada uma dura em média 3 a 4 dias, e acerta perto de 40% das vezes. **Sequências de 8 a 10 perdas já aconteceram e são normais.** Com risco de 0,5%, pede cerca de US$ 3.500 em conta padrão (veja [RISCO.md](RISCO.md)). Os presets de `Estudo` não têm vantagem comprovada.

## 3. Painel
| Botão | O que faz |
|---|---|
| LIGAR ORDENS / SÓ ANÁLISE | Libera ou suspende novas entradas. O robô **abre em SÓ ANÁLISE**. As posições abertas continuam protegidas |
| GRID (aba POSIÇÃO) | Libera ou suspende novos níveis |
| EMPATE (aba POSIÇÃO) | Leva o stop da cesta ao zero a zero, se o preço permitir |
| FECHAR TUDO; FECHA COMPRA / VENDA / LUCRO | Fecha posições do robô |
| EMERGÊNCIA | Fecha tudo do robô e trava |
| DESTRAVAR (aba POSIÇÃO) | Libera as travas de emergência, drawdown e perdas seguidas. Sem nenhuma dessas travas ativa, libera a ordem pendente de um gráfico que foi fechado |

LIGAR ORDENS, botões de fechar, EMERGÊNCIA e DESTRAVAR pedem **um segundo clique em até 5 segundos**. As travas diária e semanal só saem na virada do período.

**"Confirmando ordem enviada":** uma ordem, deste ou de outro gráfico, está sem resposta da corretora. Ninguém abre outra até conferir; costuma se resolver sozinho em 2 a 3 minutos com internet. Se o gráfico daquela ordem foi fechado, abra-o de novo com o mesmo preset. Se não puder, confira as posições na aba Negociação e use DESTRAVAR. Se o gráfico travou sem fechar, o robô pede um segundo DESTRAVAR em até 60 segundos. Se houver emergência ativa, o primeiro DESTRAVAR libera só a emergência; o segundo, a ordem pendente.

**Contornos no gráfico:** azul = FVG, laranja = Order Block. São referência visual; os presets principais não decidem por eles. Para esconder: `InpShowSMCZones = false`. Para o desenho antigo: `InpCleanZones = false`.

O quadro **Por que não entra** diz por que o robô entrou ou não. Ficar muito tempo em "Sem setup válido" é normal.

## 4. Teste em demo (pelo menos 100 operações; no Impulso H4, cerca de 18 meses)
Use na demo um saldo parecido com o que pretende usar de verdade. Confira:

- [ ] Primeira semana: toda posição aberta tem stop na corretora.
- [ ] O risco da operação (aba POSIÇÃO, "Perda máxima planejada") bate com o perfil.
- [ ] Feche o MetaTrader com cesta aberta e abra de novo: o painel deve reconhecer a cesta.
- [ ] Desligue a internet por 5 minutos com cesta aberta.
- [ ] Observe um dia de CPI, payroll ou FOMC: sem novas entradas na janela.
- [ ] Abra uma posição manual pequena: o robô não pode tocar nela.
- [ ] Mensalmente, rode `tools/analisar.py` e compare com o backtest do mesmo período.

Conta real é decisão sua e manual: só opera com `InpAllowRealAccount = true`. Sugestão de critério mínimo: 100 cestas na demo, expectativa positiva já com custos, drawdown dentro do previsto no Monte Carlo e nenhuma falha técnica em 30 dias.

## 5. VPS
- **VPS Windows** (2 GB de RAM): instale o MT5, repita os passos acima e deixe o terminal aberto. Desative reinícios automáticos do Windows em horário de mercado e ponha o MT5 para abrir com o sistema.
- **VPS da MetaQuotes** (botão direito na conta → *Registrar um servidor virtual*): use *Migrar conta e gráficos*. O painel não é clicável por lá, pois as mudanças exigem nova migração.
- Prefira servidor próximo ao da corretora (na Exness, veja o ping na barra inferior do MT5).
- **Nunca** rode a mesma conta com o robô no computador e no VPS ao mesmo tempo. A proteção contra instância dupla vale dentro de um terminal, não entre dois computadores.

## 6. Onde ficam os registros
Em **Arquivo → Abrir Pasta de Dados → MQL5/Files/SSG**: `*_decisoes.csv` (cada avaliação, com score e motivo), `*_cestas.csv` (cada resultado), `*_eventos.csv` (ordens, stops, travas) e `estado_*.txt` (memória para reinício; não apague com posição aberta).

## O que o robô não detecta sozinho
- **Risco mudado à mão.** O preset confere nome, estratégia e tempo, não o valor do risco. Antes de ligar, veja se `InpRiskPercent` está em 0,25.
- **Ordem muito atrasada.** Se a corretora executar uma ordem mais de 2 minutos depois, sem mostrá-la antes, outro gráfico pode já ter aberto. Depois de queda de internet, confira a aba Negociação.
