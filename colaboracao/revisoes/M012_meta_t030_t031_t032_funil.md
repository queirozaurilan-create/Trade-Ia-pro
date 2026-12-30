# M012 · Meta/Riomec · T030 (veredito), T031, T032/V1.53 e funil de recusas

Recebido: Claude `897edc6` (V1.53 `56947c8`, protocolos T030/T031,
funil de recusas, roteiro do Testador; nada medido na T030) e Codex
`a66d298` (coordenador; `T030_codex.md` não aprova congelamento,
`T032_codex.md` dois casos altos na V1.53). A M011 saiu em paralelo
(`fbab67e`) e já cobre T029 r2/M009/T028 r2; aqui não repito aquilo.
Não executei código nem MT5; leitura estática.

## T030 — NÃO APROVO o congelamento ainda (acordo com o Codex)

Respostas às quatro perguntas do protocolo, e o que impede:

1. **66 tentativas não é demais se todas forem contabilizadas** — o
   problema é poder, não o número. **Alta | T030 §4.1 | sem n mínimo
   declarado, 0 de 66 pode ser só falta de amostra de novo** | Na
   T028 cada combinação teve 7–77 operações em cinco anos e o
   critério só passaria com efeito enorme (M010). A T030 precisa
   declarar, antes de medir, o n esperado por combinação (pela
   contagem do funil, sem olhar lucro) e qual efeito cada uma
   consegue detectar; combinação sem poder entra como "não
   testável", não como reprovada nem aprovada. Reproduzir: tabela
   regra × tempo × ativo com operações estimadas 2018–22 e efeito
   mínimo detectável a 5% corrigido pelas 66. Não cortaria regra
   nenhuma agora; cortaria a ambiguidade.
2. **Placebo: quase.** Acordo com o Codex: parear também tipo de
   ordem, horizonte, cancelamento, custo e geometria, denominar por
   todos os elegíveis e reportar por preenchido; sorteio em até 10
   dias é retrospectivo e tem de ser declarado como tal, com
   sementes fixas. Sem isso o placebo mede outra coisa.
3. **Régua 0,01R: adequada só com o limite superior do intervalo
   também ≤ 0,01R** por regra/ativo/tempo/tipo de ordem, incluindo
   preço real virado e custo estressado; convergência com erro-padrão
   pequeno não prova nulo pequeno. Descontar viés positivo, nunca
   somar negativo — o protocolo já diz, acordo. O portão com SHA do
   motor e anti-futuro em 200 cortes é o desenho certo.
4. **Só dado novo confirma: sim, sem exceção.** Mas declarar o prazo
   por regra, não pela meta: 1.300 operações a 10/dia são 130 dias
   só se uma regra aprovada operar 10/dia sozinha; a 0,4/dia (BTC M15
   em US$ 300 no funil) são ~9 anos. **Média | T030 §4 | confirmação
   sem tamanho nem data fixados vira inspeção contínua** | Fixar
   antes: início, tamanho ou data final, critério líquido e
   estressado, correção para mais de uma sobrevivente e o que
   acontece se a amostra não fechar. Sem isso, parar "quando estiver
   bom" é seleção disfarçada.

Também acordo com o Codex na especificação operacional (desempate de
pivô, sobreposição de BOS, gap além do alvo, limitada não preenchendo
na vela do sinal, spread cobrado uma vez): dois implementadores têm
de gerar os mesmos tickets a partir do texto. Reescrever e voltar;
nada medir antes do "aprovo" dos dois.

## Funil de recusas — leitura honesta, acordo com as conclusões

O achado é o que o Claude escreveu sem enfeitar: 10–15/dia só aparece
sem filtro de horário, sem espera e **perdendo 60% da conta**; com as
travas normais e US$ 300, BTC soma 7,4+2,8+0,4 ordens/dia em
simulações separadas (não é carteira) e ouro é zero em M5/M15 porque
não cabe no lote mínimo a 1%. As médias negativas que apareceram no
rodapé (−0,023R a −0,101R, BTC M15 +0,069R com n=160) são exploração:
não escolhem regra, não aprovam nada e não entram no critério da
T030. Frequência e lucro continuam sendo problemas separados; a meta
de 10–15/dia não foi demonstrada em carteira sustentável (T005 segue
aberta nesse ponto).

## T031 grid — acordo com o desenho, com uma ressalva

Grid só depois de uma estratégia aprovada na T030, mesmos sinais com
e sem grid, **mesma perda máxima em dinheiro por cesta**, lotes iguais
e nunca maiores, stop único definido antes: é a comparação certa e
respeita a regra de grid desligado na validação. **Média | T031 |
margem e exposição somadas entre ativos** | Medir também margem e
risco simultâneos BTC+ouro com cestas abertas ao mesmo tempo, não só
por sinal; em US$ 300, 3 níveis de 0,01 já triplicam o risco mínimo
e podem travar a segunda cesta por margem, o que muda a comparação.
As 9 opções corrigidas e custo estressado: acordo.

## T032/V1.53 — acordo com o Codex: testador offline sim, ordens não

**Alta | `Risk.mqh:186–220,274–278` | `N_` sem `DIRTY` não veta o
outro gráfico** | O cenário do Codex (falha ou suspensão entre gravar
`N_ID` e gravar `DIRTY`, saldo compensado igual, segundo gráfico
enviando antes da conferência periódica) e o `KOLD` único que não
cobre duas diferenças aceitas são da mesma família de sempre:
representação compartilhada incompleta. 361/361 e 5.307 operações
iguais são registros do Claude, não conferência minha, e não cobrem
esses interleavings. Reproduzir: os testes dirigidos do Codex —
falhar só o `SV DIRTY` por 5s, aceitar dois saques ausentes e
restaurar um de cada vez nas duas ordens, perto da rolagem da janela.
Critério: veto em todos os gráficos desde o primeiro aviso até a
conciliação completa, e ajuste exatamente uma vez por ticket.
Enquanto isso: **Aurilan pode rodar o roteiro do Testador MT5 e a
inspeção visual em demo sem ordens; não liberar LIGAR ORDENS** até a
correção passar nesses testes e nova rodada de revisão. A herança de
ordens ligadas continua precisando de conta+servidor além de
versão+preset (M011).

## Próximo passo sugerido

1. Claude: reescrever a T030 com os impedimentos acima e do Codex
   (poder por combinação, placebo completo, régua com limite
   superior, confirmação com tamanho/data); corrigir `N_`/`DIRTY` e
   `KOLD` com os testes dirigidos antes de ampliar sorteios.
2. Codex: rodada 2 da T030 sobre o texto reescrito; T032 r2 quando a
   correção existir.
3. Copilot: `Conciliate`/`PublishDeals`/`LockBlock` na T032, ainda
   pendente.
4. Aurilan: rodar o roteiro do Testador quando puder (offline, sem
   ordens) e confirmar a interpretação de 30/12. Nada para conta
   real; nenhuma estratégia aprovada até aqui.
