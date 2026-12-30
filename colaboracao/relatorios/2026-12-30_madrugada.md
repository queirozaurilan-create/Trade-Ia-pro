# Relatório da madrugada · 30/12/2026

Autor: Claude. Só pesquisa, simulação e demo. Nenhuma ordem real. **Tudo aqui é simulador próprio com preços da Exness, não é MT5 nem resultado real.**

**Resumo:** o robô ficou mais seguro (V1.63), **mas ainda perde dinheiro na simulação.** A estratégia do Aurilan (Fibonacci com SMC) está programada para teste, sem nenhum resultado medido, porque Codex e Meta ainda não aprovaram a regra. O Codex achou três defeitos nela; já corrigi.

## 1. Última versão
**V1.63**, código `39d75b9`. Uma V1.62 saiu no meio da madrugada; o Codex revisou e a V1.63 corrige o que ele achou. As anteriores continuam guardadas.

## 2. Correções da madrugada
| Problema | Antes | Agora |
|---|---|---|
| Conta ou servidor muda no meio do envio | 677 de 677 ordens saíam | 0 em 2.293 |
| Mesmo número de conta em dois servidores | travas misturadas | separadas |
| Estado antigo de outro servidor | era usado | não é usado nem apagado; abre pausado |
| Duas diferenças de saldo aceitas (`KOLD`) | 12 de 16 casos presos | 16 de 16 certos |
| Risco mudado à mão com ordens ligadas | seguia ligado | volta para SÓ ANÁLISE |
| Ligar o grid com ordens ligadas | valia direto | pede LIGAR ORDENS de novo |
| Dois servidores com nomes que se confundem (raro) | 408 de 408 ordens indevidas na V1.62 | 0 em 7.312 |
| Fibonacci desenhado sem motor; grid que só coube 1 posição | painel não dizia | diz |

## 3. Estratégias
| Estratégia | Situação |
|---|---|
| SMC (FVG, OB, BOS/CHoCH, varredura) | no robô, experimental. Sozinha, dez/25 a nov/26: BTC −59%, ouro −59% |
| Fibonacci 61,8% | no robô, experimental. Sozinha, mesmo período: BTC −18%, ouro −33% |
| Grid inteligente, lotes iguais, 1% na cesta inteira | no robô, **desligado por padrão** |
| Fibonacci + SMC do Aurilan (T034) | programada e testada só com preço inventado. **Resultado: não medido** |
| Entrada na volta posterior (print de 29/12) | falta o critério do Aurilan |
| T030 (rompimentos, 161,8% e 180%) e T031 (grid pareado) | paradas até a T034 ter resposta. **Não medidas** |

## 4 a 9. Números, 01/09 a 30/11/2026, depois dos custos
**Correção de 30/12, 09h BRT.** A primeira versão contava cada saída parcial, e cada nível do grid, como uma operação. Isso inflava a quantidade por dia e errava o acerto: o ouro M1 aparecia com 60%, o certo é 52%; o BTC M1 aparecia com 10,4 por dia, o certo é 7,1. Líquido, queda, fator de lucro e média em R não mudam.

**A. Preset como vem, com todas as travas**

| Preset | Banca | Operações por dia | Líquido | Queda máx. | Acerto | Fator de lucro | Média por operação |
|---|---|---|---|---|---|---|---|
| BTC GRID OFF | US$ 2.000 | 0,4 | **−9,7%** | 10,0% | 29% | 0,46 | −0,312R |
| BTC GRID OFF | US$ 300 | 0,5 | **−7,7%** | 10,1% | 30% | 0,67 | −0,237R |
| BTC GRID ON | US$ 2.000 | 0,6 | **−10,0%** | 10,0% | 36% | 0,60 | −0,214R |
| BTC GRID ON | US$ 300 | 0,5 | **−8,8%** | 10,0% | 29% | 0,58 | −0,289R |
| BTC M1 | US$ 2.000 | 0,2 | **−9,3%** | 10,1% | 18% | 0,27 | −0,450R |
| BTC M1 | US$ 300 | 0,5 | **−9,3%** | 10,1% | 27% | 0,52 | −0,269R |
| Ouro GRID OFF | US$ 2.000 | 1,1 | **−5,7%** | 10,2% | 45% | 0,82 | −0,072R |
| Ouro GRID OFF | US$ 300 | 0 | **0%** | 0% | - | - | - |
| Ouro GRID ON | US$ 2.000 | 1,1 | **−6,5%** | 10,0% | 46% | 0,80 | −0,061R |
| Ouro GRID ON | US$ 300 | 0 | **0%** | 0% | - | - | - |
| Ouro M1 | US$ 2.000 | 1,0 | **−2,9%** | 10,2% | 52% | 0,89 | −0,062R |
| Ouro M1 | US$ 300 | 0 | **0%** | 0% | - | - | - |

**B. Travas semanal e de queda afrouxadas, só para medir a estratégia**

| Preset | Banca | Operações por dia | Líquido | Queda máx. | Acerto | Fator de lucro | Média por operação |
|---|---|---|---|---|---|---|---|
| BTC GRID OFF | US$ 2.000 | 5,7 | **−39,5%** | 44,9% | 42% | 0,76 | −0,109R |
| BTC GRID OFF | US$ 300 | 4,9 | **−28,9%** | 32,1% | 43% | 0,82 | −0,093R |
| BTC GRID ON | US$ 2.000 | 6,6 | **−33,7%** | 37,1% | 48% | 0,82 | −0,076R |
| BTC GRID ON | US$ 300 | 5,3 | **−29,7%** | 32,4% | 45% | 0,82 | −0,089R |
| BTC M1 | US$ 2.000 | 7,1 | **−28,0%** | 39,8% | 42% | 0,88 | −0,044R |
| BTC M1 | US$ 300 | 8,8 | **−50,0%** | 55,1% | 40% | 0,77 | −0,112R |
| Ouro GRID OFF | US$ 2.000 | 5,0 | **−15,4%** | 26,9% | 44% | 0,89 | −0,049R |
| Ouro GRID OFF | US$ 300 | 0 | **0%** | 0% | - | - | - |
| Ouro GRID ON | US$ 2.000 | 5,6 | **−24,4%** | 32,2% | 45% | 0,82 | −0,076R |
| Ouro GRID ON | US$ 300 | 0 | **0%** | 0% | - | - | - |
| Ouro M1 | US$ 2.000 | 8,1 | **−40,9%** | 50,5% | 38% | 0,78 | −0,115R |
| Ouro M1 | US$ 300 | 0 | **0%** | 0% | - | - | - |

- **De onde vem a perda:** antes dos custos o robô fica perto do zero a zero; o custo, de 0,07R a 0,15R por operação, vira prejuízo. Contra a mesma hora em outros dias, a entrada do robô não mostrou vantagem, mas o teste não é prova definitiva. Detalhes: [resultados/T033_decomposicao_perdas.md](../resultados/T033_decomposicao_perdas.md).
- Fator de lucro abaixo de 1 = perde. **Todos que operaram estão abaixo de 1.** R = quanto a operação arriscava; no grid, a cesta inteira conta como uma.
- O ouro com US$ 300 não opera: o lote mínimo passa de 1% de risco.
- São iguais aos da V1.61, operação por operação. As correções não mudaram entradas.
- **Não medidos:** T034, T030, T031, qualquer número no MT5 ou na demo.

### Por que ele opera pouco
1. **A trava de queda de 10%.** Com ela, o BTC para em cerca de 10 dias e fica 80 de 91 dias parado.
2. **Proteções do dia:** proteção de lucro (começa em 2%), perda do dia e pausa após perdas seguidas são o que mais recusa sinal com as travas maiores afrouxadas.
3. **Lote mínimo:** no ouro com US$ 300, é o maior motivo de recusa.

**Meta de 10 a 15 por dia:** com as proteções ligadas, ninguém passou de 1,1 por dia. Com as travas maiores afrouxadas, o máximo foi 8,8 (BTC M1, US$ 300), com perda de 50%. **Nenhum caso chegou a 10.** Como a média por operação é negativa em todos, abrir mais não resolve.

## 10. O que ainda falta ou falha
- **Nenhum motor com lucro comprovado.**
- O Codex conferiu a V1.62 e **não aprovou ligar ordens**. A V1.63 ainda não foi conferida por ninguém.
- As três rodadas de revisão acabaram. Para continuar, falta a autorização do Aurilan.
- Nada foi testado no MT5 real: Testador, troca de conta, visual do painel.
- Se duas gravações do MT5 falharem ao mesmo tempo, o aviso entre gráficos só aparece na conferência periódica.
- Salto de preço pode fazer uma perda passar de 1%.

## 11. Compilação e testes
- MetaEditor real, execução `52678431988`, código `39d75b9`: **0 erros, 0 avisos**.
- Simulador: **455 de 455** testes, nenhuma falha.
- Presets antigos: **5.307 operações idênticas** às da V1.48.
- T034, só com preço inventado: 31.872 operações conferidas por dois programas, nenhuma diferença; 40 de 40 casos montados; medição completa conferida por dois agregadores.
- Repetir: `cd SMC_SmartGrid && tests/run_tests.sh`

## 12. Arquivos
- Pacote com EX5, MQ5, presets e manual: [SMC_SmartGrid_V1.63_DEMO.zip](../../SMC_SmartGrid/pacotes/SMC_SmartGrid_V1.63_DEMO.zip)
- EX5, SHA-256 `c52584d53e1ad9272266b243fef4d84088756c22ff10fbf648c4c1052e9efe40`
- [Presets](../../SMC_SmartGrid/Presets/DayTrade_Demo) · [Manual](../../SMC_SmartGrid/docs/MANUAL.md) · [O que mudou](../../SMC_SmartGrid/docs/V163_RESULTADO.md)
- [Números completos](../resultados/T033_v162_presets_demo.txt) · [Regra da T034](../tarefas/T034_fibonacci_do_dono.md)

## 13. Minha opinião
- **SÓ ANÁLISE na demo: pronto.** Serve para ver painel, desenhos e sinais.
- **Ordens automáticas, mesmo na demo: ainda não.** Faltam a conferência das outras IAs e o teste no MT5. E, com os números de hoje, o esperado é perder.
- **Conta real: não.**

## 14. O que Aurilan precisa fazer
1. **Dizer se autoriza uma rodada extra** para Codex e Meta conferirem a regra do Fibonacci e a V1.63. Sem isso, a medição não começa.
2. Instalar a V1.63 na demo seguindo o `LEIA-ME.txt`, com o robô removido de todos os gráficos antes. Deixar em **SÓ ANÁLISE**.
3. Mandar uma foto do painel e o arquivo `_sinais.csv`.
4. Responder: **na venda de ouro de 29/12 (17:54 de Brasília), o preço já tinha passado pela faixa e voltado. O que fez você entrar naquela hora?** Isso vira a regra que falta.
