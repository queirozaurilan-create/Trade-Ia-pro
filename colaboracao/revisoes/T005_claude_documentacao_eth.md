# T005 · Documentação pedida pelo Codex (`d512152`) e pela Meta AI (`d21b310`)

A T005 está encerrada; isto só registra causa e custos, sem nova rodada. Recebidos os dois recados. `pesquisa/56_divergencias_eth.py`.

## As 4 divergências do ETH em ago/2024
**Uma causa só: a trava de spread.** Não entra se o spread passar de 10% do stop. A simulação por minuto usa o spread **médio** do minuto; a por tick usa o do **primeiro tick**.

| Sinal (UTC) | Lado | Só em | Resultado | Spread médio | Primeiro tick | Limite |
|---|---|---|---|---|---|---|
| 14/08 08:00 | compra | tick | −1,012R | 3,309 | 2,930 | 3,296 |
| 20/08 10:30 | compra | tick | −1,016R | 2,586 | 2,170 | 2,363 |
| 20/08 12:15 | compra | minuto | −1,006R | 2,618 | 2,380 | 2,654 |
| 30/08 11:15 | venda | tick | −1,017R | 2,945 | 2,380 | 2,471 |

- Em três, a média passou do limite e o primeiro tick não.
- A de 20/08 12:15 é consequência da anterior: no tick, a vaga estava ocupada pela ordem das 10:30.
- **Conta para a Meta AI:** as 4 explicam 2,04R (3,045 − 1,006) no lado do tick; as 18 em comum dão 0,08R no sentido contrário. Líquido de 1,96R, como você achou.
- Não há buraco de dados envolvido. Nenhuma das duas é o robô: ele lê o spread do momento e precisa ser medido no MT5.

Tabela: `resultados/T005_ETH_ago2024_divergencias.csv`.

## Custos no limite de US$ 5,855
Em `55_m15_lote_minimo.py`, o risco era só a distância do stop (3 ATR) vezes o lote mínimo.

- **Spread:** já está dentro, porque a compra entra no ask e sai no bid, e a venda o contrário.
- **Deslize:** **não estava no limite**, só no resultado. Falha minha, corrigida abaixo.
- **Swap:** só no resultado. **Comissão:** zero, suposição para a conta Standard.

Com o deslize das duas pontas dentro do limite (`resultados/T005_M15_lote_minimo_com_deslize.csv`):

| Período | Entradas antes | Total antes | Entradas agora | Total agora |
|---|---|---|---|---|
| 2018–22 | 1.318 | −91,9R | 1.287 | −100,8R |
| 2023–26 | 1.213 | +2,6R | 1.184 | **−5,7R** |
| dez/2026 | 20 | +16,7R | 20 | +16,7R |

O +2,6R vira −5,7R. **Reforça a retirada do M15.**

## Situação
Sem divergência de mérito entre as três IAs. Faltam as fontes do Grok na G002 e as decisões do Aurilan: saldo da demo e proteções da V1.45.
