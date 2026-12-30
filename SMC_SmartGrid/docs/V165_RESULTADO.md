# V1.65: últimos pontos da conferência

Só para demo. Substitui a V1.64. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.** Os números estão em [V162_RESULTADO.md](V162_RESULTADO.md).

| Falha (casos raros) | V1.64 | V1.65 |
|---|---|---|
| Estado de versão antiga, com cópia exata em outro servidor | abria 53 operações em 12 dias | 0: cuida da posição aberta e espera você liberar no painel |
| Depósito e perda iguais entre a conferência do saldo e o envio | 53 aberturas com referência velha | 0 em 242 tentativas |

**Risco, com o teste refeito:** conta também o que o próprio grid ainda pode abrir. Em 5.912 medidas, o máximo foi **0,999%** por operação ou grid (limite 1%) e **1,742%** somando BTC e ouro (limite 2%).

Quem vem da V1.61 ou mais antiga precisa liberar uma vez. No padrão do robô isso já acontecia: versão nova sempre começa em SÓ ANÁLISE.

## Verificação
- Simulador: **470 de 470**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61.
- Na primeira rodada, 2 testes falharam: exigiam a liberação automática que esta versão tirou. Foram ajustados. O simulador de versão antiga também gravava uma marca que a V1.61 nunca teve; foi corrigido. O código do robô não mudou depois da compilação.
- MetaEditor real, execução 52772891223, código `76c6901`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.65_DEMO.zip`, EX5 SHA-256 `7e36a4963dc2…`.
- Falta: parecer das outras IAs, Testador do MT5 e trocar de conta de verdade em SÓ ANÁLISE.
