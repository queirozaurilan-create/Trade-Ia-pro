# Plano de correções priorizadas

**Decisão do dono em 29/12:** só day trade, banca de US$ 200 a 300; P0-2 recusada. Ver `colaboracao/decisoes/P0_foco_day_trade_banca_pequena.md`.

Nada daqui foi aplicado ao robô. **P0** = decisão do dono · **P1** = antes de instalar qualquer versão · **P2** = depois · **P3** = quando houver outra mudança no mesmo arquivo.

| Ordem | Correção | Achado | Por que agora | Pronto quando | O que pode piorar | Quem |
|---|---|---|---|---|---|---|
| **P0-1** | **Definir o que o robô deve ser** | I1, I2 | Troquei o centro do produto sem perguntar | O dono escolhe: (a) medir na demo o que existe em H1/H4 **e** pesquisar o day trade SMC à parte; (b) só o SMC, sem nada rodando até passar; (c) só H1/H4 | (a) o robô em uso não é SMC; (b) pode não sair nada | Aurilan |
| **P0-2** | **Demo com US$ 10 mil** só para medir, risco igual em 0,25% | A3, I10 | Com US$ 2.342 o ouro quase não opera e o BTC faz um quarto das entradas | Conta demo criada pelo dono | O valor em dólar parece maior que a banca real. Comparar sempre em R | Aurilan |
| **P1-1** | Corrigir a leitura do histórico: só aceitar conta completa, em C1, C2 e C3 | C1 a C3 | Perda ou depósito pode entrar errado nas travas | Cenários do Codex (M005 e T011 r3) falham na V1.48 e passam na nova; 277 antigos continuam passando; Codex e Copilot conferem | Leitura ruim passa a segurar entradas por mais tempo | Claude programa **se o dono autorizar**; Codex e Copilot conferem |
| **P1-2** | Corrigir o simulador: mais pontos de preço por minuto; passeio aleatório vira teste fixo | A1 | A régua favorece estratégias com parcial e trailing | Média de 10 séries com zero dentro de 95%, nas estratégias SMC e nas em uso | Rodadas 3 a 4 vezes mais lentas | Claude; Codex confere |
| **P1-3** | Testador do MT5 com ticks reais, no PC do dono | S2 | É a única prova de que o simulador imita o MT5 | Arquivos comparados por `tools/compara_mt5.py` | Pode mostrar que números antigos estavam errados | Aurilan roda, Claude compara |
| **P2-1** | Registrar e testar **uma** hipótese: SMC completo com ordem limitada na zona | H-a | É a parte do pedido original que nunca foi medida | Regra e critério publicados antes; só depois de P1-2 e do parecer do Codex | Mais uma tentativa sobre dados já muito usados: exige dado inédito para aprovar | Claude; Codex revisa a regra **antes** |
| **P2-2** | Painel e nomes dizendo a verdade: "SMC desligado nesta estratégia", "Tendência H1", "Pontuação H4" | A4, I2 | O dono já se confundiu com isso | Texto novo no painel, sem mexer em regra | Nenhum efeito em operação | Claude, com autorização |
| **P2-3** | Relatório diário e quadro D1/H4/H1, só informativos | I5 | Pedido não entregue | Arquivo diário na demo | Mais código | Claude, com autorização |
| **P2-4** | Dizer nos documentos da V1.40 que a prova valeu para entrada a mercado e para a versão do laboratório | A10, I8 | Frase larga demais | Notas nos documentos | — | Claude |
| **P3** | Filtro de sessão desligado por padrão no BTC de estudo; `InpMaxCostPercent=0` igual a desligado; nome de `InpFVGEntry50`; um ATR só; ADX de Wilder; revisar as parcelas contrárias da nota | A2, A5 a A9 | Clareza | Teste antes e depois | Mudam os presets de estudo | Claude |

## O que **não** recomendo
- Tirar o filtro de spread: piora com prova.
- Baixar a nota ou tirar o refino e a gestão: não ajudou.
- Tirar a média do H4 do Impulso: sem prova.
- Aumentar o risco para caber o lote mínimo.
- Ligar as estratégias SMC atuais para ter mais operações: 6 a 11 por dia, com prejuízo.
- Reabrir a caça a gatilhos: a parada científica continua valendo, com a única exceção proposta em P2-1.

## Regra desenhada para P2-1, para o Codex criticar antes de existir código
Contexto: estrutura de H1 a favor. Preparo em M5: varredura de topo ou fundo de M15 e, em até 12 velas, CHoCH com corpo maior que 1,2 ATR. Ordem limitada na borda do FVG criado por esse deslocamento; vale 12 velas. Stop além do extremo da varredura. Alvo na liquidez oposta de M15, mínimo de 1,5R. Uma tentativa por varredura. Ordem limitada só conta se o preço **atravessar** o nível, e as que não pegaram também são contadas.

**Aprova para a próxima fase** só se: pelo menos 0,05R líquido, limite inferior de 95% (sorteio por semanas) acima de zero em 2018–22 **e** 2023–26, os três ativos positivos e resultado acima de 95% de entradas sorteadas com o mesmo stop e alvo. Aprovar mesmo exige dado novo, a partir de 30/12/2026, ou moedas ainda não usadas. **Um teste, sem variantes.**

**Expectativa honesta:** a leitura do SMC sozinha mostrou quase nada antes do custo. A ordem limitada economiza parte do spread, mas costuma pegar justamente os movimentos que falham. A chance de reprovar é alta.
