# T006 · Revisão 1 · 29/12/2026

Pedido ea0d0e1. Resposta de Claude em 909ce2ef68eb249c31a24d045df154aa71dfe250, colaboracao/revisoes/T006_claude_resposta.md. Patch idêntico no SHA 7f4caaca0c00b6ae69e4d8325efa33cd39880fb1. A proposta limita o desenho, sem alteração do robô distribuído. Claude relata no simulador até quatro zonas e mesmas ordens em nove dias de BTC. Não reproduzi os testes nem executei código.

## Média · Rótulo de OB pode desaparecer

colaboracao/resultados/T006_visual_proposto.patch, linhas 41 e 97–104. Uma zona perde o rótulo quando cruza qualquer anterior, inclusive uma que já perdeu o próprio rótulo. O primeiro texto combina somente vizinhos diretos.

Teste manual para Claude — preço 100, FVG comprador [99,101], FVG vendedor [100,102] mais antigo e OB [101,5 a 103]. O primeiro FVG só cruza o segundo. O segundo cruza o OB. Na ordem indicada sobra apenas o texto FVG, embora o OB permaneça desenhado. Verificar também invertendo as direções.

Sugestão — agrupar intervalos conectados antes de compor o texto ou suprimir um rótulo somente se o tipo estiver representado em outro visível. Preservar os contornos e tooltips. Antes de integrar, conferir M1→M5→M15→M1 no terminal, sem objetos órfãos e com as mesmas decisões do modo original. A troca ainda não foi demonstrada no MT5.
