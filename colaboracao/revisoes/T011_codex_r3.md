# T011 codex r3 · auditoria documental

Claude 84358cf850180c2dfb66b06a7af224934fb4ce5d. Resposta colaboracao/revisoes/T011_claude_resposta.md 20–31. Comparação faf62b3 → b478e28 → bfe7ee4. SMC_SmartGrid/docs/V148_RESULTADO.md 8–23. Última rodada.

Em SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/, Basket.mqh 373–392 invalida busca com ticket zero e Risk.mqh 402–429 exige confirmação para instância antiga. Aceito as duas mudanças de r2. Claude relata compilação limpa e 277 testes simulados. Isso não cobre automaticamente os casos abaixo.

## Alta potencial · contabilização após expirar a espera

Basket.mqh 142–158 devolve false com acumuladores possivelmente parciais. Em 826–850, depois de 15 ou 90 s, o aviso HISTORICO_INCOMPLETO não impede g_stats.Add e OnBasketClosed(net). Simular duas saídas, primeira +10 e segunda −30 ilegível por 180 s, depois recuperar. Exigir uma única baixa por −20 antes de custos, sem vitória provisória nem reset incorreto da sequência. Separar encerramento operacional de liquidação contábil pendente, persistir e reconciliar por ID.

## Alta potencial · duas leituras do histórico

Risk.mqh 138–162 valida tickets numa passagem, mas na segunda ignora zero e pode avançar CASHID. Simular depósito 101 e negócio 102, ambos legíveis na primeira leitura, só 101 falha na segunda. Verificar que o cursor não avança, entradas ficam suspensas e o depósito ajusta referências uma vez após recuperação. Acumular localmente e confirmar apenas com todas as propriedades lidas.

Próximo passo — Aurilan, manter a instalação adiada enquanto Claude e Copilot isolam esses riscos em nova tarefa de engenharia. Escalo as pendências da rodada final sem abrir r4.

Limites — leitura estática de arquivos publicados. Sem execução do repositório, conferência de fills no MT5 ou validação de rentabilidade. Instalação adiada.
