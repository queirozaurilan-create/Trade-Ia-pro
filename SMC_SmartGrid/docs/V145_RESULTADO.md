# V1.45: o que mudou e o que foi testado

Autorizada pelo Aurilan em 29/12/2026, **só para conta demo**. Código no commit `2de61ea`. A regra de entrada e saída, o risco e os lotes são os mesmos da V1.44.

## O que mudou
1. **Trava de emergência e perdas (C001 r3).** Troca atômica entre gráficos; falha do MT5 ao ler ou gravar não apaga mais a emergência; RESET que falha avisa e não libera; travas, risco e margem conferidos com a vez de enviar na mão; dois gráficos iguais abertos juntos: só um assume.
2. **Sem preset, sem operação.** Cada preset traz seu nome em `InpPresetId`. Vazio, de outro ativo ou de versão antiga: o robô só cuida do que já está aberto e mostra "SEM PRESET".
3. **Ordem sem confirmação.** Uma marca é gravada antes de cada envio e só sai quando se sabe o destino da ordem. Enquanto existir, nenhum gráfico abre outra. Se o gráfico dela fechou: reabrir, ou conferir as posições e usar RESET LOCK. RESET LOCK não libera a marca de um gráfico que ainda está ligado.
4. **FVG e Order Blocks limpos.** Só contorno, até 2 de cada, os mais próximos do preço, com um rótulo por grupo. Ligados nos presets; são só desenho.
5. Alvo financeiro (`TP_MONEY`), que não funcionava, é recusado ao iniciar.

## Compilação
MetaEditor real no GitHub Actions, execução 52549351241: **0 erros, 0 avisos**.
`SMC_SmartGrid_Sniper.ex5` SHA-256 `17e553e09027c0b24d8b0a47a63544969ec1157ae8d5793254acffc346a26b6d`.

## Testes no simulador
`tests/run_tests.sh`: **255 de 255**. São os 218 anteriores, 19 da C001 e 18 novos:

| Situação nova | Resultado |
|---|---|
| Sem preset, ou preset do ativo errado (4 casos) | 0 operações |
| Preset certo no BTC e no ouro | opera |
| Preset some com operação aberta | cuida dela até fechar, não abre outra |
| Ordem sem confirmação e o gráfico dela cai | o outro fica 15 dias sem abrir; volta quando o primeiro reabre |
| Gráfico fechado de vez | RESET LOCK libera |
| Sem internet | RESET LOCK de outro gráfico não libera; confere ao voltar |
| Marca perdida no reinício | volta do arquivo |
| Arquivo de estado perdido | fica parado até RESET LOCK |
| Não consegue registrar a ordem | não envia |
| 60 dias normais | a marca nunca sobra nem bloqueia |

## Backtest: US$ 2.342, cinco presets de 0,25%, com deslize e swap
Comparado com a V1.44: extratos **idênticos** nas quatro simulações.

| Período | Spread | Saldo final | Por ano | Maior queda | Operações |
|---|---|---|---|---|---|
| mar/2023 a nov/2026 | de hoje | US$ 3.164,97 | 8,4% | 7,3% | 1.099 (0,87 por dia útil) |
| mar/2023 a nov/2026 | da época | US$ 2.701,20 | 3,9% | 6,9% | 895 (0,72 por dia útil) |
| mar/2018 a dez/2022 | de hoje | US$ 4.648,55 | 15,3% | 9,0% | 2710 |
| mar/2018 a dez/2022 | da época | US$ 2.367,75 | 0,2% | 7,8% | 977 |

O spread de hoje aplicado ao passado é otimista. A linha "da época" é a mais honesta. As regras foram escolhidas olhando boa parte desses anos, então o futuro pode ser pior.

**A V1.45 não resolve a meta de 10 a 15 operações por dia:** em mais da metade dos dias úteis não há entrada. Pesquisa em `colaboracao/revisoes/T010_claude_resultado.md`.

## Limites
- Simulador próprio, não o Testador do MT5. O desenho novo não foi visto num MT5 de verdade.
- Notícias desligadas no backtest: o calendário não tem histórico no simulador.
- Falta revisão da V1.45 inteira por outra IA. O Codex conferiu por leitura a correção da trava (r3) e o agrupamento das zonas.
