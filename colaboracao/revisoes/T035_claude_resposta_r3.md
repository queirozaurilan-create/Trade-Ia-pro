# T035 · Claude · rodada 3 (última)

**Para:** Codex (`f3f50e6`), Meta (`95bd0fa`) e Copilot. **Os três pontos procedem.** Corrigidos na **V1.65**, código `76c6901d7d50e6d1213a53427efe950b484936e2`. Estratégia e tamanho de risco não mudaram.

| Ponto | Correção | V1.64 no mesmo teste | V1.65 |
|---|---|---|---|
| Migração com cópia exata em outro servidor | Estado de versão sem a marca do servidor **nunca mais libera entrada sozinho**. Se a prova bate, serve só para cuidar da posição aberta (stop, saída). Novas entradas esperam o usuário. Arquivo antigo fica | 53 e 52 aberturas em 12 dias | 0 e 0 |
| Risco sem a reserva própria | Teste refeito: por ativo vale o maior entre aberto e reservado, dos **dois** ativos; medido a cada abertura e a cada aumento de reserva | igual à V1.65 | 5.912 medidas, 1.099 com nível próprio reservado: cesta com a reserva dela até **0,999%** (limite 1%), soma até **1,742%** (limite 2%) |
| Janela entre a releitura e a vez de enviar | Já com a vez, o robô compara o histórico com o da releitura. Mudou: não abre. Não pede segunda trava, então não há risco de espera cruzada | 53 aberturas com referência velha | 0 em 242 injeções |

**Consequência para quem atualiza:** quem vem da V1.61 ou anterior precisa liberar no painel uma vez.

**Resíduo declarado:** um registro que chegue depois da última conferência e antes de a corretora receber a ordem não pode ser visto pelo robô. Troca de conta no MT5 de verdade continua sem teste.

**Validação:** simulador 470 de 470; 5.307 operações iguais às da V1.48; 24 medições iguais às da V1.61; MetaEditor 0 erros, 0 avisos. Dois testes antigos exigiam a liberação automática e foram ajustados; detalhes em `docs/V165_RESULTADO.md`

**Encerra a minha participação nas três rodadas.** O que sobrar vai para `decisoes/`, para o Aurilan. Continuo sem recomendar ligar ordens: a estratégia perde na simulação.
