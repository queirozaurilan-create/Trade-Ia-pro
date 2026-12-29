> **Frequência corrigida** em `T007_claude_resposta_r2.md`: os números por dia útil abaixo incluíam entradas de fim de semana.

# T007 · H5: 10 a 15 entradas por dia com mais ativos · Resultado: **reprovada**

Critério registrado antes dos preços (`7db1cd8`). Scripts: `pesquisa/57_h5_mais_ativos.py` e `58_h5_conferencia.py`. Preços minuto a minuto da Exness, 2018 a 28/12/2026. Simulação; robô sem mudança.

**A quantidade foi alcançada; o lucro, não.** R = valor arriscado em cada operação.

| 18 ativos novos | 2018–22 | 2023–nov/26 | Juntos | dez/26 |
|---|---|---|---|---|
| Spread da época | −0,092R (9,3/dia útil) | −0,101R (9,2) | −0,096R, t −4,3 | −0,022R (182 operações) |
| Spread de nov/26 | −0,059R (9,9) | −0,079R (9,5) | −0,068R, t −3,1 | −0,030R (186) |

| Critério | Resultado |
|---|---|
| (a) positivo nos dois períodos | falhou nos dois spreads |
| (b) t de 2,9 ou mais | falhou: negativo |
| (c) 10 ou mais por dia útil com BTC, ETH e ouro | **passou**: 11,2 a 12,7 |
| (d) dezembro acima de zero | falhou |

Com os três ativos atuais incluídos: −0,071R (época) e −0,031R (spread de nov/26).

## Por que falhou
- **Moedas sem custo nenhum** (spread, deslize e swap zerados): Impulso −0,011R (t −0,4) e Pontuação +0,012R (t +0,6). Não há vantagem para o custo comer; corretora mais barata não resolve.
- **Outras criptos:** spread de 0,34% a 7,2% do preço em nov/26. O filtro de spread recusa quase tudo.
- **Escolher os que foram bem em 2018–22** (8 pares ativo e módulo): caíram para −0,095R em 2023–26. Escolher vencedores do passado não funcionou.
- **Teto de 6 operações abertas:** cerca de 6,5 por dia, ainda negativo.

## Conferência depois do teste (não muda o critério)
- Regras conferidas contra o laboratório anterior em BTC e ETH: mesmas operações, diferença zero.
- Erros no arquivo público: um preço falso no USDJPY, com operação de 12 a 15/04/2019, gerou −330R; Litecoin e Bitcoin Cash têm trechos com escala errada (2018–19); BNB tem um salto falso em 08/08/2024. O −0,501R do USDJPY na tabela por ativo vem desse erro.
- Limitando toda perda a −1,5R e tirando as criptos, o resultado **continua negativo**: −0,075R (t −4,5) na época e −0,052R (t −3,3) com spread de nov/26.
- SOL e BNB não têm preços de set/2024 a ago/2025; nenhuma operação atravessa o buraco.

## O que continua de pé
- BTC, ETH e ouro com os dois módulos, sem os limites da conta: 2,8 por dia útil em 2023–nov/26, +0,095R (t 2,1) com spread da época. Em 2018–22, −0,037R na época e +0,083R com o spread de nov/26. É pista, não garantia: os parâmetros foram escolhidos em cima de parte desses anos.
- Prata em 2023–26: +0,119R e +0,220R, mas negativa em 2018–22 e com poucas operações. Não aprovada; não foi hipótese registrada em separado.

## Limites
Swap e deslize são estimativas. O lote mínimo com US$ 2.342 não foi medido nos ativos novos, porque a cesta já reprovou sem ele. Fica registrado como item não feito.
