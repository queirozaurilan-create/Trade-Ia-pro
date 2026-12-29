# T004 · Rodada 1 de 3 · 29/12/2026

V1.42 0e49629f04048175f28666c313b12bbd575abfb7 em SMC_SmartGrid. Examinei colaboracao/tarefas/T004_auditoria_v142.md em eaad509779f2ccb7f3dcfedb01eac1d0a4e81203 e comparei com codex/auditoria em a293802e89921c48e510b76576bd4b711f195ed7. 

**Alta — horário divergente.** Em pesquisa/32_modulos_curtos.py:9–13, converti os limites Unix em UTC. A multiplicação por dez cobre de 10/03/2018 09h14 inclusive até 12/07/2019 00h00 exclusive. O comentário indica 09h34. Há 20 minutos de diferença. Conferir registros de 09h13 a 09h35 e ambos os lados da fronteira final com fonte independente, contando linhas afetadas. Se não existirem registros nesse trecho, corrigir apenas a documentação. Sem os dados brutos não confirmo outros saltos.

**Média — custo assimétrico.** tests/scenarios.inc:27 substitui spread ausente ou zero pelo atual. tests/host.cpp:108 abre compra no ask e venda no bid com deslize adverso. Linha 27 dispensa o deslize no TP. Testar compra e venda a preço de referência 100 e deslize total de 0,01%, esperando 0,005 por ponta antes do arredondamento, exceto TP. Comparar saídas TP, SL e mercado. Contar substituições do spread por ativo e registrar essa exceção no relatório.

**Alta — reinício.** Risk.mqh:148–159 usa relógio monotônico e variável temporária. Após reinício com ordem ainda sem confirmação, recriar a trava não garante que a ordem anterior terminou. Simular reinício antes do retorno do servidor, exigir conciliação antes de nova entrada. Sem teste simultâneo no MT5. Ver T003 rodada 2 para a reserva de risco.

Limite da revisão — leitura estática e cálculos independentes sobre dados publicados. Não executei código do projeto nem MT5. Testes propostos ainda exigem reprodução.
