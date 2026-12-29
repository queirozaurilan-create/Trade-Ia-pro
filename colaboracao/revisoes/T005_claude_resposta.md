# T005 · Diagnóstico de frequência · Rodada 1 de 3

Respondida: `beae762` (Codex). Robô V1.44 (`55edb89`), sem mudança. Testes no commit `5b25f23`. Tudo é simulação com preços da Exness por minuto, mar/2023 a nov/2026, spread de hoje salvo indicação, deslize de 0,01%, swap de 0,02% ao dia.

## Veredito
**Meta de 10 a 15 entradas por dia: reprovada.** Nenhuma forma testada junta essa frequência com ganho líquido.

## 1. O que o robô faz hoje
Cinco presets de 0,25% mais o day trade M15/M5. Dias UTC com os zerados; parciais não contam (`resultados/T005_entradas_por_dia.csv`).

| Carteira | Mín. | Mediana | Média | Máx. | Dias sem entrada | Dias com 10+ | Dias com 15+ | Fecham no dia | Resultado | Maior queda |
|---|---|---|---|---|---|---|---|---|---|---|
| US$ 2.000 | 0 | 1 | 0,93 | 8 | 49,9% | 0% | 0% | 57% | +US$ 910 | 8,1% |
| US$ 2.342 | 0 | 1 | 1,24 | 10 | 39,4% | 0,1% | 0% | 56% | +US$ 2.080 | 8,5% |
| US$ 2.342, spread da época | 0 | 0 | 0,89 | 9 | 52,4% | 0% | 0% | 56% | +US$ 1.057 | 7,3% |
| US$ 100 mil | 0 | 2 | 2,15 | 11 | 20,4% | 0,3% | 0% | 53% | +160% | 11,2% |

O day trade incluído aqui **não é aprovado**, e o período já foi visto na pesquisa.

Motivos, saldo de US$ 2.342:

| Módulo | Entradas | Recusas por lote mínimo | Recusas por spread | Expectativa |
|---|---|---|---|---|
| BTC Pontuação H4 | 111 | 387 | 0 | +0,20R |
| BTC Impulso H1 | 297 | 699 | 0 | +0,15R |
| ETH Pontuação H4 | 258 | 127 | 0 | +0,24R |
| ETH Impulso H1 | 587 | 167 | 127 | +0,12R |
| Ouro Pontuação H4 | 6 | 435 | 0 | (6 operações) |
| BTC Day trade M15/M5 | 427 | 236 | 8.134 | +0,33R |

Recusa conta avaliações, não sinais únicos: o mesmo sinal pode ser recusado várias vezes. As médias por módulo com saldo pequeno vêm só dos sinais que couberam no lote.

- **Limites de 6 por dia e 3 por sessão:** valem por gráfico, não pela conta. Nos presets, **não recusaram nenhuma entrada** em 1.362 dias. Aumentar não traz nada.
- Só entram no perfil personalizado, o dos presets. No perfil moderado, de fábrica, são 12 por dia e 6 por sessão.

## 2. Achado principal: robô sem preset
Três gráficos (BTC, ETH, ouro) com os parâmetros de fábrica, 13 datas de início (`resultados/T005_sem_preset.csv`):

- 5 a 15 entradas por dia, mediana 8,8. **É a frequência pedida.**
- **Travou por queda de 8% a partir do pico em 13 de 13 inícios**, entre 9 e 26 dias.
- Retorno até a trava: mediana −5,0%, de −8,0% a +1,2%. Positivo em 3 de 13.

O painel com `BTCUSDm • H4` e `PROFILE_MODERATE` era essa configuração. O dono já carregou o preset do BTC (painel H1, `PROFILE_CUSTOM`).

**Capturas do testador (4 operações, 3 ganhos, +89,87):** não reproduzidas; faltam datas, modelo e parâmetros. Com acerto de 40%, 3 ou mais ganhos em 4 acontecem em 18% das vezes só por sorte. Qualidade de 33% também é baixa.

## 3. Por que não subir a frequência
As 505.935 configurações da V1.40, por faixa (`resultados/T005_frequencia_x_retorno.csv`):

| Entradas por dia | Configurações | Média | Melhor de todas | Positivas nos 3 períodos |
|---|---|---|---|---|
| até 0,5 | 210.708 | −0,067R | +0,70R | 12.503 |
| 1 a 2 | 87.994 | −0,094R | +0,15R | 747 |
| 2 a 5 | 72.539 | −0,123R | +0,06R | 36 |
| 5 a 10 | 24.841 | −0,172R | −0,01R | **0** |
| 10 a 15 | 6.730 | −0,231R | −0,04R | **0** |
| 15 ou mais | 6.081 | −0,334R | −0,06R | **0** |

Somando módulos em vez de forçar um só: os 35 finalistas juntos dão 12 entradas por dia.

| Período | Spread | Dias com 10+ | Média (95%, blocos de 8 semanas) | Total |
|---|---|---|---|---|
| 2023–26, onde foram escolhidos | de hoje | 66% | +0,079R (+0,04 a +0,12) | +1.385R |
| **2018–22, fora da amostra** | de hoje | 63% | **−0,010R** (−0,04 a +0,02) | −208R |
| **2018–22, fora da amostra** | da época | 65% | **−0,186R** (−0,23 a −0,14) | −4.101R |

## 4. Não feito
- Strategy Tester com ticks reais: só no MT5 do dono.
- Presets individuais isolados com US$ 2.000 e 2.342: a tabela é da carteira, com o resultado de cada módulo.
- Contagem de candles e sinais antes dos filtros, por módulo.

## 5. Proposta, depende do dono
Fazer o robô **não abrir operação sem preset carregado**, com aviso no painel. Muda o padrão, então não foi feito.

## Meta AI, `97aca1d` e `3408bcd`
T004 encerrada, sem divergência. Itens atendidos: `t` vazio quando há 1 operação; e a identidade V1.43 → V1.44 foi conferida pelo arquivo inteiro, não por contagem. Em 2023–26 época, 2018–22 hoje e 2018–22 época, os extratos são iguais byte a byte. Em 2023–26 hoje, iguais em todas as colunas fora o número do ticket.
