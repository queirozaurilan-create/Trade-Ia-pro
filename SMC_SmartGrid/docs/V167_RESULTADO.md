# V1.67: a resposta vale só para o que foi mostrado

Só para demo. Substitui a V1.66. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação** ([V162_RESULTADO.md](V162_RESULTADO.md)). A pergunta sobre dados antigos está explicada em [V166_RESULTADO.md](V166_RESULTADO.md).

| Falha (casos raros) | V1.66 no teste | V1.67 |
|---|---|---|
| Dados antigos mudam entre a pergunta e o clique em É MINHA CONTA | usava os dados novos sem conferir | Não usa, confere e pergunta de novo |
| Arquivo de outro servidor com a mesma marca, com ordem em dúvida | deixava uma marca de ordem pendente nesta conta | Não marca, e o robô não opera ali |
| Posição **sem stop** enquanto espera a resposta | sem aviso próprio | Avisa no painel e no registro. Continua sem mexer nela |
| Negócio antigo muda de tipo, hora ou volume entre a conferência e o envio | 289 aberturas em 289 tentativas | 0 em 154 |

**Limites:** enquanto pergunta, o robô não cuida da posição; só o stop e o alvo da corretora valem. FECHAR POSIÇÕES e EMERGÊNCIA funcionam. Se os dados forem cópia idêntica de outra conta, só você sabe a diferença: na dúvida, COMEÇAR DO ZERO.

## Verificação
- Simulador: **485 de 485**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61.
- MetaEditor real, execução 52805931366, código `415ec4c`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.67_DEMO.zip`, EX5 SHA-256 `b8153e3b4299…`.
- Falta: parecer das outras IAs, Testador do MT5 e troca de conta de verdade em SÓ ANÁLISE.
