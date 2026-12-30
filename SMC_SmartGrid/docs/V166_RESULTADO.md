# V1.66: dados de versão antiga só com a sua resposta

Só para demo. Substitui a V1.65. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.** Os números estão em [V162_RESULTADO.md](V162_RESULTADO.md).

| Falha (casos raros) | V1.65 no teste | V1.66 |
|---|---|---|
| Dados de versão antiga (até a V1.61) que parecem ser desta conta | uma trava de outra conta fechou a posição | Para e pergunta: **É MINHA CONTA** ou **COMEÇAR DO ZERO**. Até a resposta, nenhum pedido à corretora |
| Negócio antigo muda de valor entre a conferência e o envio | 359 aberturas | 0 em 179 tentativas |

**Enquanto pergunta:** o stop e o alvo que já estão na corretora continuam. O robô **não** cuida da posição: não move stop, não fecha por tempo nem no fim de semana. Responda logo. FECHAR POSIÇÕES e EMERGÊNCIA funcionam antes da resposta.

**Risco, medido em cada gravação de reserva de cada ativo:** 5.804 medidas, máximo de **1,000%** por operação ou grid (limite 1%) e **1,780%** somando BTC e ouro (limite 2%). É o risco até o stop: um salto de preço pode passar disso.

## Verificação
- Simulador: **475 de 475**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61.
- MetaEditor real, execução 52795871042, código `bd73271`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.66_DEMO.zip`, EX5 SHA-256 `f8b2603fad36…`.
- Falta: parecer das outras IAs, Testador do MT5 e troca de conta de verdade em SÓ ANÁLISE.
