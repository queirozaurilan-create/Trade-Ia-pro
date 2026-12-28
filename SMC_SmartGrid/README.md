# SMC Smart Grid Sniper EA — V1.00

Robô para MetaTrader 5 (MQL5) que opera **BTCUSD** e **XAUUSD** com leitura SMC, cinco estratégias escolhidas pelo regime do mercado e um Smart Grid de risco fechado.

> **Situação da V1.00:** o código está completo e passou em 163 testes de engenharia. **Nos testes com preços reais ele não mostrou vantagem consistente:** 13 dos 14 presets perderam entre 2021 e meados de 2025. **Use somente em demo.** Números em [docs/TESTES.md](docs/TESTES.md). Falta confirmar a compilação no MetaEditor.

![Painel](docs/img/painel_btc.png)

*Painel desenhado a partir dos objetos que o robô cria, no simulador. As fontes podem variar no MT5.*

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `MQL5/` | Código-fonte completo: 1 `.mq5` do robô, 17 `.mqh` e o script que exporta notícias |
| `Presets/` | 14 arquivos `.set`: 7 para BTC e 7 para ouro |
| `Noticias/` | Modelo do CSV de notícias |
| `docs/` | Manuais (lista abaixo) |
| `tools/` | `analisar.py` (robustez) e `gerar_presets.py` |
| `tests/` | Simulador de corretora, cenários de falha e `resultados.txt` |

O `.ex5` é gerado pelo MetaEditor: basta abrir o `.mq5` e apertar **F7**.

## Manuais

1. [Instalação, demo e VPS](docs/INSTALACAO.md) — comece por aqui
2. [Parâmetros](docs/PARAMETROS.md)
3. [Estratégias e definições SMC](docs/ESTRATEGIAS.md)
4. [Fórmulas de risco](docs/RISCO.md)
5. [Códigos de bloqueio](docs/CODIGOS_DE_BLOQUEIO.md)
6. [Backtest, otimização e robustez](docs/BACKTEST.md)
7. [Resultados dos testes técnicos](docs/TESTES.md)
8. [Respostas técnicas e decisões de projeto](docs/RESPOSTAS.md)
9. [Histórico de versões](CHANGELOG.md)

## Garantias verificadas no código

- Sem martingale: nenhum nível é maior que o primeiro, e a configuração que tentaria isso é recusada.
- Grid limitado (até 6 níveis, 2 a 4 nos perfis), com todos os lotes calculados **antes** da primeira ordem.
- Toda ordem sai com stop; o stop global nunca é afastado.
- Só mexe nas próprias posições (magic 260100 a 260109).
- Sem DLL, sem acesso à internet, sem prazo, sem trava por conta e sem pedido de senha.
