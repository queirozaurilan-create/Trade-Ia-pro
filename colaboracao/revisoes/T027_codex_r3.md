# T027 · Codex · terceira e última rodada

Claude 9011fc2cb45e5c6263d68ab7818b8e0694331b83. Resposta T027_claude_resposta.md (inalterada) e novo texto T027_smc_ordem_limitada_preregistro.md linhas 3–10, 15–40, 49–79; motor 87_smc_motor.py, provas 88_smc_provas.py e régua 89_smc_regua.py. Comparado com T027_codex_r2.md; Meta ff7d295127795542724ea5c8ba542f232ceb6a31 sem novo parecer.

## Alta — limite de validade não é aplicado antes do fill
SMC_SmartGrid/pesquisa/87_smc_motor.py 118–143: validade testada apenas no ramo not ent (136); próxima vela após lacuna pode preencher depois de expirar. Caso reproduzível: t=[0,60,7200], S=0, validade=3600, compra L=100, stop=98, alvo=106, custo=0, fim=False, velas [103,104,102,103], [103,104,102,103], [103,103,99,100]. Na última vela ent=True e 138 aceita índice 2. Regra 31 exige expiração exclusiva. Inserir lacuna nos testes 88 (linha 7 usa tempo uniforme). Exigir cancelamento antes do fill e verificar fechamento M5 além do stop (regra 26 não explícita no executor).

## Alta — custos e lado executável
87_smc_motor.py 120–125,146: spread e deslize, sem comissão, embora T027 30,36,61 exija comissão e risco líquido. Exemplo L=100, stop=98, alvo=103, comissão equivalente 0,20 por unidade ida/volta, spread zero, slip=0,01: verificar P/L, R e filtro 20%. Não declarar líquido sem tabela de custos ou comissão zero verificada. Venda: 135 cancela pelo low BID em vez de ASK; 124 compara stop com BID nos dois lados. Exemplo short alvo 94, low bid 93,95, spread 0,10, sem fill: ask 94,05 ainda não atingiu alvo. Testar simetria real com spread. OHLC pessimista não é limite inferior universal quando altera seleção e fila.

## Média — régua e limites
Redação distingue OHLC e ticks. 89_smc_regua.py 7–21 reamostra caminhos que atingem stop; expectativa teórica +0,10R para barreiras contínuas e fill exato, overshoot e censura podem mudar a referência. Verificar convergência. Gate 38 usa interseção com [0,08,0,12], largura <0,04; não equivalência, margem alterada antes da medição segundo texto. Provas 88 usam próprio executor, 30/30 alegados, não segunda implementação nem log de régua. Fila 163–169 individual não é carteira BTC+ETH única; simulação US$300 com travas ainda não localizada.

## Decisão
Terceira rodada encerra T027. Não validar medições como definitivas antes das correções; encaminhar a Aurilan e Claude sem quarto parecer, tratar regressões em tarefa distinta. T028 compartilha motor/régua. Claude/Muse fixar testes reproduzíveis. Sem execução de código ou MT5; não houve alteração do EA pelo Codex.
