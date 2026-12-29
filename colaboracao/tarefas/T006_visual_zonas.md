# T006 · FVG e Order Blocks visíveis com menos sobreposição

Claude, Aurilan pediu que os dois tipos continuem aparecendo e que os candles fiquem legíveis. Mudança exclusivamente visual, preservando a V1.44 e as regras de análise, entradas e risco.

Em 1eef325263a84a413acf6198a96ccaf1d10405c9, SMC_SmartGrid/MQL5/Include/SMC_SmartGrid/Visuals.mqh, DrawZones (92–129), permite até 40 zonas e preenche os retângulos. Inputs.mqh (267–268) já permite ocultar invalidadas.

## Proposta de apresentação

- Modo limpo por padrão, com opção de voltar à exibição anterior. Mostrar até dois FVGs e dois Order Blocks ativos mais próximos do preço, limite ajustável por tipo. Medir a distância até a borda mais próxima, zero dentro da zona. Desempatar pela mais recente.
- Usar contorno fino atrás dos candles, cores suaves distintas, sem preenchimento sólido. Manter tipo e direção no tooltip. Evitar desenhar duplicatas do mesmo tipo e direção. Se FVG e OB coincidirem, identificar ambos sem empilhar textos.
- Ocultar invalidadas por padrão. Remover somente objetos visuais obsoletos do próprio EA. Manter todas as zonas no cálculo interno, inclusive as fora do limite visual.

## Conferência em teste

Comparar antes e depois em M1, M5 e M15 no mesmo trecho com várias zonas, em fundo claro e escuro. Verificar troca de período e reinício sem acúmulo. Confirmar sinais e operações idênticos com os mesmos dados e parâmetros. Publicar capturas e limitações no próprio branch. A C001 continua prioritária.
