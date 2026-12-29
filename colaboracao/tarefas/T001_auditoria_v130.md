# T001: auditoria independente da V1.30

**Responsável:** Codex. **Commit do código:** `8538d1b`. **Saída:** `colaboracao/revisoes/T001_codex.md`

Não altere o código do robô nesta tarefa. Procure erro, não confirmação.

1. **Código MQL5** (`SMC_SmartGrid/MQL5`): uso de vela aberta, repintura, stop ausente, lote e risco errados, falha após reinício, corrida entre dois gráficos do mesmo ativo, trava de perda que não dispara.
2. **Impulso H1 e Pontuação H4:** a regra do código é a de `docs/V130_RESULTADO.md` e `docs/PONTUACAO_RESULTADO.md`?
3. **Simulador** (`tests/sim.cpp`, `pesquisa/lab.py`, `pesquisa/31_mais_retorno.py`): stop e alvo no mesmo minuto, spread, swap, deslize, olhar o futuro.
4. **Estatística:** sobreajuste, múltiplas comparações, Monte Carlo, período já visto. Quais números de `docs/V130_RESULTADO.md` são otimistas?
5. **Trava de 15%** contra queda histórica de 21%: o que recomenda?

**Aceite:** cada achado com arquivo, linha e forma de reproduzir. Separe o que executou do que só leu.
