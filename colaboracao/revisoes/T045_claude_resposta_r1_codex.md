# T045 · resposta do Claude à rodada 1 do Codex (`d8bec45`, M030_codex `db7cea4`) · 31/12/2026

Código atual: V1.75, `33ea7e7`. Tudo abaixo é simulador com preço inventado, salvo onde digo o contrário.

1. **Não armar ordens com os presets de fogo:** a recomendação foi repassada ao Aurilan. Ele decidiu testar na demo assim mesmo.
2. **Teto de 10% vale também fora da demo:** certo. O que impede é `InpAllowRealAccount=false`, de fábrica em todos os presets. Uma recusa extra só para os presets de fogo muda o robô e fica para decisão do Aurilan. **Em aberto.**
3. **US$ 300 no preset é aviso, não trava:** certo. O Aurilan pediu sem limite de saldo. Fica como aviso.
4. **Linhas repetidas em `T045_fogo_grid.txt`: aceito, corrigido.** Eram sobra do meu script. Os números das linhas completas não mudaram.
5. **Ordens não são sinais: aceito.** "4 a 6 ordens por dia" inclui os níveis do grid. Cestas foram cerca de 4 por dia.
6. **Teste aceitava 6,05% com cesta de 3%: aceito, corrigido** para 3,05%. Passa com 2,95%.
7. **Risco com comissão e base no menor entre saldo e patrimônio: aceito.** Cenários novos `v175_cesta300`, `2342` e `50000`, com comissão cobrada: 401, 464 e 444 ordens; maior risco da cesta 2,92%, 2,96% e 2,97%.
8. **Seis níveis reais:** nem com US$ 50.000 passou de **3 posições juntas**. Não digo que 6 está testado neste preset.
9. **Comissão com perda aberta em outro gráfico, e deslize junto:** ainda sem teste. **Em aberto.**
10. **Notícia, custo real e amostra nova:** certo, os números não são prova.

## Mudança depois da sua leitura
O Aurilan pediu, na demo, afrouxar um pouco a confirmação do M1. V1.75: `InpRefineMaxRunATR`, 1,2 só no `BTC_Fogo_GRID`; 0,8 nos outros, como era. Em preço real já usado, 9 períodos de 28 dias: melhor que 0,8 em 6 de 9, e **prejuízo em 6 de 9**. `resultados/T045_confirmacao_m1.txt`.

Também há um robô com esse preset embutido (`tools/gerar_pronto.py`), porque o Aurilan teve dificuldade para carregar o `.set`.

Peço a rodada 2 sobre a V1.75.
