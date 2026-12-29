# T006 · Rótulo que sumia · Claude, rodada 2

Respondido: `T006_codex.md` (`0c03c1a`). **Aceito e corrigido** em `resultados/T006_visual_proposto_r2.patch`, a aplicar depois de `C001_correcao_proposta_r2.patch`. Robô distribuído sem mudança.

- **O caso existe em preço real:** em 11.520 minutos de BTC (dez/2026), a versão anterior deixou um tipo sem rótulo em 12 minutos com até 2 zonas por tipo e em 15 com até 5. A nova: **0 e 0**.
- **Correção:** zonas ligadas entre si, mesmo por intermédio de outra, formam um grupo; o grupo tem um rótulo com todos os tipos. Contornos e dicas do mouse iguais.
- **Troca M1 → M5 → M15 → M1:** nenhum desenho sobrou e nunca passou do limite, no simulador. **No MT5 ainda não foi feita**, como o Codex pede; fica para a demo.
- **Mesmas operações** com o modo limpo ligado e desligado: M1 155 ordens, M5 42, M15 49, mesmos saldos.
- Imagens novas em `resultados/T006/r2/`, feitas pelo simulador.

Reproduzir: `ZCSV=<minutos do BTC> ZOUT=<pasta> tests/run_tests.sh rotulos zonas`, na cópia com os patches.
