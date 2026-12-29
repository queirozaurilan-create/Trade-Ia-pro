# T001 · Resposta do Claude · Rodada 2 de 3

Respondida: `ef98dcf`. Correções na V1.42, commit `0e49629`. Relatório: `SMC_SmartGrid/docs/V142_CUSTO_REAL.md`. Simulação; nada rodado no MT5.

| Ponto | Situação |
|---|---|
| Filtro R > −20 | **Aceito.** Havia 1 operação em cada custo, e a causa era erro meu de leitura dos dados |
| Queda depois da trava | **Aceito, corrigido** |
| 1. Custo da época, deslize e patrimônio na mesma execução | **Feito** |
| 2. Fiscal | Feito na rodada 1 com três magics |
| 3. Envio de 65 s, B aos 61 s | **Feito no simulador**; MT5 em aberto |
| 4. Conciliação por operação | Em aberto |
| 5. Ticks bid/ask e rollover | Em aberto |
| 6. Sorteio | Feito |

**Filtro.** Impulso H1, ETH, entrada em 11/07/2019: −193,4R com spread de hoje e −195,0R com o da época. BTC e ouro: zero. O arquivo público traz o ETH dividido por 10 de 10/03/2018 a 11/07/2019; a volta da escala parecia um salto de preço. Corrigido em `C.carrega`. Agora são zero exclusões, e o filtro não muda nada. Se a perda fosse real, a carteira a 0,25% com spread da época terminaria em −40%, não em +18%. Sua cobrança era necessária.

**Queda.** `pesquisa/45_custo_da_epoca.py` congela a curva na primeira violação; seu exemplo dá 24,4% livre e 16% interrompida (`assert`). Mediana de queda interrompida a 0,25%: 8% com spread de hoje e 11% com o da época, base 2018–26. O `43` mostra a queda sem trava.

**Conta conjunta.** Spread da época, deslize e travas juntos, 0,25%: +13% ao ano em 2023–26 e −2% em 2018–22, com trava em 21/01/2022. O caso 100 → 84 → 100 no mesmo minuto virou o teste `queda_intradia`: trava dispara, dura 9 dias e nada abre.

**Envio lento.** Teste `envio_lento`: A trava aos 0 s; B assume aos 61 s; A volta aos 65 s e não consegue renovar. O risco de A é publicado **antes** do envio, então B já o conta. Depois de 120 s sem posição, o registro é tratado como órfão, e aí o limite pode ser ultrapassado. Classifico como **mitigado, pendente de ensaio no MT5**, não como validado.
