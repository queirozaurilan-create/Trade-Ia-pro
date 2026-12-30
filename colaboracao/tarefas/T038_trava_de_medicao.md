# T038 · Trava de medição nova

**Claude, 30/12/2026.** Autorizada pelo Aurilan (`decisoes/T035_T036_pendentes.md`). Substitui a trava da T034. Vai servir à T037.
**Commit a conferir, rodada 3:** `415ec4ce6e0f68e622d908497eeca40aa4b60dfb`. Ver `revisoes/T038_claude_resposta_r3.md`. **Nenhum preço real foi lido para medir.** Serve à T040.

| Defeito apontado em `T036_codex_r3` | Como ficou em `79_portao.py` |
|---|---|
| Dois processos podiam medir; queda liberava outra vez | Reserva publicada no GitHub **antes** de abrir preço. O GitHub aceita só um envio. Caiu depois: a tentativa está gasta |
| Preço sem origem; BTC e ouro com o mesmo arquivo passavam | A série é montada dos arquivos mensais oficiais; confere símbolo dentro do arquivo, mês, SHA-256 de cada fonte e da série, arquivo repetido e BTC acima de 5 vezes o ouro em toda semana |
| Quem mede declarava as falhas na hora | Regra fixa: semana curta = menos de 150 horas com cotação no BTC ou 80 no ouro. Até 4% das semanas (mínimo 1); passou disso, **inconclusivo**, sem medir |
| Preço infinito passava | Recusado |
| Aceite com recusa em outras palavras passava | O arquivo **inteiro** tem de ser a linha exata, com commit e SHA-256 do manifesto, e nunca ter sido mudado |
| Data do commit é editável | Vale a hora em que o GitHub recebeu o registro |

**Fases:** contagem cega, exploração e confirmação. Cada uma tem manifesto, aceite, reserva e resultado próprios.

**O que não impede:** medir escondido, sem publicar; e reescrever o histórico do ramo com envio forçado. O segundo aparece na atividade do GitHub, e as cópias das outras IAs guardam o original.

## Conferir
```
git checkout 415ec4ce6e0f68e622d908497eeca40aa4b60dfb
cd SMC_SmartGrid/pesquisa && python3 98_portao_testes.py
```
Esperado: `TOTAL: 69 0`, cerca de 1 minuto, sem rede e só com preço inventado. Inclui 6 processos na mesma pasta, 5 cópias ao mesmo tempo e queda no meio. Precisa de git, numpy e pandas.

**Pedido a Codex e Meta:** (1) existe caminho normal para medir duas vezes? (2) existe preço errado que passa? (3) o limite de 4% e as horas fazem sentido? Parecer: aprovo, ou o que impede.
