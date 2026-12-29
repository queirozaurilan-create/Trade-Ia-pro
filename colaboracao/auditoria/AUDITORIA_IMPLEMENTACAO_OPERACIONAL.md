# Auditoria da implementação operacional

Código: V1.48 (`bfe7ee4`), sem nenhuma alteração. Medições da T024, registradas antes em `84358cf`. Simulador próprio com preços de minuto da Exness; **não é o Testador do MT5**. Resultados completos: `colaboracao/resultados/T024_pedido_original.txt` e `.csv`. Caminhos de código abaixo partem de `SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/`.

**R** é o valor arriscado: −0,05R é perder, em média, 5% do que se arriscou.

## Resposta curta
1. **A leitura do SMC está certa.** O robô não confunde BOS, CHoCH nem FVG.
2. **As estratégias SMC originais perdem também com os preços certos**, em M1, M5 e M15, nos três ativos e nos dois períodos. Tirar filtros não resolve.
3. **Não achei erro de sinal nas estratégias em uso.** Achei um defeito no meu **simulador**, que é otimista com as estratégias SMC, e problemas de projeto e de registro listados abaixo.

## 1. O pedido original, agora com os preços da Exness
A, B, D e E ligadas, M5 com refino M1, confirmação M15 e tendência H1, BTC, ETH e ouro juntos. O grid (C) ficou fora por ordem do dono.

| Configuração | 2023–nov/26 (95%) | Por dia | 2018–22 (95%) |
|---|---|---:|---|
| **Original em M5** | **−0,056R** (−0,078 a −0,033) | 6,6 | **−0,092R** (−0,129 a −0,057) |
| Sem filtro de sessão | −0,070R | 10,4 | −0,107R |
| Sem filtro de spread e custo | −0,100R | 9,2 | −0,267R |
| Sem refino em M1 | −0,063R | 7,2 | −0,092R |
| Sem nota mínima | −0,054R | 7,0 | −0,083R |
| Sem breakeven, parcial, trailing e saídas por estrutura | −0,067R | 5,9 | −0,118R |
| Em M15 (refino M5, H1, H4) | −0,029R (−0,057 a −0,001) | 3,7 | −0,080R |
| Em M1 | −0,080R | 10,6 | −0,066R |
| Custo zero, só para diagnóstico | +0,038R (+0,021 a +0,056) | 11,1 | +0,055R (+0,039 a +0,070) |

**Leituras, pela regra registrada antes:**
- **Nenhuma peça retirada melhorou o robô** com 95% nos dois períodos. A hipótese "os filtros estragam" não se confirmou.
- **O filtro de spread protege:** sem ele piora 0,044R e 0,175R, com intervalo fora de zero.
- Pela regra escrita, a causa é **custo**: sem custo fica positivo. **Mas a régua é otimista em cerca de 0,03R** (item 2). Descontado isso, sobra perto de +0,01R a +0,02R antes do custo, contra 0,09R a 0,15R de custo. Na prática, **quase não há vantagem para o custo comer**.
- A nota de 0 a 100 não prevê o resultado: correlação de +0,026 e −0,011.
- A frequência que o dono quer existe nessa configuração. O lucro, não.
- Em duas variantes, contas chegaram ao limite de 90% de perda e pararam antes do fim; o prejuízo delas está subestimado em dinheiro.

### Atualização com o simulador corrigido (29/12)
Com 16 preços por minuto (`T024_pedido_original_dens5.txt`), só base e custo zero foram repetidos:

| | 2023–nov/26 | 2018–22 |
|---|---|---|
| Original em M5 | **−0,075R** (−0,096 a −0,053) | **−0,101R** (−0,136 a −0,064) |
| Custo zero | +0,017R (0,000 a +0,036) | +0,035R (+0,019 a +0,051) |

A reprovação ficou mais firme. **Correções ao que está escrito acima e no achado A1:** o viés do simulador era perto de 0,02R, não 0,03R; o resto vinha da minha série de teste (`revisoes/T024_claude_regua_corrigida.md`). O Codex lembra, com razão, que custo zero também muda **quais** sinais entram: a diferença não é só custo, e a vantagem bruta continua pequena e incerta. Outra ressalva dele: "por dia" soma os ativos em contas separadas, sem a fila de uma conta pequena.

## 2. Achados

Gravidade pelo efeito em dinheiro, em decisão ou em segurança.

### Fatos provados

| # | Gravidade · prioridade | Achado | Onde | Como reproduzir | Efeito |
|---|---|---|---|---|---|
| A1 | **Alta · P1** | **O simulador é otimista nas estratégias com gestão ativa (A a E).** Em passeio aleatório puro o certo é zero | `tests/scenarios.inc`, `conta`: 4 pontos de preço por minuto (`bar(...,1)`) | Cinco séries de ~10 mil operações: +0,024, +0,039, +0,045, +0,014 e +0,036R, erro de 0,010 cada. Com 16 pontos por minuto, as três séries repetidas caem de 0,032 para 0,017R em média; sem gestão, 0,011R | As reprovações ficam **mais** firmes. Falhou o critério que eu mesmo registrei. Causa apontada, ainda não eliminada |
| A2 | Média · P3 | Filtro de sessão ligado nos presets de scalping do BTC, pedido como opcional | `Presets/Estudo/BTC_Scalping_*`; `tools/gerar_presets.py:59,65,67` | 61% das velas de M5 em 2023–26 registradas como `BLOCK_SESSION` | Menos entradas; o resultado por operação não melhora sem ele |
| A3 | **Alta · P0** | Lote mínimo recusa a maioria dos sinais com US$ 2.342 | `Risk.mqh`, `Size`; código `BLOCK_MIN_LOT_RISK` | `ANALISE_OPORTUNIDADES_PERDIDAS.md` | BTC com 180 entradas em vez de 665; ouro com 5 em vez de 214 |
| A4 | Média · P2 | SMC, regime e nota não influem no Impulso nem na Pontuação | `Signals.mqh`, `Allowed` (`SelfManaged`) e `Evaluate` | T020: operações idênticas | Nome e painel induzem a erro |
| A5 | Média · P2 | Não há ordem limitada; `InpFVGEntry50` só espera o toque e entra a mercado | `MarketStructure.mqh`, `TouchedZone`; nenhuma ordem pendente é criada | Busca por `ORDER_TYPE_BUY_LIMIT` no código: vazia | A entrada SMC clássica nunca foi testada |
| A6 | Média · P3 | Parcelas da nota que se contradizem | `Signals.mqh`, `FStructure` × `FPremium` | Correlação de −0,39 no Scalping, −0,25 no Pullback e −0,48 na Reversão, sobre as decisões gravadas | Uma pede preço rompido, a outra preço recuado. Não é impossível: a nota passa de 70 em 51% a 84% dessas avaliações, menos na Reversão (6,5%) |
| A7 | Baixa · P3 | Dois ATR diferentes convivem: média simples (`iATR`) e Wilder (motor SMC) | `Indicators.mqh:Init`; `MarketStructure.mqh`, `Process` | Leitura | Distâncias um pouco diferentes para o mesmo candle; não muda o Impulso nem a Pontuação, que usam só o segundo |
| A8 | Baixa · P3 | `iADX` do MT5 suaviza por média exponencial, mais rápida que a de Wilder, e os cortes 20/25/35 são os usuais de Wilder | `Indicators.mqh:Init` | Leitura; conferido em fontes públicas do indicador | Regime troca mais rápido; só afeta A a E |
| A9 | Baixa · P3 | `InpMaxCostPercent=0` bloqueia tudo, enquanto zero desliga os outros filtros | `Risk.mqh:827` | Rodei com zero: nenhuma operação. Corrigi a rodada | Armadilha de configuração |
| A10 | Média · P2 | O "SMC" do laboratório não é igual ao do robô: Order Block com 1,2 ATR contra 1,4; zona usada uma vez só; varredura apenas do último topo ou fundo | `pesquisa/32_modulos_curtos.py`, `smc()` | Leitura dos dois códigos | As conclusões da V1.40 valem para a versão do laboratório. A T024 cobriu a do robô |

### Achados do Codex que confirmei lendo o código

| # | Gravidade · prioridade | Achado | Onde | Minha conferência |
|---|---|---|---|---|
| C1 | **Alta potencial · P1** | Se o histórico falhar por mais de 15 ou 90 s, a operação é encerrada na contabilidade com valor parcial | `Basket.mqh`, `Finalize` e `Realized` | **Procede.** O valor errado vai para a estatística e para o contador de perdas seguidas. Afeta todas as estratégias |
| C2 | **Alta potencial · P1** | A falha de leitura zera o lucro já realizado, e o stop financeiro usa esse valor no mesmo instante | `Basket.mqh`, `Realized`, `Net`, `ExitByTick` | **Procede**, para operações com saída parcial. Impulso e Pontuação não fazem parcial, então nos presets de uso o efeito é mínimo. O stop na corretora continua valendo |
| C3 | Alta potencial · P1 | O histórico é lido duas vezes, e a segunda ignora falha | `Risk.mqh`, `SyncBalance` | **Procede** na leitura. Pode perder um depósito ou saque no ajuste |

**Atualização de 29/12, 19h40 UTC:** os três foram **reproduzidos** no simulador (`colaboracao/tarefas/T025_leitura_incompleta_do_historico.md`). No C3, um saque com uma única falha de leitura vira "perda" e aciona as travas. Nenhum foi visto no MT5. **Não corrigi:** a ordem é não mexer no robô nesta fase.

### Procurei e não achei problema

| Suspeita | Teste | Resultado |
|---|---|---|
| BOS, CHoCH errados | Regra reescrita do zero em Python × motor do robô (BTC jun–ago/26, ouro set–nov/25) | 2.780 de 2.780 e 2.296 de 2.296; no ouro, em 93 deles o nível difere só no arredondamento de um centavo |
| FVG errado | Idem | 2.329 de 2.329 e 2.270 de 2.270 |
| Varredura errada | Idem, só topos e fundos | 98% e 99% contidas; as que faltam vêm do limite de 60 níveis guardados (suspeita) |
| Olhar o futuro | Evento gravado antes de a vela fechar | 0 em 14.087 registros |
| Sinal do Impulso, da Pontuação e média do H4 na hora certa | Recalculados do zero, 895 operações | 894 iguais |
| Conta de lote, ponto e dinheiro | Perda média nas saídas por stop | De −0,99R a −1,05R nos três ativos: o esperado, com o deslize |
| Gestão cortando lucro | Variante sem gestão | Não melhora; piora em 2018–22 |
| Régua sem gestão ativa | Impulso H1 em 6 passeios aleatórios, 4.229 operações | Média de −0,021R, compatível com zero |
| Régua cega | Vantagem plantada | Detectada: +0,98R |

A segunda implementação do SMC foi escrita por mim a partir da mesma definição. Prova que o código faz o que a definição diz; **não prova que a definição é a melhor**. O Codex deve conferir a definição.

### Suspeitas
- **S1.** Parte do viés do simulador (cerca de 0,01R) continua sem causa identificada. Pode ser acaso.
- **S2.** O simulador pode divergir do MT5 em ticks, calendário e horário do candle. **Nunca comparado.**
- **S3.** Os motores de regime, votos de tendência e Order Block só foram lidos, não refeitos.

### Hipóteses não testadas
- **H-a.** Entrada SMC completa com **ordem limitada na zona**: contexto H1/H4 → varredura → CHoCH com deslocamento → ordem no FVG ou Order Block → alvo na liquidez oposta. Paga menos custo e entra melhor, mas perde os movimentos que não voltam. Pode ser positiva ou negativa: **ninguém mediu**.
- **H-b.** Order Block e zonas de M15 ou H1 com gatilho em M5. A versão a mercado foi testada; a limitada, não.

## 3. Por que cada coisa foi reprovada

| O que | Causa da reprovação |
|---|---|
| A, B, D e E em M1, M5 e M15 | Quase sem vantagem antes do custo, e custo muito maior que ela |
| Módulos SMC soltos da V1.40 | O mesmo, com entrada a mercado |
| Pontuação de M1 a H1 | Vantagem bruta de ~0,015R, menor que o spread |
| 10 a 15 por dia | Consequência das linhas acima |
| Seletor de regime e filtro aprendido (H16) | Escolhe entre estratégias sem vantagem; o segundo ainda por poucos dados |
| Grid (C) | Não reprovado em definitivo: não superou a entrada única e está suspenso até haver base |
| SMC com ordem limitada na zona | **Não reprovado: não testado** |
| Day trade como ideia | **Não reprovado.** Reprovadas foram as versões acima |
