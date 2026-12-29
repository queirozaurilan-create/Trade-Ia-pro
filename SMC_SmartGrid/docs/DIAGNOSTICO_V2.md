# Diagnóstico do Trade IA Pro · 29/12/2026

Resposta à ordem "Projeto definitivo de evolução". Simulação própria com preços públicos da Exness; **não é o Testador do MT5 nem demo**.

## Em uma frase
Os sinais de M1 a M15 testados não pagam o custo, e a vantagem que o robô mostra em H1 e H4 é pequena e não está comprovada.

## Matriz de problemas

| Problema | Causa provável | Evidência | Gravidade | O que foi feito | Teste | Situação |
|---|---|---|---|---|---|---|
| Não faz 10 a 15 por dia | Impulso H1 e Pontuação H4 dão poucos sinais; no M1–M15 não há sinal que pague o custo | 0,9 a 1,1 por dia útil; T014, T021, T022 | alta | Dez testes novos, registrados antes | T021, T022 | Sem solução nestes dados |
| Lucro minúsculo | Vantagem de +0,03R em moedas inéditas, com zero no intervalo | T018 | alta | Ablação das peças, abaixo | T020 | Não comprovado |
| Custo come o M1 | Vela pequena para o spread | 0,17R a 0,42R por operação | alta | Tabela por ativo e tempo | T019 | Medido |
| Resultado depende de poucos negócios | Trailing longo: muitas perdas pequenas e poucos ganhos grandes | Sem os 5 melhores: +145 de +359 (2023–26) e −145 (2018–22) | alta | Métrica no relatório | `tools/desempenho.py` | Aberto |
| SMC não influi nas duas estratégias principais | O Impulso e a Pontuação têm regra própria | T020: resultado idêntico com SMC desligado | média | Documentado | T020 | Confirmado |
| Banca de US$ 2.342 recusa sinais | Lote mínimo do BTC | 3,9% ao ano contra 10,8% com US$ 10 mil, na simulação | média | Tabela de banca; risco não foi aumentado | T015 | Decisão do dono |
| Trava falsa com histórico ilegível | Saldo mudava sem conferência | Cenário `v148_leitura` | alta | V1.48 | 277 de 277 | Corrigido no simulador; falta no MT5 |
| Ordem sem confirmação ou repetida | Falhas entre gráficos e reinício | Auditorias T005, T011 e C001 | alta | V1.45 a V1.48 | Suíte de falhas | Corrigido; falta conferência independente da V1.47 e V1.48 |
| Simulador pode divergir do MT5 | Nunca comparado | Não há acesso ao MT5 daqui | alta | Referência e comparador | [Procedimento](EQUIVALENCIA_MT5_E_DEMO.md) | **Pendente, depende do PC do dono** |
| Deslize e latência reais desconhecidos | Só a demo mede | Uso 0,005% por ponta, suposto | média | Estresse de 1,5x a 3x | T019 | Pendente, demo |
| Controle estatístico da T020 errado | Média do próprio mês contaminada | 20% de falsos efeitos num passeio aleatório | média | Trocado e conferido: 4% | `77 ... testa` | Corrigido |
| Dados com falha | Fonte pública | Nenhum minuto repetido, fora de ordem ou impossível; 46 minutos de ouro com spread zero; 1 buraco de 48 h nas criptos | baixa | Conferido | `79_m004_e_dados.py` | Aceitável |

**Não encontrei no repositório** (procurei nos cinco branches e no arquivo zip) as listas "48 famílias", "35 frentes" e "13 acréscimos do Riomec". Se existirem em conversa com outra IA, mande o texto.

## Ablação: o que cada peça do robô faz

O EA V1.48 rodou 72 vezes, mudando uma peça de cada vez. BTC e ETH, spread da época, US$ 100 mil por ativo. Resultado em R por operação:

| Impulso H1 | Operações 2023–26 | 2023–26 | 2018–22 | Leitura |
|---|---:|---:|---:|---|
| Como está | 1.316 | +0,057 | −0,020 | base |
| Sem filtro H4 | 1.975 | +0,031 | +0,019 | sem efeito medido |
| Aceita vela menor (0,6 ATR) | 2.304 | +0,021 | +0,011 | sem efeito medido |
| Só vela muito forte (1,8 ATR) | 631 | +0,138 | +0,150 | sem efeito medido em 2023–26; ver T023 |
| Trailing curto (2 ATR) | 1.648 | +0,004 | −0,073 | sem efeito medido, com tendência a piorar |
| Trailing longo (5 ATR) | 993 | +0,071 | −0,014 | sem efeito medido |
| Sem filtro de spread | 1.391 | +0,053 | −0,028 | sem efeito medido |
| Sem SMC; sem sessão; sem limite diário | 1.316 | +0,057 | −0,020 | **idêntico: não atuam** |

| Pontuação H4 | Operações 2023–26 | 2023–26 | 2018–22 | Leitura |
|---|---:|---:|---:|---|
| Como está | 662 | +0,093 | −0,076 | base |
| Nota 9 | 1.458 | +0,046 | −0,042 | sem efeito medido |
| Nota 6 | 1.819 | +0,027 | −0,031 | sem efeito medido |
| Sem reentrada | 523 | +0,043 | −0,168 | **piora: manter a reentrada** |
| Só o alvo 1 | 755 | +0,010 | −0,082 | **piora: manter o alvo 2** |
| Sem filtro de spread | 679 | +0,103 | −0,061 | sem efeito medido |
| Sem SMC; sem limite diário | 662 | +0,093 | −0,076 | **idêntico: não atuam** |

- **Afrouxar dá mais operações com menos ganho em cada uma.** Baixar a nota ou aceitar vela menor quase dobra ou triplica a quantidade, mas o total do ano não melhora de forma comprovada em nenhum dos períodos.
- **RSI, VWAP e ADX** ficam dentro da nota da Pontuação; não foram retirados um a um. Breakeven, parciais e regime não atuam nestas duas estratégias.
- **T023, vela muito forte nas oito moedas de fora:** +0,079R em 2.222 operações, mas o intervalo vai de −0,014 a +0,177 e a diferença contra a regra atual inclui zero. **Não passou.** É a pista menos ruim que sobrou, e aponta para menos operações, não mais. Só volta com dado novo.

## Estratégias reprovadas

| Origem | O que era | Por que caiu |
|---|---|---|
| V1.40 | 21 módulos (BOS, CHoCH, FVG, Order Block, varredura e outros) × 18 saídas | Negativos com custo em M1–M15 |
| Parecer 5 | 52.224 combinações da Pontuação | Nenhum ganho estável |
| H5 a H10 | Mais ativos; rompimento com compressão e volume; velocidade do spread; recuo à EMA 20; abertura com reteste; varredura com retomada | T007 a T012 |
| H11 | Intensidade de cotações, 705 milhões de ticks | T013, M004 |
| 972 combinações | Doze regras × tempos × saídas | T014; as 3 que sobraram caíram na T017 |
| C1 | Expansão de volatilidade | T016: −0,003R |
| T023 | Impulso só com vela acima de 1,8 ATR | Zero no intervalo nas oito moedas |
| H12 a H17 | Noite do BTC, atraso do ETH, última meia hora, área de ruído, filtro aprendido | T021, T022 |

**Aprovadas: nenhuma.** Candidatas só para demo: Impulso H1 e Pontuação H4 em BTC e ETH.

## O que não foi construído, e por quê
- **Motor adaptativo, seleção por regime e aprendizado de máquina:** escolher entre estratégias só ajuda se alguma tiver vantagem. O filtro mais simples foi testado (H16) e não passou.
- **Grid:** continua desligado; a condição da ordem (base com lucro sem grid, fora da amostra) não foi atingida.
- **Modos e número V2.00:** a V1.48 segue como candidata. Mudar o nome sem melhora real seria enganoso.

## Parada científica
A ordem manda parar depois de dois ciclos sem aprovação. Foram dois ciclos e dez testes, todos reprovados. Não aumentei risco, não usei martingale nem grid e não mudei critério depois do resultado.

**Volto a pesquisar gatilhos** com dado novo de verdade: preços a partir de 30/12/2026, custo bem menor em outra conta, ou diferença grande entre simulador e MT5.

**Próximo passo de maior valor:** o teste no MT5 e a demo ([roteiro](EQUIVALENCIA_MT5_E_DEMO.md)).
