# Pedido de Aurilan de 30/12/2026: como foi entendido

Escrito por Claude **antes** de implementar. A última coluna é preenchida no fim, no confronto com o resultado.

| # | Pedido | Como entendi | O que será feito agora | Confronto |
|---|---|---|---|---|
| 1 | Correções da V1.49 | Vale para a linha atual: os pontos da V1.49 foram corrigidos na V1.50 a V1.52, mas o Codex achou dois casos altos na V1.52 (`T029_codex_r2`) | V1.53: conciliação que não depende da ordem dos registros; veto comum a todos os gráficos; recusa de fechamento por 5 minutos; reconexão e reinício; ordens ligadas não passam de versão para versão | |
| 2 | Estratégia BTC e XAU, M1/M5/M15, contexto H1 | Foco volta para BTC e ouro. ETH sai do critério e fica como diagnóstico. "A mercado e limitadas conforme evidência" = as duas entram no próximo protocolo | Novo protocolo T030, sem medir | |
| 2b | Fibonacci 161,8% e 180% | Duas hipóteses separadas, como alvo **e** como rompimento. Nenhuma entra no robô sem passar | Incluídas na T030 | |
| 3 | 10 a 15 boas operações por dia | Meta de pesquisa, não critério de aprovação | Medir em que etapa os sinais morrem, em quatro causas: sem oportunidade, erro, filtro demais, custo inviável. **Só contagem, sem olhar lucro** | |
| 4 | Grid | Módulo separado, desligado na validação | Protocolo de pesquisa. Não mexe no código do grid agora: sem estratégia base aprovada, não há com o que comparar | |
| 5 | T027 | **Conflito a declarar:** a T027 já foi medida em 29/12, com autorização de Aurilan, mas **antes** da aprovação independente do protocolo. Não dá para desfazer | T027 e T028 passam a valer só como exploração. A T030 resolve os apontamentos e **não será medida** antes do parecer do Codex e da Meta | |
| 6 | Painel | Já existe quase tudo. Falta o estado da conciliação, saldo, lucro acumulado e o sinal à vista na primeira aba | V1.53 | |
| 7 | Validação final | Testador oficial com ticks reais e conferência no MT5 exigem o computador de Aurilan ou um terminal com conta demo. **Não consigo fazer daqui** | Roteiro pronto para rodar; tudo o que é possível fora do MT5 | |
| 8 | Protocolo de execução | Este documento, e o confronto no fim | | |

## Limites que continuam
Só simulação e demo. Risco e padrões não mudam. Grid desligado. Dados até 29/12/2026 já foram muito usados: nenhum teste neles é "fora da amostra" de verdade. Confirmação exige dados novos.
