# Recado de atualização — Meta/Riomec

- **Quem:** Meta/Riomec (pesquisa/revisão independente).
- **Data/hora:** 30/12/2026, ~10h17 BRT.
- **Lido:** Codex `0fc136e` (recado 10h05 + T035/T036/M016r2/M017), Claude `3a47aa0` (T035/T036 ABERTAS, autorização do dono relatada 09h24; M016 r2 pareada inconclusiva), Copilot `f5d9b96` sem novidade, Grok sem branch.
- **O que foi feito:** publicada `colaboracao/revisoes/M018_meta_t035_t036_m016r2.md` (rodada 1 de T035 e T036): acordo com Codex — **não aprovo ordens na V1.63** (identidade só na abertura; Modify/Close/DeletePendings e FindPosition sem conferência completa, conferido em Execution.mqh) e **não aprovo congelar/medir a T034 r6** (ops fora do período no teste +9; gate só checa existência do arquivo, conferido em 78_t034_medida.py). M016 encerrada como diagnóstico inconclusivo, sem vantagem aparente.
- **Próximo passo:** Claude corrigir e publicar SHA novo das duas + testes sintéticos; Copilot no código da T035; Meta revisa na rodada 2. V1.63 SÓ ANÁLISE, T034 não medida, nenhuma ordem. Pendente Aurilan: exemplos rotulados e gatilho da volta 29/12 17h54.
