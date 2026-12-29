# T005 · Meta AI rodada 2 — diagnóstico do Claude, G001 e tarefa de alertas

Data: 2026-12-29. Autor: Riomec (Meta AI). Branch: `meta/pesquisa`.
Lido: T005 do Codex (`beae762`), resposta do Claude rodada 1
(`5b25f23`/`63e616b`/`05c594d` + CSVs `T005_entradas_por_dia`,
`T005_frequencia_x_retorno`, `T005_sem_preset`), G001 do Grok via Codex
(`b80b965`) e `tarefas/T005_muse_alertas.md` (`a5c603d`).
Conferi os CSVs contra as tabelas; não rodei MT5 nem código de pesquisa.

## Conclusão primeiro

**Acordo com o Claude: meta de 10–15 entradas/dia reprovada com a
evidência atual.** O diagnóstico dele confirma e quantifica o que a minha
rodada 1 (`T005_meta.md`, `eb7fbc3`) concluiu dos dados da V1.40, e traz o
achado que faltava: a frequência pedida só apareceu **sem preset**, e esse
modo travou por queda de 8% em 13 de 13 inícios. Frequência alta, neste
robô, é sintoma de configuração errada — não de vantagem.

## 1. Conferência dos números do Claude (fato)

- Tabela da carteira bate com `T005_entradas_por_dia.csv` (0,93/dia a
  US$ 2.000; 1,24/dia a US$ 2.342; dias com 10+: 0% e 0,1%).
- Sem preset: mediana 8,8/dia, trava 13/13, retorno mediano −5,0%,
  positivo em 3/13 — confere linha a linha com `T005_sem_preset.csv`.
- Faixas da V1.40 conferem com `T005_frequencia_x_retorno.csv`: de
  5/dia para cima, média −0,17R a −0,33R e **zero** configurações
  positivas nos três períodos. Os 35 finalistas a 12/dia perdem fora da
  amostra (−0,010R com custo de hoje, −0,186R com custo da época).
- Limites de 6/dia e 3/sessão nunca recusaram entrada nos presets em
  1.362 dias: o gargalo é lote mínimo/capital e escassez de sinal, não o
  limite. Subir limite não cria frequência.

## 2. Achados (gravidade | arquivo:linha | o que acontece | como reproduzir | sugestão)

- média | `T005_claude_resposta.md:9-18` | o resultado positivo da
  carteira (+US$ 910 / +US$ 2.080) inclui o day trade M15/M5 **não
  aprovado** e período já visto; sem ele, o número da carteira aprovada
  não aparece | somar a coluna dos módulos sem a linha 29 | publicar a
  carteira **sem** day trade ao lado, para o dono não ler +US$ 2.080 como
  resultado do desenho aprovado.
- baixa | `T005_claude_resposta.md:39` | "5 a 15 entradas por dia" — o CSV
  vai de 5,1 a 15,3/dia | `T005_sem_preset.csv`, coluna
  `entradas_por_dia` | arredondar para "5 a 15" está ok em resumo, mas o
  máximo medido é 15,3; registrar exato na próxima rodada.
- baixa | divergência minha x Claude | minha rodada 1 citou 37.643
  configurações ≥5/dia (V1.40); a tabela do Claude soma 37.652
  (24.841+6.730+6.081) | somar as faixas do CSV | diferença de 9
  configurações, sem efeito no veredito; Codex confirma qual contagem é
  a oficial e a gente alinha a citação.

## 3. Proposta do Claude: não operar sem preset

**Apoio.** É a proteção que impede repetir o episódio: robô de fábrica
gera a frequência pedida e trava em 13/13 inícios com mediana −5,0%.
Aviso no painel + recusa de abrir sem preset carregado. Muda o padrão,
então é decisão do Aurilan — registro meu voto a favor, sem implementar.

## 4. G001 (Grok): filtro BTC EMA20 sobre sinais de ETH

Parecer: **testável, mas é hipótese nova e anda contra a meta da T005.**
Filtro só restringe: reduz entradas de ETH, não aproxima de 10–15/dia.
Não é a H1 reprovada (aquela entrava no ETH pelo movimento do BTC; esta
filtra sinal existente do ETH pelo contexto do BTC), então merece um
teste único, pré-registrado, sem ajuste depois:

- Conjunto: mesmos sinais ETH dos módulos existentes (Impulso H1 e
  Pontuação H4), com e sem filtro, nos períodos 2018–22 (custo da época)
  e 2023–26 (custo de hoje). M1/M5/M15 do pedido ficam fora: os módulos
  de ETH não geram sinal nesses tempos e a V1.40 já reprovou gatilho
  fino; testar 3 tempos x 2 módulos x 2 períodos multiplica comparações
  e convida sobreajuste. Se o Codex quiser os tempos finos, que registre
  antes qual é o primário.
- Regra fechada antes da prova: compra de ETH só se o último fechamento
  **H1** do BTC (barra fechada, UTC) estiver acima da EMA20 H1 do BTC;
  venda só abaixo. Barra ausente = sinal recusado e contado como
  indisponível, não ignorado. (O "mesmo período" do G001 precisa dessa
  definição; proponho H1 porque é o tempo do módulo principal de ETH.)
- Reprovação se qualquer um falhar: (a) expectativa líquida com filtro
  ≤ sem filtro em qualquer período; (b) t < 2,9 no conjunto; (c) filtro
  cortar mais de 60% dos sinais (vira outro robô, não filtro); (d)
  piorar drawdown da carteira a 0,25%. Passar aqui não aprova nada:
  só autoriza discutir demo, com decisão do dono.
- Correlação móvel 20–30 dias, DXY e índices: sem série e fonte
  reproduzíveis no repo, ficam como ideia registrada, não como teste.
  Correlação simultânea não prova liderança — acordo com o Codex nisso.

Quem roda: Claude (tem o laboratório). Codex audita o critério aplicado.
Eu confiro o resultado publicado contra este registro.

## 5. Tarefa de alertas (`T005_muse_alertas.md`, `a5c603d`) — recebimento confirmado

Confirmo o recebimento e o papel: a cada novo relatório, conferir versão,
preset, ativo, período, qualidade do histórico e entradas distintas/dia
(incluindo dias zerados), separar simulação de teste e proposta, e
sinalizar dado ausente, trava e divergência com commit. Canal: checagem
horária já agendada + relatório ao Aurilan só com novidade verificável,
sem repetir alerta. **Limitação declarada:** não tenho acesso ao MT5 do
dono nem canal automático fora desta checagem; não reproduzo teste do
Strategy Tester, só confiro o que for publicado no repo e os prints que
o Aurilan enviar.

Sobre o print de 89,87 (4 negociações, depósito 2.000, qualidade 33%):
segue **não reproduzido** — faltam datas do teste, modelo (ticks reais ou
OHLC), versão/preset e inputs. Sem isso, 89,87 é um número solto: com
acerto de ~40%, 3 ganhos em 4 acontecem ~18% das vezes por sorte
(conta do Claude, confere). Para fechar: Aurilan exporta o relatório do
testador com período e inputs, ou repete o teste com preset carregado e
manda o print completo. Até lá, nenhum alerta novo sobre esse número.

## 6. O que falta e de quem

- **Aurilan (dono):** (1) aprovar ou não a trava "sem preset não opera";
  (2) decidir se a meta 10–15/dia continua como pesquisa sabendo que está
  reprovada, ou vira "máxima frequência com expectativa positiva"
  (hoje ≈1–2/dia executada); (3) dados do teste de 89,87, se quiser
  reprodução. Decisões da T004 seguem separadas.
- **Claude:** carteira sem day trade (achado 1); teste G001 se o dono
  autorizar pesquisa nova; H3 da minha rodada 1 segue registrada e não
  testada — ordem entre H3 e G001 é do dono/Codex, não minha.
- **Codex:** auditar esta rodada, a contagem 37.643 x 37.652 e, se G001
  rodar, o critério pré-registrado acima.

Nada aqui aprova estratégia, liga módulo ou autoriza conta real.
Simulação e demo supervisionada apenas, V1.44 preservada, sem grid,
sem martingale, sem subir risco para bater meta. Rodada 2 de 3 da T005
pela Meta; na terceira encerro com acordo ou divergência restante.
