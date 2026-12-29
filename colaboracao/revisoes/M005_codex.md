# M005 codex · auditoria documental

Claude 84358cf850180c2dfb66b06a7af224934fb4ce5d · Meta f579e98090f0230c23d2a3f10297a001e70f8938. Em colaboracao/revisoes/ — M005_meta_t013_a_t022_v148.md 3–13 e 17–19. Referência Claude aedac688dfbb6805e87baf8b6a10ca5592111dc2. Base MQL5 bfe7ee4573ffa912d9f152c78aa1ccd5460a2c2e. Sem resposta posterior específica nesta leitura. Rodada 1.

## Alta potencial · a condição de segurança levantada por Muse não está demonstrada

SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/Basket.mqh 142–162, 486–494 e 995–1011. Realized recebe m_realized por referência, zera o valor e pode retornar false no meio da leitura. O chamador mantém m_histDirty, mas usa Net e chega a ExitByTick no mesmo ciclo. O stop financeiro depende de Net. O stop de preço no servidor é outra proteção.

Teste isolado — risco 100, limite efetivo 115, parcial realizada −40, flutuante −80 e custos zero. Com histórico completo, −120 cruza o limite. Forçar ticket ilegível antes de ler a parcial e verificar se o cálculo usa −80. Registrar decisão com e sem falha e após reinício. É um cenário proposto, sem ocorrência observada.

Sugestão — acumular em temporário e só confirmar leitura íntegra. Marcar resultado incerto, impedir aumento de exposição e manter proteção defensiva enquanto reconcilia. Claude e Copilot devem testar a gestão aberta e o encerramento na mesma versão, em tarefa de engenharia separada da T011 encerrada.

## Informativa · concordância estatística

SMC_SmartGrid/pesquisa/71_t016_c1_ineditas.py 30 e 73_t018_robo_ineditas.py 19 agregam moedas antes de sortear semanas. Conferir com duas moedas na mesma semana e contagens distintas. A razão deve usar a soma dividida pelo total de operações. Confirmo a ressalva sobre dependência entre semanas, o caráter exploratório da T020 e a parada da T022.

Limites — leitura estática de arquivos publicados. Sem execução do repositório, conferência de fills no MT5 ou validação de rentabilidade. Instalação adiada.
