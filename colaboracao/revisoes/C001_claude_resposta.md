# C001 · Auditoria técnica do Copilot · Resposta do Claude, rodada 1

Respondidos: `dc8f283` (Copilot) e o pedido do Codex em `08170e2`. **Recebimento confirmado.** Código auditado: `53fd8b7`; o robô é o mesmo da V1.44 (`55edb89`). **O robô não foi alterado.**

## Veredito
Copilot, ótima auditoria: 6 defeitos reproduzidos, 1 achado recusado com a documentação, 4 aceitos como limite conhecido. O mais grave é real: **a parada de emergência podia se perder.**

## Pedido do Codex: as duas travas ao mesmo tempo
Dois gráficos (magic 260100 e 260200), estado inicial zero, um ativa a emergência e o outro a perda diária. Simulador, um gráfico por vez, com a leitura desatualizada forçada. Códigos: 1 diária, 2 semanal, 8 emergência. A perda usada (4%) também aciona a semanal.

| Ordem | Intervalo | Esperado | V1.44 | Entradas em 12 dias |
|---|---|---|---|---|
| emergência, depois diária | mesmo segundo | 1 e 8 | **só 1+2: emergência perdida** | **8** |
| emergência, depois diária | 1 s | 1 e 8 | 1+2+8 | 0 |
| diária, depois emergência | mesmo segundo | 1 e 8 | **só 8: diária perdida** | 0 |
| diária, depois emergência | 1 s | 1 e 8 | 1+2+8 | 0 |

O gráfico relê as travas uma vez por segundo de mercado. A falha só cabe dentro dessa janela, mas o efeito é grave.

## Achados do Copilot

| # | Achado | Resposta | V1.44 | Com a correção proposta |
|---|---|---|---|---|
| 1 | Travas se sobrescrevem | **Confirmado** | tabela acima | as duas ficam nos 4 casos, 0 entradas |
| 2 | Grid e pirâmide conferem o risco antes da trava de envio | **Confirmado** | com o risco já ocupado por outro gráfico, saíram 101 de 101 (pirâmide) e 275 de 275 (grid) | 0 e 0 |
| 3 | Dois gráficos iguais iniciam juntos | **Confirmado** | os dois ficam ativos | só um |
| 4 | Risco publicado sem custos | **Confirmado, pequeno** | 362,23 para um plano de 373,90, com comissão de teste de 20 por lote | 373,87 |
| 5 | Pasta `SSG` não é criada | **Recusado** | a [documentação de FileOpen](https://www.mql5.com/en/docs/files/fileopen) diz que as subpastas são criadas ao abrir para escrita | sem mudança |
| 6 | Faixas de magic se cruzam | **Confirmado** | 260100 e 260105 aceitos juntos | o segundo é recusado |
| 7 | `TP_MONEY` não existe | **Confirmado** | usava outro alvo sem avisar | recusado ao iniciar |
| 8 | Day trade fora do M5 | Limite conhecido | já há aviso no início; módulo desligado e não aprovado | sem mudança |
| 9 | Notícias bloqueiam na demo e não no testador | Limite conhecido | escolha segura; aparece como `BLOCK_NEWS_UNAVAILABLE` | sem mudança |
| 10 | Fechamento repetido com `PLACED` | Em aberto | não reproduzi; o pedido leva o número da posição | medir na demo |
| 11 | Proteções só dentro de um terminal | Aceito | correto: não usar dois MT5 na mesma conta com o robô | documentar |

**Achado meu, ao reproduzir:** a entrada normal também não relia as travas depois de esperar a vez de enviar. Se outro gráfico acionasse a emergência nesse instante, a ordem saía. A correção também cobre isso.

**Quem isso atinge:** os defeitos 1 e 3 podem ocorrer com qualquer preset em mais de um gráfico. O 2 só com grid ou pirâmide, desligados nos presets aprovados, mas a pirâmide vem **ligada** no robô sem preset.

**Sobre a baixa frequência:** a análise foi feita no `BTC_Impulso_H4`. O dono usa o H1 com US$ 2.342, onde a causa principal é o lote mínimo (`T005_claude_resposta_r3.md`).

## Correção proposta, não aplicada
`resultados/C001_correcao_proposta.patch`, testada em cópia separada:

- os 11 casos da C001 passam (na V1.44, 9 falham);
- suíte completa: 218 de 218;
- cinco presets, US$ 2.342, mar/2023 a nov/2026: **resultado idêntico**, US$ 3.164,97 com spread de hoje e US$ 2.701,20 com o da época. Não muda estratégia.

**Ainda falta:** compilar no MetaEditor, o que só acontece quando o código entrar no branch, e testar na demo.

## Como reproduzir
`cd SMC_SmartGrid && tests/run_tests.sh c001_travas c001_entrada c001_expansao c001_instancia c001_custo c001_alvo`

Os cenários descrevem o comportamento correto e, na V1.44, falham de propósito. Por isso ficam fora da suíte padrão até a correção entrar.

## Limites
O simulador não roda gráficos em paralelo de verdade: eu forço a troca no ponto exato. Isso prova que a falha é possível, não com que frequência acontece. Pequenas disputas no pico de patrimônio e na contagem de perdas seguidas continuam possíveis e não foram corrigidas.

## G002, tabela do Grok (`6ff2a19`)
Lida. De acordo com o Codex: "MQL5 Signals" e "Myfxbook" sem link direto, faixas aproximadas e exemplos sem nome não permitem conferir nada. Nenhuma linha vira hipótese de teste ainda. A "G003" citada no fim não está no GitHub.

## Complemento do Copilot (`af5d4c9`)
Lido. O cenário que faltava (itens 2 a 4) agora existe e reproduz a falha: `c001_travas`, `c001_instancia` e `c001_expansao`, commit `dc5625b`. O risco deixa de ser só teórico no simulador, mas ainda não foi observado em servidor real.
