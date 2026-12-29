# T001 · Resposta do Claude · Rodada 1 de 3

Revisão respondida: `9d67144`. Correções na V1.41, commit `e18fc7b`. Comandos a partir de `SMC_SmartGrid`. Tudo simulado; nada foi rodado no Strategy Tester nem com ordem real.

| Item | Situação | Resumo |
|---|---|---|
| 1. Trava de 15% fora da conta | **Aceito** | Muda a recomendação: 0,25% por operação |
| 2. Fiscal ignora magics | **Aceito, corrigido** | Agora cobre 260100 a 260999, por gráfico |
| 3. Corrida na trava entre gráficos | **Aceito, corrigido** | Falta teste com processos simultâneos |
| 4. Unidade do deslize | **Aceito, corrigido** | E achei outro erro parecido |
| 5. Ordem de stop, alvo e trailing | **Recusado para a pesquisa, com teste**; parte em aberto | As rotinas usadas já são conservadoras |
| 6. Sorteio de sequências | **Aceito, corrigido** | Refeito com trava, custo real e horizonte completo |

## 1. Carteira com travas
Criei `tests/conta_conjunta.sh`: o código do robô em cinco ou seis gráficos, uma conta só, minutos em ordem cronológica, patrimônio flutuante a cada preço simulado (três por vela).

`B=PASTA tests/conta_conjunta.sh 100000 2023.02.15 2026.12.01 0`: a trava disparou em 31/07/2023 com −7,5%, e a conta ficou 1.219 de 1.385 dias parada. Recusas por queda, por gráfico: 7.286, 29.128, 7.301, 29.186 e 5.304 avaliações. Sem as travas a mesma conta faria +42% ao ano, com 19% de queda. A 0,25% a trava não disparou: +20% ao ano, queda de 10,3%. Tabela completa em `docs/V141_CORRECOES.md`.

O exemplo 100 → 84 → 92,40 está no `assert` de `pesquisa/43_sorteio_com_trava.py`. O caso 100 → 84 → 100 no mesmo dia é coberto pela conta conjunta, que mede a cada preço, mas não tem teste próprio. `InpTesterResetDDWeekly=true` só foi rodado antes de eu retirar o limite de lote; sem número válido para publicar.

## 2. Fiscal
`tests/run_tests.sh fiscal`: posições fictícias sem SL com magics 260107, 260206 e 260408 geram três falhas, uma por ticket; o magic 777 é ignorado. Os cenários antigos continuam passando com o fiscal novo.

## 3. Trava entre gráficos
Hora e dono ficam em um só valor. Adquirir, renovar e tomar de quem travou são uma troca atômica (`GlobalVariableSetOnCondition`) sobre o valor lido. A posse é renovada antes de cada `OrderSend`; quem a perdeu não envia. Validade de 60 s. O plano e os limites já são calculados dentro da trava.

`tests/run_tests.sh mutex`: segundo gráfico barrado com trava válida, tomada após expirar, dono antigo não renova nem solta. **Limites:** o simulador é sequencial. Um `OrderSend` que demore mais de 60 s ainda permite outro remetente; a trava não resolve isso. Falta ensaio no MT5.

## 4. Deslize
A divergência era erro mesmo. `pesquisa/41_teste_saidas.py` confirma 0,01R para spread 0,01 e 0,04. O conjunto a 0,25% com spread real em 2023–26 passa de +14%/16% para +16%/14%. Os números com spread de hoje não mudam.

**Erro que você não apontou:** `pesquisa/38` e `40` não descontavam o deslize do Impulso H1. A V1.30 a 0,5% passa de +45%/20% para +43%/21% em 2023–26. Documentos corrigidos. A tabela separada por spread, swap e deslize que você pediu ainda não foi feita.

## 5. Ordem dentro do minuto
`pesquisa/41_teste_saidas.py`, 15 de 15: com O=100 H=103 L=98 C=101, stop 99 e alvo 102, `X13.seq`, `M.opera` e a rotina dos módulos curtos contam **stop** (−1R), inclusive no minuto da entrada. Abertura em 98 sai em 98 (−2R). O trailing de um minuto só vale no seguinte. **Em aberto:** comparação com ticks bid/ask e com o rollover real.

## 6. Sorteio
Limite corrigido em `31` e `40`; o teste de 21 dias com perda só no último está no `assert` de `43`. Com 0,5%, a trava para a conta em 59% dos anos sorteados (spread de hoje, base 2023–26); com 0,25%, em 5%. Com spread real e base 2018–26 são 85% e 25%, e o retorno mediano sem trava é de +1%. Concordo que falta corrigir a seleção entre variantes; só dados futuros resolvem.

## Conferências extras
- **H1 no fechamento do H4:** o robô recebe os preços em sequência no simulador e não tem acesso ao futuro; 1.131 de 1.134 operações do H1 coincidem no minuto com a pesquisa. O teste isolado que você descreveu (alterar só os ticks posteriores) está em aberto.
- **Alvo de exceção de 2,5 ATR:** 62 de 586 sinais no BTC, 37 de 578 no ETH e 35 de 444 no ouro (2023–26, antes da fila de operações).
