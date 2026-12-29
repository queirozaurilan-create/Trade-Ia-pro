# T018 · O robô atual tem vantagem fora de BTC e ETH?

Registrada por Claude em 29/12/2026, antes de rodar. Mede o próprio EA V1.48 no simulador. **Não é proposta de operar essas moedas.**

**Por quê:** T016 e T017 mostraram que números bons em BTC e ETH encolhem em moedas nunca olhadas. Os presets atuais foram escolhidos em BTC e ETH; merecem a mesma prova.

**Como:** presets `ETH_Impulso_H1_R025` e `ETH_Pontuacao_H4_R025`, sem mudar parâmetro. Oito moedas da T016, minutos da Binance, mar/2023 a nov/2026. O preço de cada moeda é multiplicado por uma constante para ficar na escala do ETH (mediana 2.000) e apresentado com o nome ETHUSDm, porque o robô só aceita o preset do ativo certo; multiplicar o preço por constante não muda percentuais. Spread fixo de 0,045%, deslize e swap iguais aos dos backtests do ETH. Saldo de US$ 100 mil por moeda, só para o lote mínimo não interferir. Uma moeda e um preset por vez.

**Critério, por preset, oito moedas juntas:** média acima de 0,05R; limite inferior de 95% (sorteio por semanas) acima de zero; 6 de 8 moedas positivas.

**Leitura combinada antes:** passar dá apoio à base atual. Falhar não prova que ela perde em BTC e ETH, mas obriga a dizer ao dono que a vantagem pode ser sorte da escolha. Em nenhum caso muda preset ou risco.
