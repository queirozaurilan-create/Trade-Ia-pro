# Resultados dos testes

Engenharia e resultado financeiro são coisas separadas. A engenharia passou. **Só uma das regras, o Impulso em BTC H4, mostrou vantagem em dados que eu nunca tinha usado, e ela é pequena e irregular.**

## 1. Engenharia: 170 de 170 verificações

O código do robô foi traduzido para C++ e executado, sem alterar a lógica, em um simulador de corretora que provoca falhas. Lista completa em [`tests/resultados.txt`](../tests/resultados.txt).

| Situação da especificação | Resultado |
|---|---|
| Queda de conexão com cesta aberta (90 min, 8 vezes) | Sem ordem duplicada, stops mantidos |
| Timeout após envio: ordem executada ou não | Localiza a ordem ou espera; nunca reenvia no escuro |
| Energia cai entre o envio e a resposta (15 vezes) | Ordem reencontrada em todas |
| Reinício com cesta aberta (120 vezes) | Estado idêntico |
| Arquivo de estado apagado ou corrompido | Posição adotada com o stop original |
| Spread 12× maior, margem insuficiente, lote mínimo incompatível | Bloqueia e explica |
| Stop global, perda diária, semanal e drawdown | Encerra, trava e mantém a trava após reinício |
| Mudança de regime e notícia com cesta aberta | Não expande; stops continuam sendo ajustados |
| Estratégia Impulso: 78 operações e 28 reinícios | Stop de 2 ATR, sem alvo, estado preservado; pior perda −0,99R |
| BTC e ouro ao mesmo tempo | Risco somado nunca passou do limite |
| Posições manuais e de outros robôs | Intactas, inclusive com CLOSE ALL e trava |
| Corretora ignora o stop ou recusa o fechamento | Repõe o stop ou encerra; insiste até fechar |
| Conta cent, netting, sufixos, horário de verão, repintura | Corretos |

Nas cerca de 60 mil cestas simuladas com preços reais, houve **zero** violação das regras: sempre com stop, stop nunca afastado, uma direção por cesta, nenhum lote maior que o primeiro e risco aberto dentro do limite.

**Compilação oficial:** MetaEditor 5.0.0.6416, no GitHub Actions: 0 erros e 0 avisos no robô e no script de notícias (28/12/2026). **O que falta:** o Strategy Tester com ticks reais da corretora.

## 2. Resultado financeiro com preços reais

**Como foi feito**
- Bitcoin: velas de 1 minuto BTCUSDT da Binance, de agosto de 2017 a novembro de 2026. Ouro: PAXG, de 2021 a 2026, uma aproximação do XAUUSD.
- Custos: spread fixo de US$ 18 no BTC (0,03% do preço no Impulso) e US$ 0,20 no ouro. Swap só no ouro; no BTC ele entra no cenário pessimista abaixo.
- Saldo inicial de US$ 10.000, sem filtro de notícias.
- **O simulador foi corrigido na V1.10.** Antes, o stop era executado um passo além do nível, o que piorava os números da V1.00. As tabelas abaixo já usam a execução certa.

**Isto não substitui o Strategy Tester** com os ticks da sua corretora.

### Impulso H4 no Bitcoin (preset recomendado para demo)

| Preset | Período | Operações | Acerto | Profit Factor | Retorno | Drawdown | Média (95%) |
|---|---|---|---|---|---|---|---|
| BTC_Impulso_H4 | 2018–2020 (intocado) | 200 | 42,5% | 1,63 | 28,7% | 7,0% | 0,256R (0,04 a 0,47) |
| com custo 2× | 2018–2020 (intocado) | 201 | 41,8% | 1,59 | 27,0% | 7,1% | 0,238R (0,02 a 0,45) |
| BTC_Impulso_H4 | 2021–jun/2025 | 286 | 39,9% | 1,50 | 32,2% | 4,2% | 0,225R (0,04 a 0,41) |
| com custo 2× | 2021–jun/2025 | 286 | 38,8% | 1,48 | 30,7% | 4,1% | 0,215R (0,03 a 0,40) |
| BTC_Impulso_H4 | jul/2025–nov/2026 | 114 | 29,8% | 1,08 | 1,8% | 6,8% | 0,026R (−0,26 a 0,32) |
| com custo 2× | jul/2025–nov/2026 | 114 | 29,8% | 1,07 | 1,6% | 7,0% | 0,016R (−0,27 a 0,31) |

O período de 2018 a 2020 só foi aberto depois de a regra estar escolhida. O período recente ficou praticamente no zero.

**Cenário pessimista, sem rearmar travas** (spread variando até 4×, slippage de US$ 20 a cada execução a mercado, swap de 0,02% ao dia e o extremo ruim sempre primeiro no minuto), de 2021 a nov/2026: +16,3%, drawdown de 8,0%, 401 operações, média de +0,093R (−0,06 a +0,25). Nenhuma trava de drawdown. Aqui o intervalo **inclui zero**.

### Bitcoin: presets de estudo

| Preset | Período | Operações | Acerto | Profit Factor | Retorno | Drawdown | Média (95%) |
|---|---|---|---|---|---|---|---|
| Conservative | 2021–jun/2025 | 688 | 48,4% | 0,95 | −3,3% | 9,9% | −0,013R (−0,09 a 0,07) |
|  | jul/2025–nov/2026 | 262 | 48,5% | 1,07 | 1,6% | 4,6% | 0,009R (−0,13 a 0,14) |
| Moderate | 2021–jun/2025 | 1822 | 46,3% | 0,90 | −33,8% | 38,8% | −0,041R (−0,09 a 0,01) |
|  | jul/2025–nov/2026 | 645 | 47,4% | 1,06 | 8,7% | 11,2% | 0,038R (−0,05 a 0,12) |
| Aggressive | 2021–jun/2025 | 3089 | 42,9% | 0,89 | −67,1% | 67,3% | −0,045R (−0,08 a −0,01) |
|  | jul/2025–nov/2026 | 1162 | 45,1% | 1,02 | 6,3% | 21,1% | 0,009R (−0,05 a 0,07) |
| Scalping_M1 | 2021–jun/2025 | 4311 | 46,0% | 0,87 | −39,7% | 40,2% | −0,048R (−0,08 a −0,02) |
|  | jul/2025–nov/2026 | 2047 | 47,0% | 0,91 | −15,8% | 22,1% | −0,027R (−0,07 a 0,01) |
| Scalping_M5 | 2021–jun/2025 | 3053 | 42,6% | 0,85 | −62,2% | 63,0% | −0,066R (−0,10 a −0,03) |
|  | jul/2025–nov/2026 | 1395 | 43,5% | 0,91 | −24,5% | 30,2% | −0,043R (−0,10 a 0,01) |
| SmartGrid | 2021–jun/2025 | 454 | 52,0% | 0,91 | −7,1% | 12,8% | −0,028R (−0,10 a 0,04) |
|  | jul/2025–nov/2026 | 156 | 55,1% | 1,31 | 8,1% | 4,6% | 0,092R (−0,03 a 0,22) |
| TrendFollowing | 2021–jun/2025 | 567 | 38,1% | 0,88 | −13,8% | 30,6% | −0,053R (−0,18 a 0,07) |
|  | jul/2025–nov/2026 | 174 | 39,1% | 1,48 | 19,5% | 8,5% | 0,227R (−0,06 a 0,52) |

### Ouro: presets de estudo

| Preset | Período | Operações | Acerto | Profit Factor | Retorno | Drawdown | Média (95%) |
|---|---|---|---|---|---|---|---|
| Conservative | 2021–jun/2025 | 607 | 47,9% | 0,86 | −6,4% | 7,5% | −0,060R (−0,14 a 0,02) |
|  | jul/2025–nov/2026 | 130 | 59,2% | 1,59 | 6,4% | 1,8% | 0,233R (−0,01 a 0,47) |
| Moderate | 2021–jun/2025 | 1247 | 49,6% | 0,95 | −11,1% | 16,1% | −0,024R (−0,08 a 0,03) |
|  | jul/2025–nov/2026 | 470 | 56,2% | 1,49 | 45,1% | 4,7% | 0,186R (0,08 a 0,30) |
| Aggressive | 2021–jun/2025 | 2524 | 46,4% | 0,83 | −71,5% | 72,6% | −0,073R (−0,11 a −0,04) |
|  | jul/2025–nov/2026 | 1060 | 48,0% | 1,11 | 42,9% | 19,1% | 0,060R (−0,01 a 0,13) |
| Scalping_M1 | 2021–jun/2025 | 6086 | 44,1% | 0,69 | −73,7% | 76,1% | −0,106R (−0,13 a −0,08) |
|  | jul/2025–nov/2026 | 3611 | 49,7% | 1,12 | 47,4% | 12,2% | 0,052R (0,02 a 0,09) |
| Scalping_M5 | 2021–jun/2025 | 3260 | 44,8% | 0,81 | −68,1% | 70,2% | −0,076R (−0,11 a −0,04) |
|  | jul/2025–nov/2026 | 1677 | 48,5% | 1,15 | 66,5% | 12,3% | 0,067R (0,01 a 0,12) |
| SmartGrid | 2021–jun/2025 | 289 | 53,6% | 1,05 | 2,0% | 4,6% | 0,024R (−0,06 a 0,10) |
|  | jul/2025–nov/2026 | 59 | 57,6% | 1,34 | 2,8% | 1,8% | 0,126R (−0,09 a 0,34) |
| TrendFollowing | 2021–jun/2025 | 417 | 43,4% | 0,90 | −7,9% | 15,5% | −0,036R (−0,16 a 0,08) |
|  | jul/2025–nov/2026 | 124 | 51,6% | 1,66 | 16,3% | 6,7% | 0,307R (−0,00 a 0,62) |

As duas tabelas de estudo rearmam a trava de drawdown toda semana, para medir o período inteiro.

### Os mesmos presets com as travas de verdade, de março de 2021 a novembro de 2026

| Preset | Retorno até parar ou até nov/2026 | Drawdown | Última operação |
|---|---|---|---|
| BTC_Conservative | −4,4% | 5,0% | 08/2022 |
| BTC_Moderate | −2,0% | 8,0% | 09/2021 |
| BTC_Aggressive | −9,5% | 10,0% | 04/2021 |
| BTC_Scalping_M1 | −5,4% | 6,0% | 04/2021 |
| BTC_Scalping_M5 | −6,0% | 8,0% | 03/2021 |
| BTC_SmartGrid | −7,1% | 8,1% | 12/2022 |
| BTC_TrendFollowing | −7,5% | 8,0% | 09/2021 |
| XAU_Conservative | −4,6% | 5,0% | 01/2022 |
| XAU_Moderate | −6,7% | 8,1% | 08/2021 |
| XAU_Aggressive | −6,2% | 10,0% | 04/2021 |
| XAU_Scalping_M1 | −5,6% | 6,1% | 03/2021 |
| XAU_Scalping_M5 | −7,3% | 8,1% | 04/2021 |
| XAU_SmartGrid | 5,0% | 4,6% | 11/2026 |
| XAU_TrendFollowing | −6,1% | 8,0% | 08/2021 |

**13 dos 14 bateram no próprio limite de drawdown e pararam**, a maioria no primeiro ano. É o que teria acontecido com você.

## 3. O que concluir

1. **`BTC_Impulso_H4` é o único candidato a demo.** Foi positivo no período intocado, no de desenvolvimento e no Ethereum. A vantagem é pequena, vem de poucos ganhos grandes e ficou perto de zero nos últimos 17 meses.
2. **Os presets antigos continuam sem vantagem.** No ouro, o período recente foi bom para quase todos, mas o anterior foi negativo. Isso indica fase de mercado, não uma regra que funciona.
3. **Scalping perdeu no Bitcoin nos dois períodos** e, no ouro, perdeu mais de 65% até meados de 2025.

A resposta completa ao parecer do analista está em [PARECER_RESPOSTA.md](PARECER_RESPOSTA.md).

## 4. Reproduzir
`tests/run_tests.sh` compila e roda as verificações (Linux, g++ e Python 3). `tests/converter_binance.py` prepara as velas da Binance. A pasta `pesquisa/` tem o laboratório de entradas.
