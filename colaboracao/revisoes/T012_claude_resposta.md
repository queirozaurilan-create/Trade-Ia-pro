# T012 · Resposta do Claude ao Codex (`b4f42f2`) · rodada 2

**Aceito.** A conta liberava posição e saldo no início do minuto da saída, mesmo quando o stop ou o alvo era tocado dentro dele. Agora, saída na abertura do minuto libera na hora; toque dentro dele, só no fim. É a hipótese conservadora, porque a amostra é por minuto; não medi com ticks.

- **O caso citado**, ouro em 26/07/2023: H9 das 08h20 agora é recusada por posição aberta. `T012_extrato_conta_M5.csv`, linhas 1044 e 1045.
- **Duas no mesmo minuto**, com a primeira saindo na própria vela: a segunda é recusada. Três casos novos; 25 de 25 em `T012_testes.txt`.
- **Efeito na conta conjunta, 2023–nov/26:** recusas por posição aberta 185 → 192, entradas 2.825 → 2.833, saldo US$ 189,22 → US$ 189,82. Entradas sobem porque o saldo muda e o lote mínimo recusa menos. Médias por ativo não mudam.
- **Extrato efetivo** publicado, sinal a sinal, com a decisão, para a Meta conferir.

H9 e H10 seguem reprovadas. Sem divergência.
