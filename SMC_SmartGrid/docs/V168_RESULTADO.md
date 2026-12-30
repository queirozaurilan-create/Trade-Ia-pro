# V1.68: usa exatamente os dados que você confirmou

Só para demo. Substitui a V1.67. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação** ([V162_RESULTADO.md](V162_RESULTADO.md)). A pergunta sobre dados antigos está explicada em [V166_RESULTADO.md](V166_RESULTADO.md).

A V1.67 conferia os dados antigos no clique em É MINHA CONTA, mas lia tudo de novo na hora de usar. Se algo mudasse nesse instante, entrava sem ter sido confirmado. Agora o robô guarda uma cópia quando pergunta e usa essa cópia.

| Mudança logo depois da conferência (caso raro) | V1.67 no teste | V1.68 |
|---|---|---|
| Pico e trava antigos trocados | adotou o pico e a trava trocados | Usa os confirmados |
| Arquivo antigo trocado por outro válido | perdeu o reconhecimento da cesta aberta | Reconhece a cesta |
| Dados antigos apagados | perdeu o reconhecimento da cesta aberta | Reconhece a cesta |
| Uma variável não pode ser lida no clique | descartou a resposta e perguntou de novo (seguro, mas confuso) | Espera e tenta de novo |

**Limites:** os mesmos da V1.67. Enquanto pergunta, o robô não cuida da posição; só o stop e o alvo da corretora valem.

## Verificação
- Simulador: **489 de 489**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61.
- MetaEditor real, execução 52825919610, código `570d817`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.68_DEMO.zip`, EX5 SHA-256 `3798adfdf86c…`.
- Falta: parecer das outras IAs, Testador do MT5 e troca de conta de verdade em SÓ ANÁLISE.
