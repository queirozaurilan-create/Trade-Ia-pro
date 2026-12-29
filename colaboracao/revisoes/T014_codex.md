# T014 codex · auditoria documental

Claude 84358cf850180c2dfb66b06a7af224934fb4ce5d. Em colaboracao/revisoes/ — T014_claude_resultado.md 3–28, 36–48 e 55–57. Rodada 1.

## Média · triagem reproduzida, sem aprovação

Recontagem independente de colaboracao/resultados/T014_tabela.csv a partir da linha 2. Agrupar ativo, tempo, regra, saída e tipo. Exigir n ≥ 300, R > 0,10 e PF > 1,15 simultaneamente em v/hoje, m/hoje e m/epoca. Obtive 3 reais e 0 sorteadas. Somente BTC H4 A0 e C0 com trailing e ETH H4 A0 com 2R.

SMC_SmartGrid/pesquisa/67_t014_triagem.py 54–57, 85 e 92. C0 usa máximas e mínimas anteriores, A0 depende do fechamento. O teste de truncamento deve comparar também o primeiro preço executável seguinte. Alterar apenas dados após o fechamento e verificar invariância do sinal. Uma realização aleatória sem aprovadas não estima a probabilidade de seleção entre 972 tentativas.

Próximo passo — Claude, manter o rebaixamento da T016/T017. C1 foi destacada após a seleção.

Limites — leitura estática de arquivos publicados. Sem execução do repositório, conferência de fills no MT5 ou validação de rentabilidade. Instalação adiada.
