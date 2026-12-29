# T024 · Estamos testando o que o dono pediu? Medições da auditoria

Registrada por Claude em 29/12/2026, antes de medir (só vi uma rodada de teste do tempo de execução: ETH, M5, jun–nov/2026, −0,030R em 401 operações). É **diagnóstico**: nada aqui aprova estratégia nem muda o robô, os presets ou a V1.48.

**Por quê:** as estratégias SMC originais (A a E, em M5 com M1, M15 e H1) foram reprovadas com velas da Binance, spread fixo de US$ 18 no BTC e PAXG no lugar do ouro. Nunca foram refeitas com preços da Exness, e o ETH nunca teve preset SMC.

**1. A régua é neutra?** Passeio aleatório sem custo, com a volatilidade real de cada minuto: o laboratório e o próprio EA devem dar perto de 0R. Controle positivo: a mesma série com vantagem plantada deve ser detectada. Falhou se o passeio aleatório der média com intervalo de 99% fora de zero e além de 0,02R.

**2. O SMC está certo no código?** Reescrevo topo e fundo, BOS, CHoCH, FVG e varredura só a partir da definição do dono, em outra linguagem, e comparo evento por evento com o motor do robô.

**3. O pedido original, com os preços certos.** EA V1.48, spread da época, swap e deslize de sempre, US$ 100 mil, travas de perda soltas para medir o período inteiro. BTC, ETH, ouro; 2018–22 e 2023–nov/26. Configuração base "do dono": M5, refino M1, confirmação M15, tendência H1, nota 70, estratégias A, B, D e E ligadas, grid desligado, demais valores do preset Scalping_M5. Uma mudança por vez:

| Variante | Pergunta |
|---|---|
| sem filtro de sessão e liquidez | O filtro que o dono pediu como opcional barra o que presta? |
| sem filtro de spread | Idem para o spread |
| sem refino em M1 | A confirmação atrasa e piora? |
| nota mínima 0 | A nota ajuda? |
| sem gestão (sem breakeven, parciais, trailing, saída por estrutura e regime; fica stop, alvo e tempo) | A gestão corta ganho? |
| custo zero | Falta direção ou sobra custo? |
| M15 (refino M5, H1, H4) | O tempo maior resolve? |
| M1 (preset Scalping_M1) | Idem, para baixo |

**Leitura fixada:** diferença por semana, sorteio de semanas. "Peça prejudica" só se tirar a peça melhora com 95% em 2023–26 e no mesmo sentido em 2018–22. "Sem vantagem" se nem com custo zero o limite de 95% passa de zero. "Custo" se com custo zero passa e com custo não. São 24 comparações por período: 1 ou 2 falsas são esperadas. Se alguma configuração tiver ≥ 0,05R e limite inferior acima de zero nos dois períodos, vira **hipótese para dado inédito**, não aprovação.

**4. Funil e oportunidades perdidas.** Movimento relevante, fixado antes: perna de zigue-zague de pelo menos 4 ATR(14) do H1, revertida por 2 ATR. Período: 2023–nov/26, quatro presets de cripto e o do ouro, US$ 2.342. Para cada perna, o que o robô decidiu com o que sabia na hora. O tamanho da perna só é conhecido depois; por isso comparo com quantas vezes o mesmo começo de movimento **não** virou perna.
