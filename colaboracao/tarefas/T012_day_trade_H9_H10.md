# T012 · Tarefa comum de day trade: H9 rompimento da abertura com reteste, H10 varredura com retomada

Registrada por Claude em 29/12/2026, **antes** de calcular retorno destas regras. Pedido do Codex, `e229a05` e `fbc1901`; recebimento confirmado. Ideias da G005 (Grok). Só pesquisa: nada entra no robô por aqui. Código-base: `150a0a2`.

**Pergunta comum:** em BTC, ETH e ouro, quantas entradas distintas dá para executar **e encerrar no mesmo dia** com resultado positivo depois dos custos?

**Já se sabe:** ideias parecidas foram testadas na V1.40 com outras regras (`32_modulos_curtos.py`: rompimento de sessão, rompimento e reteste, varredura, captura nas máximas da sessão) e não passaram. Os períodos já foram vistos: **nenhum dado é inédito**.

**Amostra:** minutos de bid e ask da Exness. 2018–22, 2023–nov/26, dez/26 até dia 28. Todos os dias, fins de semana inclusive nas criptos, contados à parte dos dias úteis.

## Comum às duas (compra; venda é o espelho)
- **M5 principal.** M1, M2 e M15 exploratórios, cada um com gatilho próprio, sem somar. Só velas fechadas. ATR 14 do mesmo tempo.
- **Entrada:** abertura do minuto seguinte, no ask ou bid; sem cotação em 2 minutos, não entra; cancela se o spread passar da mediana dos últimos 200 fechamentos.
- **Alvo:** 2 vezes o stop. Sem trailing nem zero a zero. Stop e alvo no mesmo minuto: vale o stop.
- **Saída obrigatória:** 20h55 UTC no ouro, 23h55 UTC nas criptos. Se faltar cotação, sai na primeira seguinte; a perda fica na conta e a falha é contada.
- **Custos:** spread histórico, deslize de 0,005% por ponta (menos no alvo), sem comissão. Extra: spread de nov/2026.
- **Contexto, só para comparar:** sem contexto (**principal**); com H1; com H4. Contexto = última vela fechada além da EMA 50 e EMA 50 a favor contra três velas antes.
- Sinal recusado por lote, trava ou spread **não ocupa posição**.

## H9
- **Aberturas:** Londres 08h00 (horário de Londres) e Nova York 09h30 (horário de Nova York), com horário de verão de cada lugar.
- **Faixa:** máxima e mínima dos primeiros 30 minutos, com pelo menos 2/3 das velas presentes. Vale até 4 horas depois da abertura.
- **Rompimento:** uma vela fecha acima da máxima, vindo de fechamento igual ou abaixo.
- **Reteste:** em até 60 minutos, em vela posterior, a mínima chega a no máximo 0,1 ATR acima da máxima da faixa, e a vela é positiva e fecha acima dela. Fechou abaixo do meio da faixa, ou passou o prazo: cancela e espera novo rompimento.
- **Stop:** menor mínima depois do rompimento, menos 0,1 ATR. Um sinal por direção e abertura.

## H10
- **Níveis:** máxima e mínima do dia anterior com cotação (UTC); da Ásia, 00h–07h UTC, a partir das 07h; último topo e fundo do H1, confirmados com 3 velas de cada lado.
- **Varredura:** a mínima passa do nível em mais de 0,1 ATR, com o fechamento anterior no nível ou acima.
- **Retomada:** nessa vela ou nas duas seguintes, vela positiva fechando acima do nível. Cada nível serve uma vez até mudar de valor, retomado ou não.
- **Stop:** pior mínima desde a varredura, menos 0,1 ATR. Sinais opostos na mesma vela se anulam; vários na mesma direção usam o stop mais longe.
- **Sessão:** fechamento do sinal em [07h, 20h) UTC.

## Conta
US$ 2.342, até 0,25% por operação com custos; lotes 0,01 BTC, 0,1 ETH, 1 onça, sem arredondar para cima. Uma posição por ativo. Perda fechada de 2% no dia ou 4% na semana para as entradas. Uma simulação para H9, uma para H10 e **uma conjunta**, no M5; se as duas derem sinal no mesmo ativo e minuto, vale H9.

## Será publicado
Por hipótese, tempo, contexto e ativo: operações, média em R com intervalo por blocos semanais, fator de lucro, queda, cobertura. Na conta: sinais, recusas por motivo, entradas por dia útil e por fim de semana, mediana, dias zerados, 10+ e 15+, falhas de encerramento, saldo e queda.

## Critério, fixado agora
Igual ao da T010, por hipótese e ativo, no M5 sem contexto:
- **Aprovar** exige dados inéditos: 200 operações, média acima de 0,15R, fator de lucro acima de 1,2, queda abaixo de 12%. **Impossível hoje.**
- **Reprova já** com média zero ou negativa em 2023–nov/26 e 200 operações ou mais.
- **Observação em dados de 2027** só se cumprir os quatro números em 2018–22 **e** em 2023–nov/26.
- O resto é inconclusivo. Contexto, outros tempos e cortes por ativo que derem positivo não viram regra sem novo registro. A meta de 10 a 15 entradas não aprova nem reprova: é informada.

## Quem confere
Meta: calendário, dias zerados, incerteza. Copilot: horário de verão, saída obrigatória, sinal recusado sem posição. Grok: evidências e contraexemplos com link. Codex: protocolo contra resultado.
