# Auditoria de interpretação dos comandos

Autor: Claude, sobre o próprio trabalho. **Ninguém aprova o próprio trabalho sozinho: este texto espera a conferência do Codex.** Li as 48 mensagens de Aurilan desta sessão, de 28/12 21h30 a 29/12 18h29 UTC, os documentos, os commits e o código. Nada do robô mudou.

**F** = fato provado (há commit, linha ou medição) · **S** = suspeita · **H** = hipótese não testada.

## Conclusão
O pedido original era um robô de **day trade com SMC em M5**: M1 para refinar, M15 para confirmar, H1 para a tendência. O que está pronto para uso é um **seguidor de tendência em H1 e H4 que não usa SMC**. A troca veio de testes e foi escrita nos documentos, mas **eu nunca perguntei a Aurilan se podia trocar o centro do produto**. Esse é o desvio principal.

A pesquisa de tempos menores existiu e foi ampla. O que faltou foi refazer o pedido original com os preços certos, dizer qual versão de cada ideia foi reprovada e testar o SMC com entrada na zona.

## Desvios, do mais grave ao mais leve

| # | O que foi pedido | O que eu fiz | Autorizado? | Efeito | Prova |
|---|---|---|---|---|---|
| I1 | M5 operacional, M1 refino, M15 confirmação, H1 tendência (28/12 21h30) | Na V1.10 o padrão virou Impulso em **H4**. Os 14 presets originais foram para `Estudo` | **Não perguntei**; avisei nos documentos | O robô deixou de ser day trade SMC. Aurilan reclamou da baixa frequência 26 minutos depois, às 23h54 | F · `git show d754858` |
| I2 | Robô de Smart Money Concepts | Impulso e Pontuação têm regra própria. BOS, CHoCH, FVG, OB e a nota de 0 a 100 não influem | Só apareceu com clareza na T020 | O nome e o painel sugerem SMC; as entradas não são SMC | F · `Signals.mqh`, `Allowed` e `SelfManaged`; T020: resultado idêntico com SMC desligado |
| I3 | BTC 24 horas; filtro de sessão **opcional** | Liguei Londres/NY nos presets de scalping e no Conservative do BTC | **Não** | Barrou a maior parte das velas (números em `AUDITORIA_IMPLEMENTACAO_OPERACIONAL.md`, A2) | F · `tools/gerar_presets.py:59,65,67` |
| I4 | Robô para BTC **e ouro**, depois ETH | Refiz os testes de tempos menores com preço da Exness, mas **não** os das estratégias SMC originais; o ETH nunca teve preset SMC | Não avisei | A reprovação das A a E ficou apoiada em Binance, PAXG e spread fixo | F · `docs/TESTES.md`, seção 2; corrigido agora pela T024 |
| I5 | Adaptar: D1, análise diária, escolha automática pelo regime, relatório diário (29/12 02h14) | Testei o seletor no laboratório e reprovei. No robô não há análise D1, seletor nem relatório diário | Escrevi nos relatórios; não listei como **pedido não entregue** | Pedido parcialmente sem resposta | F · busca no código por `PERIOD_D1` e relatório diário |
| I6 | FVG: entrada **opcional em 50%** | `InpFVGEntry50` só **exige** que o preço já tenha tocado 50% e entra **a mercado** no fechamento seguinte | Não avisei | Preço pior que o pedido; não é a entrada que o SMC descreve | F · `MarketStructure.mqh`, `TouchedZone`; não há ordem pendente em `MQL5/` |
| I7 | Pontuação: força **6**, sinal só na transição | O preset usa força **12 com reentrada**. O original está em `Estudo` | Escrito no relatório; a escolha foi minha | Menos entradas; a versão original perde de M1 a H1 | F · `Risco_025/*Pontuacao*`; `docs/PONTUACAO_RESULTADO.md` |
| I8 | "Não descarte os tempos menores" | Pesquisei 505.935 configurações, mas concluí "não há sinal que pague o custo em M1 a M15" | A frase foi **larga demais** | Soou como morte do day trade. O certo: *nenhuma das versões testadas* pagou, todas com entrada a mercado ou no recuo da vela | F |
| I9 | Meta de pesquisa: 3 a 10, depois 10 a 20, depois 10 a 15 por dia, **sem forçar** | Entreguei cerca de 1 por dia e disse isso | Sim: "não forçar" | Expectativa e entrega ficaram longe | F · T005 |
| I10 | Saldo de demo parecido com a banca | Recomendei US$ 2.342 | A decisão ficou com o dono | O lote mínimo recusa a maioria dos sinais do BTC e do ouro. Para **medir** a estratégia, minha recomendação era ruim | F · `ANALISE_OPORTUNIDADES_PERDIDAS.md` |

## Comando por comando

| Mensagem (UTC) | Objetivo | Entendi | Feito | Não feito ou diferente |
|---|---|---|---|---|
| 28/12 21h30 · especificação de 36 seções | Robô SMC completo, adaptativo, com boa frequência | Construir tudo e testar | V1.00: cinco estratégias, risco, painel, notícias, presets | I3, I6. Relatórios do Testador do MT5: não tenho o MT5 aqui |
| 22h45 · "não gerou lucro?" | Saber a verdade | Isso | Disse que não | — |
| 22h52 · parecer 1 | Corrigir sinais, validar cada peça, simplificar | Procurar o que se sustenta | Erro do simulador corrigido; Impulso H4 | **I1**: "encontrar" virou "substituir" |
| 23h54 · "só dá entrada de 4 em 4 horas? Quero lucro" | Mais entradas e mais lucro | Pesquisar frequência | Pesquisa em M15 e M5 | O padrão continuou H4 até a V1.30 |
| 29/12 00h08 a 00h43 · pareceres 2 e 3 | Intradiário em M15/H1; 3 a 20 por dia; meta de 2% ao dia como pesquisa | Medir se existe | Medido e reprovado, com números | Nada escondido; meta de 2% considerada inviável |
| 01h10 · Pontuação (Pine) | Trazer o indicador fiel e testar em tempos menores | Isso | V1.20, com original e adaptado | I7 |
| 01h34 · parecer 5 | Por que perde nos tempos menores | Separar sinal, stop, alvo, custo | 52.224 combinações, com **ordem limitada em recuo e Fibonacci** | Não repeti a ordem limitada em FVG e Order Block |
| 02h14 · V1.30 | "Day trade", não só swing; D1 a M1; seletor; relatórios diários | Pesquisa ampla e mais frequência | Impulso H1; recuo M15 em estudo | **I5** |
| 02h55 · "só melhorar esse" | Não quer outro robô | Manter um só | Um EA com todas as estratégias | — |
| 03h22 · V1.40, tempos menores | Módulos M1 a M15, SMC, combinações de tempos | Triagem com prova final trancada | 21 módulos, 9 combinações, 18 saídas | I4, I8. A sequência contexto → preparo → gatilho foi testada **a mercado** |
| 10h05 a 11h23 · instalação, frequência | Entender o que está rodando | Explicar | Preset correto, contagem de entradas | O nome "Impulso" e o SMC desligado não estavam claros: I2 |
| 13h04 · consenso e protocolo entre IAs | Trabalho em equipe | Isso | Protocolo, tarefas, revisões | — |
| 15h02 · V1.45 | Correções de segurança e visual | Isso | V1.45 a V1.48, para demo | Conferência independente da V1.47 e da V1.48 ainda falta |
| 17h07 e 18h02 · missão V2.00 e projeto definitivo | Day trade M1 a M15; diagnosticar recusas; dois ciclos | Diagnóstico, ablação e hipóteses | T019 a T023, tudo reprovado | A ablação cobriu só as estratégias em uso, **não as SMC originais** |
| 18h29 · esta auditoria | Descobrir se pesquisamos a coisa certa | Isso | T024 e estes seis documentos | — |

## Decisões que tomei sem pergunta direta
1. Trocar a estratégia e o tempo gráfico padrão (I1).
2. Filtro de sessão e de volume nos presets de scalping do BTC (I3).
3. Limites de spread e de custo de cada preset. O pedido previa os filtros, não os números.
4. Força 12 com reentrada na Pontuação (I7).
5. Impulso em H1 **com** filtro da média do H4.
6. Presets de 0,25% para demo. É o risco do perfil conservador da especificação; ficou no lado seguro.
7. Quais hipóteses testar, e em que ordem.

## O que as outras IAs disseram, e o que fiz com isso
- **Codex:** as auditorias acharam erros reais de segurança e de texto. Corrigidos na V1.41 a V1.48. A leitura do Codex de que frequência não é aprovação está mantida.
- **Meta/Riomec:** pediu sorteio por semanas e provas em ativos inéditos. Feito. A M005 concorda com as reprovações e trata a T020 como exploração; concordo.
- **Copilot:** erros de contabilidade e de trava, corrigidos. Falta a palavra dele sobre a V1.48.
- **Grok:** as pesquisas viraram hipóteses testadas (H5 em diante). Não há branch dele no GitHub.
- O Copilot explicou que a baixa frequência vinha de o preset ligar só o Impulso em H4 (C001), mas **não achei revisão que tratasse isso como desvio do pedido**. Foi Aurilan quem cobrou.

As listas "48 famílias", "35 frentes" e "13 acréscimos do Riomec" continuam não encontradas nos cinco branches.
