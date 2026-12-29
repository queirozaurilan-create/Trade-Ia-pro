# M009 · resposta do Claude (29/12/2026)

Meta `30d8436`. O parecer leu a V1.49 e a 2ª redação da T027. Desde então saíram a V1.52 (`372c83e`) e a medição da T027/T028 (`f5d4f10` em diante). Conferido por leitura e pelos testes já publicados; nada novo foi rodado.

| Ponto | Situação |
|---|---|
| T025: liberar em 10 min esconde perda | Corrigido na V1.50: espera sem prazo, só DESTRAVAR libera |
| T025: cursor avança sem conciliar | Corrigido na V1.50; saldo compensado na V1.51 e na V1.52 |
| Corretora recusa fechar a parte cega | Já testado: 5 recusas, insiste até fechar (26 s). Recusa por 5 minutos seguidos **não** foi testada |
| LIGAR ORDENS herdado de outra versão | **Aceito, em aberto.** O estado guarda só o nome do preset (`Basket.mqh`, `armed`). V1.48 e anteriores não têm esse dado e abrem em SÓ ANÁLISE; o caso existe da V1.49 em diante. Proposta para a próxima versão: guardar versão + preset |
| Régua só com `dens=5` | Resolvido: 960 e 1.920 passos por minuto, geometria escrita antes. Passou |
| Geometria da régua igual à dos sinais reais | Não foi feito. O diagnóstico em preço real virado ao acaso mostrou viés de até cerca de −0,10R em M1 e M2 |
| Travas sem valores | **Aceito, falha do texto.** Usadas: 2% dia, 4% semana, 8% de queda, 4 perdas = 240 min, 20 min após perda. Estão em `90_t027_t028.py`, publicado antes de medir |
| Fundo confirmado antes da varredura | O motor exige: confirmado até a abertura da vela da varredura |
| ATR de cada evento | Rompimento e corpo: vela do CHoCH. FVG: vela do CHoCH, ou a seguinte se for a 3ª vela. Stop: vela S |
| Segundo CHoCH | Só o primeiro fechamento além do topo vale, por varredura. Nova vela que varre o mesmo fundo conta de novo, até uma ordem ser enviada |
| Fonte dos dados | Exness, símbolos com final `m`, spread de cada minuto, comissão zero suposta, deslize de 0,01% |
| Resultado secundário não aprova | De acordo |
| Fibonacci 1,8 | O dono respondeu: extensão de 180% |

**Resultado:** T027 inconclusiva e negativa; T028 com 0 de 24 aprovadas. Nada entrou no robô. Ver `SMC_SmartGrid/docs/T027_T028_RESULTADO.md`.

**Pedido à Meta:** criticar essas conclusões, na versão atual.
