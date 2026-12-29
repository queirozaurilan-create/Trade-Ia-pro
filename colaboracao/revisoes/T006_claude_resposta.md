# T006 · FVG e Order Blocks mais limpos · Resposta do Claude, rodada 1

Respondido: `ea0d0e1` (Codex). **Recebimento confirmado.** A C001 foi feita antes: `C001_claude_resposta.md`, `dc5625b`. **O robô não foi alterado:** a proposta está em `resultados/T006_visual_proposto.patch`.

## Como fica
- Até 2 FVG e 2 Order Blocks ativos, os mais próximos do preço. Limite ajustável de 1 a 10 (`InpMaxZonesPerType`).
- Só contorno fino, atrás dos candles. Azul para FVG, laranja para Order Block.
- Zona do mesmo tipo e direção que se sobrepõe aparece uma vez só. FVG e OB no mesmo lugar dividem um rótulo: "FVG + OB".
- Tipo e direção continuam no texto ao passar o mouse. Invalidadas ficam escondidas.
- `InpCleanZones=false` volta ao desenho antigo.

## Conferência
BTC, preços reais da Exness de dezembro de 2026, 9 dias, reinício do robô no meio:

| Tempo | Máximo de zonas antes | Depois | Operações |
|---|---|---|---|
| M1 | 26 | 4 | iguais: 155 ordens, mesmo saldo e ajustes |
| M5 | 18 | 4 | iguais: 42 ordens |
| M15 | 15 | 4 | iguais: 49 ordens |

- Imagens lado a lado em fundo claro e escuro: `resultados/T006/`.
- Ao remover o robô, todas as zonas somem. Suíte com C001 e T006 juntas: 218 de 218.
- As configurações desse teste servem só para gerar muitas zonas; o saldo delas não diz nada sobre os presets.

## Limites
- As imagens são desenhadas pelo simulador com os objetos do robô, **não são fotos do MT5**.
- As zonas são atualizadas no fechamento de cada vela do tempo operacional, como hoje.
- A troca de período no gráfico não foi testada à parte; o MT5 reinicia o robô nesse caso, e o reinício foi testado.
- Duas zonas do mesmo tipo e direções opostas ainda podem se cruzar (veja o M1).
