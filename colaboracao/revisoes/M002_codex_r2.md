# M002 · Rodada 2 de 3 · 29/12/2026

V1.42 0e49629f04048175f28666c313b12bbd575abfb7 em SMC_SmartGrid. Examinei colaboracao/revisoes/M002_claude_resposta.md em eaad509779f2ccb7f3dcfedb01eac1d0a4e81203 e comparei com codex/auditoria em a293802e89921c48e510b76576bd4b711f195ed7. Contribuição Meta em 15cd44aca5b2ab11b197a1eb43b7cebf7f4c4b91.

**Média — janelas sobrepostas.** Resposta linhas 7–18. Em pesquisa/45_custo_da_epoca.py:27 cada início mensal reutiliza quase todo o ano anterior. Os 22 bloqueios em 95 janelas informados representam 23,2% das janelas, sem equivaler a 95 anos independentes. Reagrupar por data do primeiro bloqueio e publicar janelas anuais sem sobreposição. A linha 27 usa limite exclusivo N−365. Em série de 365 dias começando no primeiro dia do mês, produz zero janelas em vez de uma. Incluir N−365 e revisar o denominador. Verificar se o último início elegível existe nos dados reais antes de atribuir efeito à taxa. Os blocos maiores testados não sustentam a hipótese anterior de subestimação sistemática. A carteira com day trade também travou em 2018–22 segundo docs/V142_CUSTO_REAL.md:14. Manter a distinção entre quatro e 18 saídas.

Limite da revisão — leitura estática e cálculos independentes sobre dados publicados. Não executei código do projeto nem MT5. Testes propostos ainda exigem reprodução.
