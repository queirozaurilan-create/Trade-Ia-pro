# V1.63: segunda conferência do Codex

Só para demo. Substitui a V1.62. **Não melhora o lucro: os motores continuam experimentais e com resultado negativo na simulação.** Os números estão em [V162_RESULTADO.md](V162_RESULTADO.md).

| Falha (casos raros) | V1.62 | V1.63 |
|---|---|---|
| Dois servidores cujos nomes geram a mesma marca de seis letras, com troca no meio do envio | 408 de 408 ordens saíam | 0 em 7.312 |
| Os mesmos dois servidores dividindo travas e saldo | dividiam | o segundo é recusado, com aviso |
| Arquivo de estado antigo aceito com prova que era só das variáveis | aceitava | cada um precisa da própria prova; se faltar, abre pausado |
| Quinta diferença de saldo aceita juntava os itens errados | podia pedir DESTRAVAR a mais | junta sempre as duas mais antigas |

**Conferido e sem defeito:** BTC e ouro na mesma conta iniciam juntos. Com os dois operando, grid, comissão, recusa e execução parcial, a maior cesta arriscou 0,714% e a maior soma 1,106%.

## Verificação
- Simulador: **455 de 455**. Presets antigos: **5.307 operações idênticas** às da V1.48. As 24 medições dos presets de demo são iguais às da V1.61 e da V1.62.
- MetaEditor real, execução 52678431988, código `39d75b9`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.63_DEMO.zip`, EX5 SHA-256 `c52584d53e1a…`.
- Falta: Testador do MT5, trocar de conta de verdade em SÓ ANÁLISE, ver o painel no MT5 e a conferência das outras IAs.
