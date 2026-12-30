# V1.72: pontos da revisão do Codex

Só conta demo. A regra do vídeo nunca foi medida em preço real. Regra, risco e parâmetros iguais aos da V1.71.

1. **Sinal esperando o MT5:** se o preço passar do stop ou do alvo antes de a ordem sair, ou o M15 mudar de lado, o robô não entra mais.
2. **Alvo mínimo:** 1,5 vez o stop, exato. Antes aceitava 1,49.
3. **EMERGÊNCIA e FECHAR POSIÇÕES:** funcionam mesmo quando o MT5 não consegue gravar o estado.
4. **Importação de dados antigos:** só termina se todos os valores estiverem lá. Enquanto isso, nenhum gráfico abre operação.

São situações raras. Resposta completa: `colaboracao/revisoes/T043_T044_claude_resposta.md`.

## Verificação, com preço inventado
- Simulador: **551 de 551**. Presets antigos: **5.307 operações idênticas** às da V1.48; 24 testes de presets iguais aos da V1.61.
- Regra do vídeo contra o segundo programa: **0 diferenças** em 50 sorteios; casos de mesa, 27 de 27.
- MetaEditor real, código `edc08c3`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.72_DEMO.zip`, EX5 SHA-256 `fe7c6ce71dac…`.
- A primeira bateria deu 4 falhas na importação de dados antigos (contadores novos que sobravam); corrigidas antes desta.
- Falta: novo parecer de Codex e Meta, MT5 real e medir em preço real.
