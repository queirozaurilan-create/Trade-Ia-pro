# SMC Smart Grid Sniper EA — V1.47

Robô para MetaTrader 5 (MQL5) que opera **BTCUSD**, **ETHUSD** e **XAUUSD** com leitura SMC, sete estratégias e um Smart Grid de risco fechado. Só a estratégia **Impulso** (Bitcoin, H4) vem ligada.

> **V1.47:** candidata atual, com as duas rodadas da auditoria corrigidas. Ver [docs/V147_RESULTADO.md](docs/V147_RESULTADO.md).
>
> **V1.46:** corrige a auditoria da V1.45, que não deve ser instalada. Ver [docs/V146_RESULTADO.md](docs/V146_RESULTADO.md).
>
> **V1.45:** correções de segurança, zonas limpas no gráfico, não opera sem preset nem com ordem sem confirmação. Só demo. Ver [docs/V145_RESULTADO.md](docs/V145_RESULTADO.md).
>
> **V1.44:** a reserva de risco sobrevive ao reinício do computador. **V1.43:** reserva de risco entre gráficos independente do relógio do Windows e renovada enquanto uma ordem não é confirmada.
>
> **V1.42:** trava entre gráficos independente do relógio do Windows e carteira testada com o custo da época. Ver [docs/V142_CUSTO_REAL.md](docs/V142_CUSTO_REAL.md).
>
> **V1.41:** correções da auditoria e presets de risco 0,25%, recomendados para rodar vários gráficos juntos. Ver [docs/V141_CORRECOES.md](docs/V141_CORRECOES.md).
>
> **Novo na V1.40:** módulo experimental Day trade M15/M5 para BTC, desligado por padrão, e pesquisa de M1 a H1. Ver [docs/V140_RESULTADO.md](docs/V140_RESULTADO.md).
>
> **Desde a V1.30:** Impulso em H1 para BTC e ETH, em um segundo gráfico ao lado da Pontuação H4. Ver [docs/V130_RESULTADO.md](docs/V130_RESULTADO.md).
>
> **Desde a V1.20:** estratégia G (Pontuação técnica, do indicador Pine), desligada por padrão. Positiva em H4 com nota máxima em BTC, ETH e ouro; negativa de M1 a H1 e em 5 outros ativos. Ver [docs/PONTUACAO_RESULTADO.md](docs/PONTUACAO_RESULTADO.md).
>
> **Estratégia Impulso:** uma regra, o Impulso em BTC H4, foi positiva em dados que nunca tinham sido usados. A vantagem é **pequena e irregular**, e ficou perto de zero nos últimos 17 meses. As outras estratégias não mostraram vantagem e vêm desligadas. **Use somente em demo.** Números em [docs/TESTES.md](docs/TESTES.md). Compilado no MetaEditor com 0 erros e 0 avisos. Falta o Strategy Tester com ticks da corretora.

![Painel](docs/img/painel_v149.png)

*Painel desenhado a partir dos objetos que o robô cria, no simulador. As fontes podem variar no MT5.*

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `MQL5/` | Código-fonte completo: 1 `.mq5` do robô, 18 `.mqh` e o script que exporta notícias |
| `Presets/` | `BTC_Impulso_H4.set` (comece por ele), `*_Pontuacao_H4.set` e `*_Impulso_H1.set` (experimentais) e `Estudo/`, com 20 presets sem vantagem comprovada |
| `Noticias/` | Modelo do CSV de notícias |
| `docs/` | Manuais (lista abaixo) |
| `tools/` | `analisar.py` (robustez) e `gerar_presets.py` |
| `pesquisa/` | Laboratório que testou 1.152 combinações de entrada e saída |
| `tests/` | Simulador de corretora, cenários de falha e `resultados.txt` |

O `.ex5` é gerado pelo MetaEditor (abra o `.mq5` e aperte **F7**) ou baixado pronto na aba **Actions** do GitHub, em *Compilar EA (MetaEditor)*.

## Manuais

1. [Instalação, demo e VPS](docs/INSTALACAO.md) — comece por aqui
2. [Parâmetros](docs/PARAMETROS.md)
3. [Estratégias e definições SMC](docs/ESTRATEGIAS.md)
4. [Fórmulas de risco](docs/RISCO.md)
5. [Códigos de bloqueio](docs/CODIGOS_DE_BLOQUEIO.md)
6. [Backtest, otimização e robustez](docs/BACKTEST.md)
7. [Resultados dos testes técnicos](docs/TESTES.md)
8. [Respostas técnicas e decisões de projeto](docs/RESPOSTAS.md)
9. [Resposta ao parecer do analista](docs/PARECER_RESPOSTA.md)
10. [Sistema de pontuação: resultado](docs/PONTUACAO_RESULTADO.md)
11. [Histórico de versões](CHANGELOG.md)

## Garantias verificadas no código

- Sem martingale: nenhum nível é maior que o primeiro, e a configuração que tentaria isso é recusada.
- Grid limitado (até 6 níveis, 2 a 4 nos perfis), com todos os lotes calculados **antes** da primeira ordem.
- Toda ordem sai com stop; o stop global nunca é afastado.
- Só mexe nas próprias posições (magic 260100 a 260109).
- Sem DLL, sem acesso à internet, sem prazo, sem trava por conta e sem pedido de senha.
