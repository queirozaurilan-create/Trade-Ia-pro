# Histórico de versões

## V1.78 (31/12/2026): virada do dia e da semana à prova de falha, só demo

Rodada 2 do Codex na T046. Estratégia, risco e limites não mudaram.

- **Virada do dia e da semana:** grava a referência, solta a trava e só então grava a data, um gráfico de cada vez. Antes soltava a trava primeiro, e uma leitura que falhasse parecia dia novo. Isso já existia antes da V1.76.
- **Enquanto a virada não termina**, nenhuma operação abre, em todos os presets.
- **Pico** do dia, da sessão e da conta só sobe, mesmo com dois gráficos gravando juntos. Pico da sessão não gravado impede abertura.
- **Queda no meio da troca de sessão:** a referência já gravada é aproveitada.
- **Cotação mais de 30 min à frente do relógio do servidor** não vira dia, semana nem sessão.

## V1.77 (31/12/2026): correção da trava por sessão, só demo

Três falhas achadas pelo Codex na V1.76 (T046), confirmadas e corrigidas. Estratégia, risco e limites não mudaram.

- **Trava própria da sessão (código 32).** Antes ela dividia o código 16 com a proteção diária, e um gráfico por sessão podia soltar a trava de um gráfico por dia. Agora a diária só solta na virada do dia.
- **Trava deixada por versão antiga** fica até a virada do dia. Antes era solta na primeira abertura.
- **Leitura que falha** não parece mais sessão nova. Sem a referência da sessão conferida, o robô não abre operação.
- **Troca de sessão em passos seguros:** grava a referência inteira e só depois solta a trava. Queda no meio é refeita.
- **Relógio:** a marca da sessão é a hora UTC em que ela começou e só anda para a frente.

## 1.76 — 31/12/2026
Detalhes: [docs/V176_RESULTADO.md](docs/V176_RESULTADO.md).

- `InpProfitLockScope`: proteção do lucro por dia ou por sessão. Por sessão no `BTC_Fogo_GRID`; por dia nos outros, como antes.

## 1.75 — 31/12/2026
Detalhes: [docs/V175_RESULTADO.md](docs/V175_RESULTADO.md).

- `InpRefineMaxRunATR`: folga da confirmação do M1. 1,2 no `BTC_Fogo_GRID`; 0,8 nos outros, como antes.

## 1.74 — 30/12/2026
Teste de fogo com US$ 30, só demo. Detalhes: [docs/V174_RESULTADO.md](docs/V174_RESULTADO.md).

- Presets `BTC_Fogo_30` e `BTC_Fogo_Video_30`: 10% por operação, para em 50% de queda.
- Preset `BTC_Fogo_GRID`: grid ligado, 3% por cesta, filtro 60, para demo de US$ 300 ou mais.
- `InpRiskPercent` aceita até 10 (antes, 5).

## 1.73 — 30/12/2026
Segunda revisão de Codex e Meta. Detalhes: [docs/V173_RESULTADO.md](docs/V173_RESULTADO.md).

- Sinal do vídeo em espera cai se a pernada acabar.
- FECHAR e EMERGÊNCIA funcionam sem estado carregado e só confirmam quando a posição some.

## 1.72 — 30/12/2026
Pontos da revisão do Codex. Detalhes: [docs/V172_RESULTADO.md](docs/V172_RESULTADO.md).

- Sinal do vídeo em espera cai se a estrutura deixar de valer.
- EMERGÊNCIA e FECHAR POSIÇÕES funcionam mesmo sem estado gravado.
- Importação antiga confere todos os valores antes de terminar.

## 1.71 — 30/12/2026
Revisão para o teste na demo. Detalhes: [docs/V171_RESULTADO.md](docs/V171_RESULTADO.md).

- Corrigido: a regra do vídeo perdia a entrada quando o MT5 atrasava os indicadores.
- Corrigido: a importação de dados antigos podia ficar pela metade (T044).

## 1.70 — 30/12/2026
Regra do vídeo dentro do robô, experimental e nunca medida. Presets antigos decidem igual à V1.48. Detalhes: [docs/V170_RESULTADO.md](docs/V170_RESULTADO.md).

- Motor J: M15 dá o lado, recuo de 50% no M5, CHoCH com força no M1.
- Presets BTC_Regra_Video e XAU_Regra_Video.
- Etapa da regra no painel e níveis de Fibonacci no gráfico.

## 1.68 — 30/12/2026
Os dados antigos usados são exatamente os que o usuário confirmou. Presets antigos decidem igual à V1.48. Detalhes: [docs/V168_RESULTADO.md](docs/V168_RESULTADO.md).

- Arquivo e variáveis antigos entram pela cópia feita na pergunta, sem nova leitura.
- Falha de leitura no clique não decide nada: tenta de novo.

## 1.67 — 30/12/2026
A resposta sobre dados antigos vale só para o que foi mostrado. Presets antigos decidem igual à V1.48. Detalhes: [docs/V167_RESULTADO.md](docs/V167_RESULTADO.md).

- Arquivo de outro servidor não deixa marca de ordem pendente.
- Aviso de posição sem stop durante a pergunta.
- Conferência do histórico inclui tipo, hora e volume.

## 1.66 — 30/12/2026
Dados de versão antiga só valem com a resposta do usuário. Presets antigos decidem igual à V1.48. Detalhes: [docs/V166_RESULTADO.md](docs/V166_RESULTADO.md).

- Botões É MINHA CONTA e COMEÇAR DO ZERO quando há estado até a V1.61 que parece ser desta conta.
- Conferência do histórico antes do envio inclui valores e saldo.

## 1.65 — 30/12/2026
Últimos pontos de Codex e Meta. Presets antigos decidem igual à V1.48. Detalhes: [docs/V165_RESULTADO.md](docs/V165_RESULTADO.md).

- Estado de versão sem a marca do servidor nunca libera entrada sozinho.
- Histórico conferido de novo na vez de enviar a ordem.

## 1.64 — 30/12/2026
Falhas apontadas por Codex e Meta na V1.63. Presets antigos decidem igual à V1.48. Detalhes: [docs/V164_RESULTADO.md](docs/V164_RESULTADO.md).

- Conta e servidor conferidos também para mover stop, fechar e apagar ordem.
- Conta trocada com o robô ligado: ele para e não grava nada até ser recarregado.
- Estado de versão antiga só é aproveitado se o saldo reconstruído bater.
- Histórico relido antes de cada abertura.

## 1.63 — 30/12/2026
Segunda conferência do Codex. Presets antigos decidem igual à V1.48. Detalhes: [docs/V163_RESULTADO.md](docs/V163_RESULTADO.md).

- Conta e nome inteiro do servidor conferidos em cada envio; dois servidores com a mesma marca não dividem estado.
- Arquivo e variáveis de versão antiga precisam de prova separada.
- Diferenças de saldo aceitas mantêm a ordem de chegada.

## 1.62 — 30/12/2026
Falhas apontadas por Codex, Meta e Copilot. Presets antigos decidem igual à V1.48. Detalhes: [docs/V162_RESULTADO.md](docs/V162_RESULTADO.md).

- Travas, quedas e estado separados por conta **e servidor**; estado antigo só é aproveitado com prova de que é desta conta.
- Até quatro diferenças de saldo aceitas ficam guardadas em separado.
- Conta e servidor conferidos em toda tentativa de abertura.
- Mudar o risco nos parâmetros, ou ligar o grid, pede LIGAR ORDENS de novo.
- Gráfico e painel dizem quando o Fibonacci é só desenho e quando o grid só coube uma posição.

## 1.61 — 30/12/2026
Falhas apontadas pelo Codex na V1.60. Presets antigos decidem igual à V1.48. Detalhes: [docs/V161_RESULTADO.md](docs/V161_RESULTADO.md).

- GRID OFF cancela também o sinal de grid que esperava o gatilho.
- Conta e servidor conferidos antes de cada nível novo e de cada envio.
- Risco conferido no preço de cada tentativa; se passar do permitido, a ordem não sai.
- Fibonacci não entra depois de o preço furar a origem da pernada.

## 1.60 — 30/12/2026
Versão operacional para demo. **Nenhum motor de day trade com lucro comprovado.** Presets antigos decidem igual à V1.48. Detalhes: [docs/V160_RESULTADO.md](docs/V160_RESULTADO.md).

- Presets de day trade BTC e ouro com GRID OFF, GRID ON e M1; sem limite diário de operações; risco de 1% por operação ou pela cesta inteira.
- Motor Fibonacci 61,8%, experimental.
- Meta, proteção de lucro e perda máxima do dia em dinheiro.
- Painel e gráfico novos; três modos de desenho; diagnóstico de cada sinal em CSV.
- Ordens ligadas valem só para a mesma versão, preset, conta e servidor.
- Aviso de registro sem a marca comum também proíbe entrada (T032).

## 1.53 — 30/12/2026
Falhas apontadas pelo Codex e pela Meta. **Entradas, saídas e risco iguais aos da V1.48.** Detalhes: [docs/V153_RESULTADO.md](docs/V153_RESULTADO.md).

- Saldo e histórico conferidos sem depender da ordem em que os registros chegam; nada é contado duas vezes.
- Aviso em um gráfico proíbe entrada em todos até conferir.
- Ordens ligadas valem só para a mesma versão e o mesmo preset.
- Painel: último sinal, grid, saldo, acumulado, semana, posições e estado da conferência na primeira aba.

## 1.52 — 29/12/2026
Segunda falha apontada pelo Codex. **Entradas, saídas e risco iguais aos da V1.48.** Detalhes: [docs/V152_RESULTADO.md](docs/V152_RESULTADO.md).

- Registro avisado pelo MT5 que ainda não está no histórico bloqueia novas entradas até aparecer ou até DESTRAVAR com dois cliques.

## 1.51 — 29/12/2026
Falha apontada pelo Codex. **Entradas, saídas e risco iguais aos da V1.48.** Detalhes: [docs/V151_RESULTADO.md](docs/V151_RESULTADO.md).

- Depósito do mesmo valor de uma perda não a esconde mais das travas; saque do mesmo valor de um lucro também aparece.
- O histórico é conferido a cada negócio e a cada minuto, mesmo com o saldo igual.

## 1.50 — 29/12/2026
Segunda revisão da T025 (Codex). **Entradas, saídas e risco iguais aos da V1.48.** Detalhes: [docs/V150_RESULTADO.md](docs/V150_RESULTADO.md).

- Operação cuja saída demora a aparecer no histórico espera o tempo que for. Só DESTRAVAR, com dois cliques, libera sem resultado.
- Saldo que o histórico não explica bloqueia entradas em vez de ser aceito depois de 10 segundos.
- Queda do robô no meio do ajuste de depósito ou saque não estraga mais as referências de risco.

## 1.49 — 29/12/2026
Correção da T025 e painel novo. **Entradas, saídas e risco iguais aos da V1.48.** Detalhes: [docs/V149_RESULTADO.md](docs/V149_RESULTADO.md).

- Resultado da operação só é contado com o histórico completo; até lá fica pendente e gravado, sem novas entradas. Antes, uma perda podia ser registrada como ganho.
- Parte da operação fechada com resultado ilegível por 15 segundos: fecha o resto, porque o stop financeiro estaria cego.
- Depósito e saque: uma leitura só; se falhar, nada é aplicado. Antes, uma falha momentânea podia virar perda falsa e travar.
- Painel menor, em cor neutra, com a direção de D1 a M5 e o motivo de não entrar já na abertura.
- O robô abre em **SÓ ANÁLISE**. Ordens só depois de dois cliques em LIGAR ORDENS (`InpStartInAnalysis`).

## 1.48 — 29/12/2026
Revisão de engenharia da missão. **Entradas, saídas e risco iguais aos da V1.44.** Detalhes: [docs/V148_RESULTADO.md](docs/V148_RESULTADO.md).

- Saldo mudou e o histórico não pode ser lido: o robô suspende entradas até conferir. Antes, depois de 10 segundos, um saque podia virar perda falsa (e travar) e um depósito, lucro falso.
- Registro ilegível no resultado da cesta e nas estatísticas: refaz a conta em vez de fechar incompleta.
- Painel, aba CONTA: última entrada (estratégia, lado e hora).
- Manual, relatório de segurança, relatório de desempenho e as 15 respostas.

## 1.47 — 29/12/2026
Segunda rodada da auditoria T011 do Codex. **Entradas, saídas e risco iguais aos da V1.44.** Detalhes: [docs/V147_RESULTADO.md](docs/V147_RESULTADO.md).

- Registro ilegível no histórico, na lista de ordens ou na de posições conta como conferência incompleta: a ordem continua pendente.
- Gráfico que parou sem fechar: o RESET LOCK avisa e pede outro em até 60 segundos.
- Se esse gráfico voltar a rodar, a marca da ordem volta até ele conferir.

## 1.46 — 29/12/2026
Substitui a V1.45 antes de qualquer instalação. Corrige a auditoria T011 (Codex e Copilot). **Entradas, saídas e risco iguais aos da V1.44.** Detalhes: [docs/V146_RESULTADO.md](docs/V146_RESULTADO.md).

- RESET LOCK não apaga mais a marca de ordem de um gráfico que pode estar ativo: falha de leitura ou hora atrasada contam como ativo.
- Histórico fora do ar não vira mais "ordem perdida": o robô espera 2 minutos seguidos com internet e histórico no ar.
- RESET LOCK com emergência ativa libera só a emergência; a ordem pendente pede outro RESET.
- Preset conferido pelo nome completo, pela estratégia e pelo tempo, não só pelo começo do nome.

## 1.45 — 29/12/2026
Autorizada pelo dono, só para demo. **Entradas, saídas e risco iguais aos da V1.44.** Detalhes: [docs/V145_RESULTADO.md](docs/V145_RESULTADO.md).

- Trava de emergência não se perde mais quando dois gráficos gravam juntos ou o MT5 falha ao ler ou gravar (C001 r3).
- Travas, risco e margem conferidos de novo com a vez de enviar na mão, também em grid e pirâmide.
- Sem preset do ativo certo, o robô não abre operação. Presets antigos precisam ser trocados pelos da V1.45.
- Com uma ordem sem confirmação em qualquer gráfico, ninguém abre outra até ela ser conferida.
- FVG e Order Blocks limpos: só contorno, no máximo 2 de cada, os mais próximos do preço.
- Alvo financeiro (TP_MONEY), que nunca funcionou, agora é recusado ao iniciar.

## 1.44 — 29/12/2026
Quarta leva da auditoria do Codex. Entradas, saídas, risco e presets iguais.

- Depois de reiniciar o computador, um gráfico não descarta mais o risco publicado por outro cuja ordem ainda não apareceu.
- Prazo da reserva sem posição visível: de 120 s para 600 s.

## 1.43 — 29/12/2026
Terceira leva da auditoria do Codex. Entradas, saídas, risco e presets iguais aos da V1.42.

- A reserva de risco de um gráfico não depende mais da hora do Windows.
- Enquanto uma ordem está sem confirmação, a reserva é renovada; antes, podia vencer em 120 s.
- Extrato por operação na simulação conjunta, com spread, deslize e swap separados.

## 1.42 — 29/12/2026
Segunda rodada das auditorias do Codex e da Meta AI ([docs/V142_CUSTO_REAL.md](docs/V142_CUSTO_REAL.md)). Entradas, saídas, risco e presets iguais aos da V1.41.

- Trava entre gráficos usa o tempo desde que o Windows ligou: acertar o relógio não a libera mais.
- Simulação conjunta com spread da época e deslize; swap sem preço futuro; ordem dos ativos testada.
- Escala do ETH corrigida nos preços de março de 2018 a julho de 2019 (o arquivo público vem dividido por 10).

## 1.41 — 29/12/2026
Correções da auditoria T001 do Codex ([docs/V141_CORRECOES.md](docs/V141_CORRECOES.md)). Nenhuma regra de entrada ou saída mudou.

- Trava entre gráficos refeita: hora e dono em um só valor, tomada atômica e posse conferida logo antes do envio.
- Presets novos em `Presets/Risco_025`, com 0,25% por operação. Os de 0,5% continuam iguais.
- Fiscal dos testes passa a cobrir todos os magics do robô; simulação de todos os gráficos na mesma conta.
- Números corrigidos na pesquisa: deslize do Impulso H1 e sorteio de sequências.

## 1.40 — 29/12/2026
Pesquisa de tempos menores ([docs/V140_RESULTADO.md](docs/V140_RESULTADO.md)).

- Módulo H, Day trade M15/M5, para BTC: experimental, desligado por padrão, magic 260400 e risco de 0,25% no preset.
- Nenhuma das outras estratégias de M1 a H1 passou nas provas.
- Estratégias da V1.30 sem mudança.

## 1.30 — 29/12/2026
Mais retorno no mesmo robô ([docs/V130_RESULTADO.md](docs/V130_RESULTADO.md)).

- Impulso em H1 com filtro da EMA 50 do H4, para rodar ao lado da Pontuação H4 em BTC e ETH.
- Entrada por recuo em M15 e limite de spread em ATR, somente para estudo.
- Teste novo com dois gráficos do mesmo ativo. Valores padrão e presets da V1.20 não mudaram.

## 1.20 — 29/12/2026
Sistema de pontuação do indicador Pine v6 ([docs/PONTUACAO_RESULTADO.md](docs/PONTUACAO_RESULTADO.md)).

- **Nova estratégia G, Pontuação (H4)**, desligada por padrão e experimental: use somente em demo.
- ETHUSD aceito como ativo, com as regras de mercado 24 horas do BTC.
- Presets `BTC`, `ETH` e `XAU_Pontuacao_H4`, e a versão original em `Presets/Estudo`.
- O Impulso e os valores padrão não mudaram. Os presets da V1.10 continuam funcionando.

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
