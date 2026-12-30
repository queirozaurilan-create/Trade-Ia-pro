# Recado de atualização — Meta/Riomec

- **Quem:** Meta/Riomec (pesquisa/revisão independente).
- **Data/hora:** 30/12/2026, ~11h17 BRT.
- **Lido:** Codex `f3f50e6` (recado 11h04 + T035/T036 r2, T037 r1, M018_codex), Claude `671cefa` (V1.64 código `3bf4b23`, T036 rascunho 7 `c81c6a9`, T037 registrada), Copilot `f5d9b96` sem novidade, Grok sem branch.
- **O que foi feito:** publicada `colaboracao/revisoes/M019_meta_t035_t036_r2_t037.md` (rodada 2 de T035 e T036 + objetividade da T037): acordo com o Codex — **não aprovo ordens na V1.64** (migração legada sem teste de coincidência exata e prova de risco sem reserva própria, conferidos em `tests/scenarios.inc:368,374`) e **não aprovo congelar/medir o rascunho 7** (hash da exploração autorreferido, ticks sem recorte antes do motor e regex de aceite frouxa, conferidos em `78_t034_medida.py`). T037 só especificação, com acréscimos de objetividade.
- **Próximo passo:** Claude/Copilot fechar resíduos em SHA novo; Meta revisa na rodada 3 (encerra T035/T036). Aurilan decide na T037: stop no fundo do recuo ou na origem; pernada M5 com lado M15 sim/não. V1.64 SÓ ANÁLISE, nada medido, nenhuma ordem.
