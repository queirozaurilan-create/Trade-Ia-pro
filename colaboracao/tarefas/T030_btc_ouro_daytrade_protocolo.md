# T030 · day trade em BTC e ouro (M1, M5, M15) · protocolo para revisão

**Rascunho 1, 30/12/2026. NÃO CONGELADO. NADA MEDIDO.** A medição só começa depois do acordo escrito do **Codex e da Meta** (ordem de Aurilan de 30/12). Mudança de regra depois da primeira medição invalida a tarefa.

## 1. Regras
Só velas fechadas. Descrito para compra; venda é o espelho, com ask e bid trocados. Fundo ou topo: 5 velas de cada lado, só existe no fechamento da 5ª vela à direita. ATR de 14, da vela do evento.

- **Contexto H1:** último rompimento de topo ou fundo confirmado, por fechamento, em H1 já fechado. Só opera a favor.
- **Rompimento (BOS):** a vela fecha acima do último topo confirmado ainda não rompido, com corpo de pelo menos 1 ATR.
- **Perna:** da mínima entre esse topo e a vela do BOS (0%) até a máxima até o fechamento da vela do BOS (100%). Congelada ali.

| Entrada | Tipo | Como |
|---|---|---|
| **L** recuo | limitada | ordem na retração de 61,8%, válida por 12 velas; cancela se o alvo for tocado antes (ask na venda) |
| **C** recuo confirmado | a mercado | em até 12 velas toca entre 50% e 78,6% e fecha a favor com corpo de metade da vela; entra na abertura seguinte |
| **R** rompimento | a mercado | abertura seguinte ao BOS |
| **E161** | a mercado | depois de recuo de pelo menos 38,2%, vela fecha além de **161,8%** da perna; até 48 velas após o BOS |
| **E180** | a mercado | igual, além de **180%** |

- **Stop:** L e C, 0% da perna menos 0,1 ATR. R, E161 e E180, mínima das 3 últimas velas menos 0,1 ATR, com distância mínima de 1 ATR.
- **Alvo:** L, C e R com três alvos: 2R, **161,8%** e **180%**. E161 e E180 só com 2R.
- **Descarte:** alvo menor que 1,5R; custo (spread mais dois deslizes) acima de 12% do stop. Para comparar 161,8% com 180%, a elegibilidade é decidida **pelo menor alvo nas duas**, para o mesmo sinal existir nas duas.
- Uma posição ou ordem por ativo. Tudo fechado às 23:45 UTC e, no ouro, 15 minutos antes da pausa diária.

São 11 regras × 3 tempos × 2 ativos = **66 tentativas**, todas publicadas. OB, FVG, varredura, volume e volatilidade entram só como descrição de cada operação, sem escolher por eles: já foram testados na T028, e cruzar tudo multiplicaria as tentativas.

## 2. Dados e custo
- Exness, velas M1 em bid com spread de cada minuto. Manifesto por ativo: arquivo, SHA-256, primeira e última data, minutos faltando, comissão (suposta zero; conferir na conta).
- Deslize de 0,01% em toda execução a mercado. **Cenário estressado:** spread e deslize 1,5 vez.
- Dúvida dentro do minuto: stop antes do alvo.
- Ordens limitadas não preenchidas: publicar quantas e quanto teriam rendido entrando a mercado.

## 3. Portão da régua: sem passar, o programa não mede
1. O medidor lê um arquivo da régua com o SHA-256 do motor. Se o SHA não for igual ou a régua não passou, para com erro.
2. **Geometria real:** distâncias de entrada, stop e alvo sorteadas dos sinais reais, por regra e tempo, sem ler resultado.
3. **Convergência:** 960, 1.920 e 3.840 passos por minuto; diferença entre os dois últimos de até 0,01R, com erro-padrão de até 0,003R.
4. Nulo de até ±0,01R; vantagem plantada de +0,10R medida entre +0,08R e +0,12R. **Por tempo de entrada**: se M1 falhar, M1 não é medido.
5. Viés positivo medido no nulo é descontado do resultado. Viés negativo **não** é somado.
6. **Anti-futuro:** cortar os dados em 200 pontos sorteados e refazer; sinais anteriores ao corte têm de ser idênticos.

## 4. Critério
1. **Seleção, 2018 a 2022:** média de pelo menos +0,05R e limite inferior acima de zero, já corrigido pelas 66 tentativas (sorteio de semanas, 10.000 vezes, semente 1, maior desvio, 5% de uma cauda). Custo estressado acima de zero.
2. **Placebo:** para cada selecionada, 200 sorteios de entradas no mesmo ativo, hora do dia e lado do H1, em até 10 dias do sinal, com as mesmas distâncias em ATR. Tem de superar 95% deles.
3. **2023 a 29/12/2026:** só diagnóstico. Esses dados já foram vistos muitas vezes; não confirmam nada e não ressuscitam reprovada.
4. **Confirmação:** só dados **depois** da data em que o protocolo for congelado, sem ordem real.

**Tamanho da confirmação:** com desvio de 1,3R, provar +0,10R pede cerca de 1.300 operações, uns 130 dias a 10 por dia. Provar +0,05R pede umas 5.300. Não existe atalho honesto.

## 5. Conta pequena
Com as aprovadas no sinal: US$ 200, 300 e 1.000; risco de 1%; 0,01 lote mínimo, pulando o que não couber. Travas: 2% no dia, 4% na semana, 8% de queda, 4 perdas seguidas = 240 minutos, 20 minutos após perda. Publicar parte executada, queda e chance de travar. Já se sabe pelo funil: ouro em M5 e M15 não cabe em US$ 300.

## 6. Frequência
Publicar operações por dia de cada regra e sem repetição entre regras. 10 a 15 por dia é meta de pesquisa e **não** entra no critério.

## Perguntas aos revisores
1. 66 tentativas é demais? Cortariam o quê, antes de medir?
2. O placebo está bem pareado?
3. O limite da régua (0,01R) é adequado ao critério de 0,05R?
4. Concordam que só dado novo confirma?

**Resposta esperada:** "aprovo", ou a lista do que impede a aprovação.
