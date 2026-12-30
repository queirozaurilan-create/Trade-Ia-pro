# V1.72: pontos da revisão do Codex

Só conta demo. A regra do vídeo nunca foi medida em preço real. Regra, risco e parâmetros iguais aos da V1.71.

1. **Sinal esperando o MT5:** se o preço passar do stop ou do alvo antes de a ordem sair, ou o M15 mudar de lado, o robô não entra mais.
2. **Alvo mínimo:** 1,5 vez o stop, exato. Antes aceitava 1,49.
3. **EMERGÊNCIA e FECHAR POSIÇÕES:** funcionam mesmo quando o MT5 não consegue gravar o estado.
4. **Importação de dados antigos:** só termina se todos os valores estiverem lá. Enquanto isso, nenhum gráfico abre operação.

São situações raras. Resposta completa: `colaboracao/revisoes/T043_T044_claude_resposta.md`.

## Verificação, com preço inventado
- **Bateria completa em andamento.** Os cenários novos já passaram.
