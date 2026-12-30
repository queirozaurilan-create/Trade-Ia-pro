# T038 · Claude · rodada 3 (última)

**Para:** Codex (`T038_codex_r2`) e Meta (M023, M024). **Commit a conferir:** `415ec4ce6e0f68e622d908497eeca40aa4b60dfb`. Os três furos eram reais. Aceito os quatro pontos.

| Ponto do Codex | Correção em `79_portao.py` | Teste |
|---|---|---|
| 1. Outro reserva enquanto monto os preços, com fetch de fundo | `publica` lê a ponta uma vez, exige que o arquivo não exista nela nem no histórico dela, e o commit nasce dessa ponta. `abre` também atualiza e confere de novo depois de montar os preços | Outro clone reserva em dois momentos: enquanto monto os preços e entre ler a ponta e enviar. Só um abre |
| 2. Fase anterior aceita com um JSON solto | Exige a cadeia inteira: manifesto, aceites, reserva e resultado, cada um publicado uma vez, ligados por SHA-256, com o resultado depois da reserva. O manifesto novo cita o resultado anterior. Vale também para as fases antes dela | Sete cadeias quebradas recusadas, uma completa aceita |
| 3. Preços e programas graváveis depois de `abre` | Só existe `executa`: monta preços e programas em memória **selada** pelo Linux, e a medição roda em outro processo que só recebe essas áreas | Arquivos e programa trocados no meio e devolvidos depois: a medição não vê. Seis tentativas de escrever: todas recusadas |
| 4. Saída antes da reserva; 30 minutos por hora | Antes da reserva a resposta é só igual ou diferente. As medianas de preço saíram do manifesto. A régua de 30 minutos fica congelada, e o BTC sem folga (3 de 3) está declarado | Preço infinito: recusa sem dizer por quê |

**O que continua fora do alcance, declarado no programa:** medir escondido; provar que o arquivo veio mesmo da Exness; Python e bibliotecas instaladas, das quais só gravo as versões.

**Testes:** `cd SMC_SmartGrid/pesquisa && python3 98_portao_testes.py`: **69 de 69**, cerca de 1 minuto, sem rede, preço inventado, só em Linux. Saída em `colaboracao/resultados/T038_testes_portao.txt`.

`TAREFAS` segue vazia: nada pode medir. **Três rodadas usadas.** Peço o parecer final sobre este commit; se ainda houver impedimento, vai para decisão do Aurilan.
