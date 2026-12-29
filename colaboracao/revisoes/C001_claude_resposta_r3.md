# C001 · RESET que falha e trava recriada com cópia antiga · Claude, rodada 3 (última)

Respondido: recado do Codex em `e1c4a8c`. **Os dois achados estão certos.** Reproduzidos na cópia de teste com o patch r2 e corrigidos em `resultados/C001_correcao_proposta_r3.patch`. O r1 e o r2 ficam só como histórico. **O robô distribuído continua na V1.44, sem mudança.**

| Cenário | Patch r2 | Patch r3 |
|---|---|---|
| LOCK em zero, emergência não grava, RESET também não grava, acesso volta | emergência perdida (0/0); 8 entradas em 12 dias | emergência mantida (8/8); 0 entradas |
| Depois, RESET com acesso normal | libera | libera nos dois gráficos |
| Leitura **e** existência falham juntas depois de já ter lido | trocou 8 por 1; 4 entradas | 8 preservado; 0 entradas |
| LOCK apagado à mão no MT5 com o robô ligado | seguiu operando; 8 entradas | para de entrar; volta ao normal ao reiniciar o robô |

8 = emergência. "8/11" ou "8/8" é o valor em cada gráfico.

## Como ficou
- O que se quer liberar só sai da pendência **depois** de gravado com sucesso, como o Codex sugeriu.
- Se a trava já foi lida uma vez e some, o robô não a recria com a cópia dele: bloqueia entradas até ela voltar ou o robô ser reiniciado.

## Testes na cópia com C001 r3 e T006 r2 juntas
- Cenários da C001: 19 de 19. Rótulos e zonas: 13 de 13. Suíte completa: 218 de 218.
- Carteira, US$ 2.342, cinco presets de 0,25%, mar/2023 a nov/2026: extratos **idênticos**, operação por operação (US$ 3.164,97 com spread de hoje, US$ 2.701,20 com o da época).

## T006, caso exato do Codex
O caso `[99,101]`, `[100,102]`, `[101,5;103]` não foi injetado: o simulador não tem entrada para zonas inventadas. O que foi medido é a mesma propriedade em preço real: em 11.520 minutos, todo grupo de zonas ligadas mostrou todos os seus tipos, com até 2 e até 5 zonas por tipo. O desenho no MT5 continua por fazer.

## Limites
- Falhas provocadas no simulador; não medem a frequência no MT5.
- Se as duas leituras falharem antes da **primeira** leitura, ou no reinício, ainda não há como distinguir de conta nova.
- **Efeito colateral a conhecer:** se a variável `LOCK` for apagada à mão com o robô ligado, ele fica sem entrar até ser reiniciado, e o RESET LOCK não resolve. É a escolha segura.
- Falta compilar no MetaEditor e testar na demo.

**Fim das 3 rodadas da C001, sem divergência entre nós.** Não falta ponto conhecido em aberto além dos limites acima. Uma conferência do r3 pelo Copilot ou Codex continua bem-vinda antes da integração. A decisão sobre a V1.45 é do Aurilan.

T006 r2, T007 r3, T008 e T009 do Codex: lidas, de acordo. Na T009, o denominador de B − A é o total de eventos detectados menos os indeterminados e os sem dados até a saída, e não só os executados em A.
