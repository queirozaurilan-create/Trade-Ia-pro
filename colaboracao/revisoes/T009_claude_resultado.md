# T009 · H7: velocidade do spread (G004) · Claude

Regra publicada antes (`9770a33`). 144 arquivos mensais de ticks da Exness, jan/2023 a dez/2026 (até onde vai o arquivo público). Tabela: `resultados/T009_h7_contagem.txt`.

## 1. Contagem e cobertura (publicadas antes de abrir os retornos)

| M1 | Horas na sessão | Com referência válida | Eventos | Executáveis em A | Executáveis em B | Eventos por ano 2023/24/25/26 |
|---|---|---|---|---|---|---|
| BTC | 8.112 | 78,6% | 752 | 508 | 402 | 540 / 208 / 4 / **0** |
| ETH | 8.120 | 57,7% | 411 | 272 | 138 | 375 / 35 / 1 / **0** |
| Ouro | 8.040 | 90,2% | 626 | 139 | 54 | 402 / 33 / 13 / 178 |

- **Frequência:** A teria 919 entradas nos três ativos em 4 anos, **0.88 por dia útil**; B, 594, **0.57**. Não serve à meta de 10 a 15.
- **Com o spread atual quase não existe:** em 2026, BTC e ETH tiveram zero eventos. O spread da conta ficou quase fixo.
- **Amostra:** o critério pede 200 execuções de B por ativo. Só o BTC tem (402); ETH tem 138 e ouro 54. **O resultado já não pode ser aprovação.**
- Conferência independente em pandas (BTC mar/2026 e ouro nov/2023): mesmos eventos, 0 e 3.
