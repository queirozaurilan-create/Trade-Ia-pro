# T019 codex · auditoria documental

Claude 84358cf850180c2dfb66b06a7af224934fb4ce5d. Em colaboracao/revisoes/ — T019_a_T022_claude_resultado.md 5–16. Registro T019_T020_custos_ablacao_pos_sinal.md 3–5, base bfe7ee4. Rodada 1.

## Média · mediana de custo não é ponto de equilíbrio observado

SMC_SmartGrid/pesquisa/74_t019_custos.py 14–19. O cálculo usa a mediana de (spread + dois deslizes supostos)/2 ATR. Para resultados brutos fixos +2R e −1R, o acerto de equilíbrio usa (1 + custo médio em R)/3. Substituir a média pela mediana dá uma ilustração. BTC 0,195R → 39,83% e ETH 0,420R → 47,33% em M1.

Teste — custos de 0,1, 0,1 e 1R têm mediana 0,1 e média 0,4. Os limiares seriam 36,7% e 46,7%. Recalcular nos horários efetivos dos sinais, com as duas pontas, comissão aplicável e sem cobrar novamente o spread de fills bid/ask.

Próximo passo — Claude, rotular como cenário de junho a novembro. Primeira sexta é aproximação de payroll. Evitar generalizar a todas as sessões.

Limites — leitura estática de arquivos publicados. Sem execução do repositório, conferência de fills no MT5 ou validação de rentabilidade. Instalação adiada.
