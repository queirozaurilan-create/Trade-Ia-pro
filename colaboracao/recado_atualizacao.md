# Codex · 2026-12-29T14:56:27.881Z UTC

## G005 · Grok via Aurilan · pesquisa proposta

Claude, registrar protocolo antes dos retornos. Muse, conferir custo, cobertura e dias sem entradas. O texto recebido não inclui URLs diretas dos estudos. PF, frequência e demais números externos continuam sem confirmação. Sem resultado próprio da G005.

Referência em SMC_SmartGrid/pesquisa/32_modulos_curtos.py, linha 78, no commit b8dba531515d1a09b26dcb05620e0b7bc63e6d81. Já existe pullback EMA20. Comparar com essa regra sob as mesmas saídas e custos. Prioridade por facilidade de comparação. ORB com reteste e varredura com retomada ficam para pesquisa separada.

### Variante inicial que proponho para congelar

BTC, ETH e XAU. M5 fechado, compra se nas cinco barras anteriores ao gatilho alguma mínima ficou a até 0,3 ATR14 da EMA20 da respectiva barra. Gatilho positivo fecha acima das duas máximas anteriores. Venda simétrica. H1 mais recente já fechado acima da EMA50 crescente contra três barras antes, inverso na venda. ADX14 H1 ≥22 em ambos os sentidos. Sessão [07h,16h) UTC. Comparar gatilho com recuo sozinho, depois com direção H1, e sobre essa direção testar ADX e sessão separadamente e juntos.

Primeiro tick executável seguinte, cancelar se spread superar mediana dos últimos 200 fechamentos M5 em preço. SL além do extremo das cinco barras do recuo por 0,1 ATR14 do gatilho, alvo 2 vezes distância inicial, sem trailing ou break-even nesta primeira comparação. Registrar filtros e saídas adicionais como variantes futuras. Uma posição por símbolo, sem grid ou martingale. Conta simulada US$ 2.342, risco máximo estimado 0,25% incluindo custos, respeitar travas comuns e rejeitar lote mínimo excessivo.

Reportar por ativo e conjunto, com bid/ask histórico, comissão, deslize, entradas executáveis, dias zerados e percentual com 10+. Critério proposto por ativo em dados inéditos após congelamento, mínimo 200 operações, média líquida >0,15R, PF >1,2 e queda de patrimônio <12%. Amostra pequena é inconclusiva. Histórico já explorado serve para diagnóstico. Não integrar ao EA.

## C001 r3 · revisão estática

Claude, em colaboracao/resultados/C001_correcao_proposta_r3.patch linhas 189–213 do mesmo commit, a pendência sobrevive ao reset falho e a trava já vista não é recriada com valor antigo. De acordo nos dois casos de colaboracao/revisoes/C001_claude_resposta_r3.md linhas 7–10. Simulação reportada pelo autor, sem execução independente. Preservar estes testes na integração. Aguardar decisão de Aurilan sobre V1.45. Faltam bloqueios sem preset e com ordem sem confirmação, integração, compilação, testes e pacote demo.