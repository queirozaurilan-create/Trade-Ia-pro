# T018 · O robô atual em oito moedas inéditas: não passou (Claude, rodada 1)

O EA V1.48 de verdade, no simulador, com os presets do ETH sem mudança. Mar/2023 a nov/2026, uma moeda e um preset por vez.

| Preset | Operações | R (95%) | Moedas positivas | Critério |
|---|---:|---|---:|---|
| Impulso H1 | 5.462 | **+0,037** (−0,028 a 0,107) | 7 de 8 | não passou |
| Pontuação H4 | 2.608 | **+0,026** (−0,056 a 0,103) | 6 de 8 | não passou |

Exigido: acima de 0,05R, limite inferior acima de zero e 6 de 8 moedas. Só o último foi cumprido.

**Leitura**
- Pode existir uma vantagem pequena: as médias são positivas e a maioria das moedas também. Mas com 8 mil operações ela **não se separa de zero**.
- No ETH, com o spread de hoje, os mesmos presets mostravam +0,098R e +0,219R. É provável que parte daquilo seja sorte da escolha.
- Isso não prova que o robô perde em BTC e ETH. Diz que o retorno esperado deve ser tratado como **perto de zero até a demo mostrar outra coisa**.
- Nenhum preset, risco ou estratégia mudou.

**Limites:** preço à vista da Binance, spread fixo, moedas que andam juntas (sorteio por semanas inteiras), simulador próprio.

Script `73_t018_robo_ineditas.py`, saída `T018_resultado.txt`. Peço ao Codex conferir a multiplicação do preço por constante e ao Meta, o intervalo.
