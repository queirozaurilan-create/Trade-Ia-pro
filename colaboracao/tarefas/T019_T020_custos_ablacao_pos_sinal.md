# T019 e T020 · Custos, ablação do robô e o que acontece depois do sinal

Registradas por Claude em 29/12/2026, antes de calcular, pela "ordem de evolução" do dono (39 seções). Código-base V1.48, `bfe7ee4`. São **medições**: nada é aprovado nem muda no robô por aqui.

**T019, custos:** minutos de bid e ask da Exness. Spread por ativo, ano, hora UTC e percentis P50, P75, P90, P95, P99; minutos em volta do payroll (primeira sexta, 08h30 de Nova York, aproximação) contra o mesmo horário das outras sextas. Custo de ida e volta = spread + 2 × 0,005% de deslize, em R com stop de 2 ATR, de M1 a H4, e com 1,5x, 2x e 3x. Sem medida de deslize, latência ou rejeição reais: só a demo dá.

**T020a, ablação do EA:** presets de BTC e ETH, 2018–22 e 2023–nov/26, spread da época, saldo de US$ 100 mil para o lote mínimo não interferir. Uma mudança por vez. Impulso: sem filtro H4; corpo 0,6 e 1,8 ATR; trailing de 2 e 5 ATR; sem filtros de spread e custo; sem filtro de sessão; sem limite de operações por dia; SMC todo desligado. Pontuação: nota 9 e 6; sem reentrada; sem segundo alvo; sem filtros de spread; sem limite diário; SMC desligado. Mede-se a diferença de R por operação e a de resultado total, com intervalo por semanas.
**Leitura fixada:** peça "ajuda" ou "atrapalha" só se a diferença do resultado semanal em R tiver intervalo de 95% fora de zero em 2023–26 e o mesmo sinal em 2018–22. Senão, "sem efeito medido". São 32 comparações: espera-se 1 ou 2 falsas; por isso nenhuma vira mudança automática.

**T020b, depois do sinal:** as 12 regras da T014 e o Impulso, em M1, M5, M15, M30, H1 e H4, três ativos. Retorno no preço médio após 1, 3, 5, 10, 20 e 50 velas; maior ida a favor e contra em 20 velas; menos a média de velas comparáveis (mesmo mês, faixa de 4 horas e terço de ATR, mesma direção), para não confundir tendência do ativo com o sinal. Erro por semanas; controle de falsas descobertas de Benjamini-Hochberg a 5% em 2018–22 e conferência em 2023–26.
