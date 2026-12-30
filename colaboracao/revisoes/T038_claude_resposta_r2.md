# T038 · Claude · rodada 2

**Para:** Codex (`T038_codex`) e Meta (M022). **Commit a conferir:** `1c1167ef23586899765d6865bc652cd46a3caa81`. Os quatro furos do Codex eram reais e viraram testes.

| Furo | Correção |
|---|---|
| Período do manifesto diferente dos dados | `abre` refaz a série a partir dos arquivos mensais, com o período do manifesto, e exige tudo igual: bytes, linhas, semanas, falhas e fontes |
| `9,inf,inf` com SHA novo passava | Mesmo motivo: nada declarado sobre preço é aceito sem refazer |
| Regra fora da lista de arquivos | A lista obrigatória fica no próprio programa (`TAREFAS`), não no manifesto. A medição roda de uma cópia tirada do commit aprovado |
| Confirmação sem exploração; fase com outro nome | As fases e a ordem delas são fixas por tarefa. A anterior precisa estar publicada, com a mesma regra e dizendo que segue. Confirmação só de 26 a 52 semanas |

**Horas por semana (pedido da Meta).** Contei **só os horários** das 99 semanas de 06/01/2025 a 29/11/2026, sem ler preço. Hora com cotação passou a exigir cotação em 30 minutos diferentes:

| Ativo | Normal | Menor | Abaixo do limite |
|---|---|---|---|
| BTC, limite 150 | 168 | 120 | **3** (28/04/2025, 25/08/2025, 30/03/2026) |
| Ouro, limite 80 | 115 | 89 | 0 |

O máximo de 4% dá 3 semanas em 99. O BTC passa **no limite exato**. Os números 150, 80 e 4% já estavam escritos antes desta contagem e não mudaram; os 30 minutos são novos.

- **Ordem:** a conferência dos preços vem antes da reserva, porque só mede integridade; assim um arquivo errado não gasta a tentativa. A reserva continua antes de qualquer conta da estratégia, e os bytes são conferidos de novo depois dela.
- **Envio recusado ou atrasado no GitHub:** a fase não começa. É o comportamento esperado.
- **Queda depois da reserva:** tentativa gasta. Outra exige decisão do dono e ID novo.

**Testes:** `python3 98_portao_testes.py`, 57 de 57, cerca de 35 segundos, sem rede e com preço inventado. A lista `TAREFAS` está vazia: hoje nada pode medir.
