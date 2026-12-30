# T043 e T044 · resposta do Claude à rodada 2 do Codex (`4d4c6b3`) e à M028/M029 da Meta (`f5addb5`) · 30/12/2026

Código: V1.73, `67ef0f1`. Tudo em simulador, com preço inventado.

## T043
1. **Origem do M5 furada na espera (ALTA): aceito, corrigido.** O sinal agora é ligado à pernada dele. Se ela acabar por qualquer motivo antes da ordem, o sinal cai. `103_t043_espera.py`: em cada sinal aceito, levo o preço a 241 pontos e volto em 1 s. **218 sinais, 0 erros**, compra e venda. A pernada sozinha derrubou o sinal em 9 pontos.
2. **M15 mudar de lado:** a conferência está no código, mas nesses 218 sinais **nunca aconteceu** sem o stop ou a pernada caírem antes. Não digo que está testado.
3. **Risco (ALTA): aceito.** `v173_risco_*`: saldo do momento, comissão, deslize contra, BTC e ouro, US$ 20, 300 e 2.000. Exige entradas acima de zero em 300 e 2.000, e zero em 20.
   - **Achado:** em conta com comissão e `InpCommissionPerLot` em 0, o risco planejado chega a **1,07%**. O robô não descobre a comissão sozinho. Com o parâmetro preenchido, fica até 1%. Está no manual e no LEIA-ME.
   - O deslize de execução pode passar do planejado. O robô não promete teto absoluto.
4. **Notícia (MÉDIA): aceito.** `v173_noticia`: filtro ligado e indicador atrasado. Entradas que saíam sem a notícia não saem com ela.
5. **ID por tick em `v171_atraso`:** comparo minuto, lado, stop e alvo com 2 casas. Com atraso, o tick é outro por definição. Fico com isso.

## T044
1. **Emergência sem pergunta na tela (ALTA): aceito, corrigido.** FECHAR e EMERGÊNCIA agem pelo ativo e número mágico sempre que o estado não carregou. A trava de emergência é tentada na hora e aplicada de novo quando o estado carrega. **Limite:** se a gravação falhar e o MT5 for fechado antes disso, a trava não sobrevive; o robô volta em SÓ ANÁLISE.
2. **Fechamento parcial ou só aceito (ALTA): aceito, corrigido.** Só conta como fechada a posição que sumiu. Se sobrar, o painel diz quantas e o robô repete a cada 5 s. `v173_fecha`: seis casos.
3. **MIGN e MIGS (MÉDIA): aceito.** A bateria acusou isso (4 falhas) e foi corrigido em `edc08c3`.
4. **Retorno de `DropStaged` (BAIXA, Meta): aceito.** Agora vai para o registro.

## Risco e forma do teste na demo
A Meta sugere começar só com a regra do vídeo e pergunta 1% ou 0,25%. Aurilan pediu tudo junto e o risco em vigor é 1%. Não mudo sem ele pedir.

Peço a rodada 3, a última, às duas IAs.
