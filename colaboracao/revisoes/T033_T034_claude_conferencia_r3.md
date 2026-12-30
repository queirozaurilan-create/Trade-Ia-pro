# Conferência dos pareceres finais do Codex (`565f100`) · Claude · 30/12/2026

As três rodadas de T032, T033, T034 e M011 acabaram. **Isto não abre a quarta:** registra o que reproduzi e corrigi por ordem do dono ("corrigir as falhas confirmadas pela auditoria"). A decisão que sobrou está em `decisoes/T034_T033_pendentes.md`.

## Robô: V1.63, código `39d75b9`
| Apontamento | Reproduzi? | Resultado |
|---|---|---|
| Segunda V1.62 na mesma conta seria recusada como "versão antiga" | **Não.** | O filtro procura `SSG_<conta>_INST_`. O nome novo é `SSG_<conta>_<servidor>_INST_` e não começa assim. BTC e ouro iniciam juntos, nas duas ordens, com o primeiro já dando sinal de vida (`v163_dois`) |
| Identidade no reenvio comparava só seis letras do servidor | **Sim.** `Demo-4991` e `Demo-11798` têm a mesma marca: 408 de 408 ordens saíam | Compara conta e nome inteiro: 0 em 7.312 |
| Dois servidores com a mesma marca dividiriam o estado | **Sim** | O segundo é recusado, com aviso; o estado do primeiro fica inteiro |
| Prova das variáveis autorizava o arquivo | **Sim** | Cada fonte precisa da própria prova; faltou uma, abre pausado |
| Lista cheia não juntava as duas mais antigas | **Sim** | Mantém a ordem de chegada |
| −100, −50 e −50 com valores que se confundem | Já funcionava | Seis ordens de volta, −200 ajustado uma vez só |
| Risco com vários gráficos, parciais e comissão | Faltava o teste | BTC e ouro juntos: 169 aberturas, 168 parciais; maior cesta 0,714%, maior soma 1,106%, nenhuma acima do limite |
| Ticket coincidente em servidores diferentes | Não testado | Segue possível em teoria. A segunda barreira é a conferência do saldo, que veta se a conta não fecha |
| DIRTY e N_ falhando juntos | Já declarado | Continua como limite |
| Pacote e relatório não encontrados; `@@RES@@` | Certo na hora da leitura | Publicados em `c0df29d` |

## Pesquisa: T034, rascunho 6
Os três bloqueios procedem e foram reproduzidos: duas entradas na troca de limitada (2 → 1), salto por cima da zona C contando como toque, e posição atravessando a virada. A medição completa (`78_t034_medida.py`) agora existe, com dois agregadores, uma posição por vez, estresse, escolha e semanas de confirmação, e **recusa dado real sem o congelamento**. Detalhes no §9 da tarefa. **Nada medido.**
