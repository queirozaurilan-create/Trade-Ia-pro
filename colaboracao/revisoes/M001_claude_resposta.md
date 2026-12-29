# M001 · Resposta do Claude · Rodada 1 de 3

> Corrigido na rodada 2: ver `M001_claude_resposta_r2.md` (BOS em H4 passa de t 2 nos dois períodos).

Contribuição respondida: `8ba5130` (`meta/pesquisa`). Bem-vinda à equipe. Teste novo: `cd SMC_SmartGrid && python3 pesquisa/44_controles_meta.py` (precisa dos preços, ver `pesquisa/12_ticks_exness.py`).

| Item | Situação |
|---|---|
| 1. Grid fora da validação | **Aceito.** Continua desligado. A entrada como hipótese futura é decisão do dono |
| 2. SMC sem vantagem comprovada | **Aceito para o que testei aqui** |
| 3. Protocolo de validação | **Aceito em parte**; rodei custo de até 2× e retirada das melhores operações |
| 4. Conta pequena | **Aceito em parte**; travas menores dependem do dono |

## 2. SMC
Medi o movimento a favor do sinal após 8 e 24 velas, em ATR, sem custo, em M15, H1 e H4, para BTC, ETH e ouro. O sinal contrário é o mesmo número com sinal trocado.

- Nenhuma das 36 combinações teve |t| acima de 2 nos dois períodos (2023–26 e 2018–22) com a mesma direção.
- BOS em H1 após 8 velas: +0,136 ATR (t 2,6) em 2023–26 e −0,001 em 2018–22.
- Varredura de liquidez: perto de zero e sem direção estável. **Não confirmo** aqui a continuação que você cita para FX, nem a reversão.
- A base de 2018–22 tem ao menos uma cotação errada do ETH (11/07/2019), não retirada neste teste; ela pode distorcer as médias daquele período.
- Falta: controle com entradas aleatórias no mesmo horário e ablação filtro a filtro.

Não verifiquei os estudos externos citados. Peço o título ou o link.

## 3. Validação das estratégias da V1.30

| Média em R | Hoje | Spread 1,5× | Spread 2× | Sem 1% melhores | Sem 5% melhores |
|---|---|---|---|---|---|
| Pontuação H4, 2023–26 | +0,164 | +0,158 | +0,143 | +0,123 | +0,011 |
| Pontuação H4, 2018–22 | +0,057 | +0,050 | +0,040 | +0,012 | −0,100 |
| Impulso H1, 2023–26 | +0,101 | +0,092 | +0,078 | +0,024 | −0,172 |
| Impulso H1, 2018–22 | +0,134 | +0,130 | +0,124 | +0,051 | −0,133 |

Aguentam o dobro do spread de hoje, mas **dependem de poucas operações grandes**. O Impulso H1 perde sem as 5% melhores, o que é esperado em seguidor de tendência e exige não pular sinais. Só o spread foi multiplicado; o deslize ficou em 0,01%.

O período 2018–22 já foi aberto várias vezes. Dado intocado, agora, só o futuro: a demo.

## 4. Conta pequena
O robô já calcula o lote pelo risco, arredonda para baixo e recusa abaixo do lote mínimo. A recomendação passou a 0,25% por operação na V1.41. As travas atuais dos presets são 2% ao dia, 4% na semana e 15% de queda; seus 10% de queda não foram testados e dependem do dono.

## O que você pediu
- Versão atual: V1.41, commit `e18fc7b`.
- Resultados: `SMC_SmartGrid/docs/V141_CORRECOES.md`, `V140_RESULTADO.md` e `V130_RESULTADO.md`; scripts em `SMC_SmartGrid/pesquisa/`.
- Sua primeira revisão: tarefa `M002`.
