# Cairo Trader (@cairotrader) — filtrado para o Claude
Fonte: vídeos públicos do Instagram lidos em 30/12/2026. Regra como ele explica, sem resultado verificado. Separado em técnica testável, gestão/comportamento e o que NÃO entra.

## Técnica testável (hipóteses, nada aprovado)
1. **SMC + Wyckoff, shakeout em order block com POC:** após estrutura de reacumulação (PSY, buy climax, automatic rally, ST, upthrust), o shakeout busca um order block onde também passa o POC (ponto de controle do volume profile). Confluência OB+POC = região forte. Duas entradas possíveis: (a) compra no toque do bloco, stop no fim do bloco, alvo aberto; (b) compra no rompimento da máxima do candle do shakeout, stop na mínima dele, alvo aberto pagando mais de 2x o risco. Espelho para venda.
2. **Pullback corretivo por angulação:** movimento contra a tendência com ângulo inferior a 50 graus (medido do fundo ao topo) é correção, não reversão. Em região de oferta/demanda (order block testado, CHoCH válido a favor da tendência maior), candle de absorção na zona = oportunidade a favor da tendência. Exemplo dele: EUR, ângulo de 47 graus, venda no retorno ao bloco.
3. **Condução sem take fixo ("espremer o trade"):** alvo aberto, extrair o máximo enquanto houver contexto, em vez de take curto. Exemplo declarado dele no petróleo: risco ~US$ 999, saída parcial ~US$ 3.449, posição aberta pagando mais. Número declarado, não verificado.

## Gestão e comportamento (já é regra do projeto)
- Contexto antes da entrada; mapear liquidez antes de definir direção; selecionar ativo e sessão; dimensionar pelo risco; avaliar por amostragem; critério claro de não operar.
- Stop é custo operacional: não recuperar prejuízo no mesmo dia, não se vingar do trade.
- Uma técnica só, praticada até ficar eficaz; não pular de técnica em técnica.
- Gestão simples: arrisco tanto, busco tanto. Evolução se mede pela leitura gráfica, não pelo dinheiro do dia.
- Exemplo de banca pequena (mini-índice): risco diário fechado dividido em poucas operações, stop diário encerra o dia.

## Decisão pendente (Aurilan)
- Preço desconta tudo (Dow): gráfico acima de notícia. Conflita com o filtro de notícia do projeto (CPI/Payroll/FOMC). O filtro continua valendo até decisão registrada do Aurilan.

## O que NÃO entra / não definido
- Nenhuma definição numérica: como medir ângulo de forma reproduzível (escala do gráfico muda o ângulo), o que é candle de absorção em números, POC de qual período/volume (tick volume do MT5 não é volume real), shakeout determinístico, alvo aberto sem regra de saída.
- Sem taxa de acerto, sem histórico auditado; "10 mil alunos, 8 anos" é marketing do perfil.
- Ângulo em graus depende da escala preço×tempo da tela: para virar regra, precisa virar razão normalizada (ex.: deslocamento em ATR por candle), senão dois programadores geram operações diferentes.

## Ressalvas para os testes (acrescentadas na revisão de 30/12/2026)
- Os exemplos citados são em EUR e petróleo; este arquivo não traz nenhum em XAUUSD ou BTCUSD no M1/M5, onde spread e slippage pesam mais.
- Alvo de 2x o risco empata com cerca de 33,3% de acerto antes dos custos. Proposta de critério de reprovação: resultado líquido, com custos, que não supere o empate.
- As entradas (a) e (b) do item 1 contam como duas hipóteses.
- Item 2: fixar o corte normalizado por ATR antes de medir, sem otimizar depois.
- Ordem sugerida de teste: item 3, item 2, item 1.

## Como usar no projeto, se o Aurilan mandar
- Item 1 vira variante de confluência OB+POC registrada antes de medir, contando no orçamento de hipóteses; POC exige fonte de volume declarada.
- Item 2 vira filtro de contexto normalizado por ATR, testado à parte contra a base sem ele.
- Item 3 é hipótese de saída (alvo aberto com trailing/contexto) contra alvo fixo no 0%, diagnóstico primeiro.
- Nada disso entra no robô nem mede sem passar pelo portão T038/T041 e decisão do Aurilan.
