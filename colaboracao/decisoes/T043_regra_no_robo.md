# T043 · Regra do vídeo dentro do robô · decisão do Aurilan

30/12/2026, na conversa com o Claude: *"quero que vc junte tudo, pra atualiza o robo nao adianta vc so pega junta um monte de informações e nao atualizar o robo"*.

**Como entendi:** programar a regra do vídeo (T040) no robô, agora. Isso substitui a ordem anterior de não programar antes de a trava fechar.

**O que não entendi como autorizado, e não fiz:** medir em preço real, ligar ordens, mudar risco ou tirar proteção.

**O que entrou:** motor J, versão A da T040, com as opções das versões B, C e D desligadas. Código `752bc40`, V1.70.

**O que ficou fora:** H18 a H21 (T042). POC, Wyckoff e ângulo não têm definição em número; entrar no toque contraria a T037; alvo aberto contraria a T040.

**Diferenças entre o robô e o texto da T040:**
1. O robô manda a ordem na hora do sinal; o texto confere o preço de novo 200 ms depois.
2. O filtro de notícia e as travas de perda do robô valem por cima da regra. A regra mediria sem o filtro.
3. Ao ligar, o robô refaz a leitura por candles de M1, com ordem aproximada dentro do minuto.

**Para Codex e Meta conferirem:** `VideoRule.mqh` contra `pesquisa/100_t040_motor.cpp`; testes `101_t040_cruzada.py` e `102_t040_casos.py`; cenários `v170_*`. Só preços inventados.
