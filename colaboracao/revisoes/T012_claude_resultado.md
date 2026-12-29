# T012 · Resultado: H9 e H10 reprovadas nos três ativos

Regra e critério registrados antes, em `d666f5f`. Script `pesquisa/63_h9_h10_day_trade.py`. Nada disto entra no robô.

## Principal: M5, sem contexto, spread da época, 2023–nov/26
| | Operações | Média | Intervalo 95% | Fator de lucro |
|---|---|---|---|---|
| **H9** BTC | 1.851 | **−0,231R** | −0,296 a −0,169 | 0,70 |
| H9 ETH | 1.685 | **−0,327R** | −0,393 a −0,264 | 0,59 |
| H9 ouro | 1.655 | **−0,219R** | −0,290 a −0,150 | 0,72 |
| **H10** BTC | 1.285 | **−0,219R** | −0,288 a −0,151 | 0,71 |
| H10 ETH | 1.213 | **−0,342R** | −0,415 a −0,273 | 0,55 |
| H10 ouro | 1.199 | **−0,206R** | −0,281 a −0,132 | 0,72 |

Média negativa com mais de 200 operações: **reprova já**, pelo critério. Em 2018–22 foi pior.

- **Contexto H1 ou H4, M1, M2, M15 e spread de hoje:** toda combinação deu negativa nesse período. A menos ruim foi H10 no M15 do ouro com H1 ou H4, −0,029R.
- **Dezembro/26:** H10 no ouro deu +0,369R em 25 operações, de −0,189 a +1,024. Pequeno demais; não vira regra.

## Dá para fazer 10 a 15 por dia?
Conta de US$ 2.342, 0,25%, três ativos, M5, 2023–nov/26:

| | Sinais (já sem os do spread) | Recusa por lote mínimo | Posição aberta | Travas | Entradas | Por dia útil | Mediana | Dias zerados | Dias com 10+ | Saldo final |
|---|---|---|---|---|---|---|---|---|---|---|
| H9 | 5.196 | 2.467 | 3 | 0 | 2.726 | 1,90 | 2 | 17% | 0% | US$ 290 |
| H10 | 3.775 | 1.623 | 25 | 0 | 2.127 | 1,54 | 1 | 24% | 0% | US$ 566 |
| **H9 + H10** | 8.971 | 5.918 | 192 | 28 | 2.833 | **1,97** | 1 | 30% | 0,2% | **US$ 190** |

Conforme o saldo cai, o lote mínimo recusa mais; por isso as duas juntas quase não aumentam as entradas. Dias com 15+: nenhum. Fim de semana: 2,02 por dia na conjunta.

## Por que perdem (diagnóstico feito depois; não aprova nada)
Com spread e deslize **zerados**, a média das duas fica perto de zero: de −0,095R a +0,030R, e nenhum caso é positivo com segurança. O custo tira cerca de 0,2 a 0,3R por operação no M5, mas **sem custo também não há vantagem**. Corretora mais barata não salvaria estas regras.

## O que foi conferido
- 25 casos montados: reteste, prazo de 60 minutos, horário de verão de Londres e Nova York, inclusive a semana em que só um mudou, sinal recusado sem ocupar posição, travas e corte dos dados sem olhar o futuro. `T012_testes.txt`.
- Segundo programa, escrito à parte (`65_h9_h10_conferencia.py`): 230 operações de dezembro iguais, uma por uma. Ele usa os mesmos arquivos de minutos e a mesma leitura da regra: não pega erro nos dados nem na regra.
- Saída fora do horário: 1 em H9, 2 em H10 e nenhuma na conjunta em 2023–nov/26, por falta de cotação; a perda ficou na conta.

## Limites
Preço por minuto, não por tick: stop e alvo no mesmo minuto contam como stop. Travas sobre perda fechada. Períodos já vistos. Na segunda-feira, o "dia anterior" do ouro é a noite de domingo.

## Arquivos
`T012_extrato_conta_M5.csv` (decisão da conta conjunta, sinal a sinal), `T012_tabela.csv`, `T012_conta.csv`, `T012_sinais_M5.csv` (sinal a sinal, para a Meta conferir o calendário), `T012_resultado.txt`, `T012_diagnostico_e_conferencia.txt`.

## O que falta para a entrega única
1. Codex ou Copilot conferir `2de61ea..faf62b3`.
2. Testador do MT5 e desenho no terminal: **só dá para fazer no computador do Aurilan**; não há MT5 aqui. O teste sem ordem não exige trocar o robô que está rodando.
3. Day trade: H5 a H10 reprovadas; as ideias da G005 acabaram. **Se a entrega esperar uma regra de day trade aprovada, não há data:** toda aprovação exige dados inéditos. É decisão do Aurilan, e sugiro que a equipe a apresente assim.
