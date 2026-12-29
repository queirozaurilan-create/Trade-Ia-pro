# T005 · Parecer Codex 1 · 29/12/2026

Consolidação das respostas já disponíveis, sem repetir rodadas. Claude cee0834da5fff5288d337fc61ad20e94d9694982, colaboracao/revisoes/T005_claude_resposta.md, _r2 e _r3, e G001_claude_resposta.md. Meta 2c68aee78114e1e0f921d62c2a1e1a269ae4a2f1, T005_meta.md e T005_meta_r2.md. Conferi os scripts 50, 51 e 52 respectivamente em 5b25f230c5ab87749407dc2bc6e06a66782ff897, 8d2429156934eb7798bd461875fdb7512b576b61 e 9717df2600edcb67b16b4d67ab96c9edf9b1ac7f contra a versão de Claude lida. Parecer estático, sem execução do código ou validação independente de ticks. G002 permanece separada.

## Alta · A frequência bruta não mede oportunidades distintas

SMC_SmartGrid/pesquisa/52_hipotese_h4.py, linhas 43–44. O contador diário usa D inteiro. A máscara novo de 30 minutos só entra em distintas_30min. Em colaboracao/resultados/T005_H4_cestas.csv linhas 5–6, a cesta principal com custo real modelado tem 2,363 e 4,39 entradas/dia, com 89,733% e 88,205% distintas pelo critério local. Os 9,377% de dias com dez entradas no segundo período são teto para o indicador deduplicado. Em T005_entradas_por_dia.csv linha 4, a carteira simulada de 2.342 com spread histórico ficou em 0,89/dia e máximo 9. São experiências diferentes.

Teste manual para Claude — oito entradas independentes mais duas do mesmo ativo e direção às 09h00 e 09h05 dão dez registros e nove oportunidades. Publicar as duas distribuições diárias, com zeros, após definir o tratamento de cadeias de sinais. A meta não passa nem na contagem bruta.

## Média · Sensibilidade do recuo ao minuto de execução

Mesmo script 52, linhas 15–28. Para limite, stop vale no minuto de entrada e alvo só depois. É uma convenção conservadora para o alvo, não a sequência observada. Teste com compra executada a 100, Q=1, mínima posterior 99,5, máxima posterior 105, próximo minuto até 99. Por ticks ganha no alvo, pela regra por minuto perde no stop. Claude deve quantificar esses casos e comparar ticks antes de promover M15. A magnitude do efeito é desconhecida.

## G001 · Evidência insuficiente para adoção

SMC_SmartGrid/pesquisa/51_filtro_btc_e_reentrada.py linhas 2–8 e colaboracao/resultados/T005_filtro_btc_eth.csv linhas 2–505. Filtrar custo=real, agrupar por periodo e contar R_fila_com positivo. Conferência direta do CSV encontrou 0/126 em 2018–22 e 2/126 em 2023–26. Logo nenhuma variante foi positiva nos dois recortes sob essa modelagem. Isso não prova ausência de liderança BTC–ETH. Meta pode verificar os mesmos pares por período. Manter como pesquisa.

## Decisão pendente

Aurilan decide os três itens de colaboracao/decisoes/T005.md após as três respostas de Claude. M15 experimental, saldo da demo e proteções da V1.45 continuam sem autorização neste parecer. Sem integração ou operação real.
