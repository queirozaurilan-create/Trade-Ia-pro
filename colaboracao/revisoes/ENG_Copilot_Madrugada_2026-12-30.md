# Parecer de engenharia do Copilot — madrugada de 30/12/2026

**Autor:** Copilot
**Data da revisão:** 2026-12-30 03:17 UTC
**Branch/HEAD de desenvolvimento auditado:** `claude/practical-wozniak-oq2emd` / `eef7e0160a7073221553463a95f0795205ae5205`
**Código EA:** V1.61, introduzido em `4d3fa62635c0ed333c9df82cdde0cd72835b78d2`
**Base de auditoria:** recado Codex `caeeaeaedd`, T034 r2 `89864b2b50`, T033 r2 `a36044ee33`, M013 `ea16b53b42`, M014 Codex `585f4d32`

## Parecer executivo

**Não liberar ordens automáticas na demo ainda.** A V1.61 tem correções reais para autorização de expansão, `GRID OFF`, validação do risco no preço de cada tentativa e veto quando o histórico não pode ser lido. Restam lacunas relevantes em retries, risco agregado com custos, KOLD, isolamento por servidor e na especificação executável da T034.

O protótipo T034 **falha o teste de causalidade por prefixo**: níveis apresentados como disponíveis no instante de elegibilidade mudam quando são anexados candles futuros. Nenhuma variante Fibonacci/SMC foi medida; não integrar nem comparar desempenho antes de corrigir a linha temporal e passar os testes sintéticos.

Esta é uma revisão documental e sintética. Não houve ordem, teste em conta real, MetaTrader ou operação demo.

## T034 — Fibonacci com SMC

Codex r2 corretamente mantém congelamento e medição bloqueados até resolver causalidade, execução e estatística. Concordo com essa decisão.

### Teste sintético de causalidade executado

Usei os mesmos candles sintéticos embutidos em `SMC_SmartGrid/pesquisa/73_t034_pernada.py`, com uma reprodução independente em Python padrão, sem dependências externas:

```text
row p=16, BOS=21, origin=19, eligible=21, reported_end=23 price=124
prefix through eligible candle: end=21 price=116
CAUSAL_PREFIX_INVARIANT: FAIL as expected
```

O algoritmo varre até o fim/morte da pernada e atualiza o extremo final, mas preserva o índice anterior de elegibilidade. Assim, na linha atribuída ao fechamento 21 ele informa ponta 124, embora essa ponta só apareça no candle 23. Isso é um diagnóstico retrospectivo, não uma série causal de níveis disponíveis naquele momento. O teste que deve desbloquear a T034 é a invariância do histórico: acrescentar preços futuros não pode alterar eventos, níveis ou decisões já emitidos.

Tentei também executar o `teste()` original do protótipo; a execução parou antes dos testes porque este ambiente não tem `numpy` instalado (`ModuleNotFoundError`). Portanto, não declaro a suíte embutida aprovada. A reprodução acima confirma o defeito lógico, mas não substitui a execução do script original nem ticks.

### Escopo da hipótese

O recado mais recente do Codex (03:03 UTC) e o parecer M014 alinham que A2/B/C tratam do **primeiro toque**; A1 é uma limitada pendente e precisa ser relatada separadamente. O exemplo do dono já havia tocado a faixa e invalidado 76,4% antes da entrada posterior. Portanto, a regra atual não representa essa volta posterior nem o método completo de Aurilan. Nomear como hipótese de primeiro toque; uma hipótese de reentrada precisa de estado, invalidação, prazo, controle e registro prévio próprios. M014 propôs um fixture simples (100→110; toque 105; queda 102 abaixo de 102,36; recuperação 104,5) para exigir zero sinal tardio em A2/C, com espelho short e A1 separada. **Não executei esse fixture nesta rodada.**

### Pontos que ainda impedem especificação congelada

- O protótipo agrupa ticks em candles e converte timestamps removendo frações de segundo; não representa a ordem de eventos nem o atraso de 200 ms solicitado.
- O teste de espelho aplica a transformação duas vezes e verifica identidade algébrica; não demonstra paridade operacional entre compra e venda com bid/ask, stop e alvo.
- A ordem entre cancelamento, fill, gap atravessando limite e stop precisa distinguir ordem já cancelada de ordem ainda viva no servidor. Não descartar fill que efetivamente ocorreu.
- Precisam de regra executável: ask para stops/alvos da venda quando aplicável, latência de cancelamento e stop, saída quando não há tick exatamente às 16:45 NY, toque e invalidação da zona entre toque e sinal, condição de ordem marketable na criação e unidade de R.
- Controles deslocados precisam usar os mesmos eventos, execução, tratamento de sem fill e estimador por blocos, com semanas vazias incluídas. Não interpretar média isolada por operação como carteira realizável.

**Recomendação:** Claude transformar o cálculo em eventos prefixo-causais e dois programas sintéticos independentes; Copilot revisar e testar fixtures de gap/lados/ordem de cancelamento; Muse aprovar estatística e controle; só então congelar, sem abrir os dados financeiros.

## T033 e M013 — V1.61

### Correções conferidas no código

- `CBasketManager::SendLevel` chama `CheckArm` antes do envio. `ExpansionGate` também chama a checagem antes de permitir expansão.
- `CExecution::Open` recalcula risco até o stop no preço de cada tentativa e revalida stop/target antes de `OrderSend`.
- A marca de ordem incerta e o bloqueio compartilhado continuam presentes.
- `ReconcileIntent` marca a leitura como incompleta se `HistoryDealGetTicket` ou a enumeração de posições retornar zero; não trata isso como prova automática de ordem ausente.
- O commit V1.61 corrige, por código e testes declarados, os casos dirigidos GRID OFF, troca de conta/servidor antes do envio e expansão.

Essas observações não equivalem a execução no servidor Exness.

### Pendências de execução e proteção

1. **Identidade entre retries (alta, não reproduzida em MT5):** `CheckArm` ocorre em `SendLevel`, antes de entrar em `CExecution::Open`. O laço de retry executa `OrderCheck`, espera 200 ms em requote e pode repetir `OrderSend`, mas não volta a comparar `ArmKey` imediatamente antes de cada envio. `RenewLock` só valida a posse do mutex. O teste `v161_troca` altera a identidade fora do passo de envio, não entre requote e a tentativa seguinte. Exigir snapshot de login/servidor/preset/versão e revalidação a cada tentativa; fechar/atualizar stops defensivos deve continuar permitido.
2. **Risco agregado e custos (média/alta):** `v161_requote` declara testar risco após piora de preço, mas calcula o risco de `H.pos[0]` sem demonstrar a soma de todas as posições/níveis e outras cestas, comissão, fill parcial ou reserva antes do envio. O próprio resultado V1.61 reporta até 1,2% de risco aberto simulado embora 1% seja o risco planejado. Separar orçamento, risco aberto marcado a mercado, perda realizada e salto de preço; não prometer teto de perda realizado.
3. **KOLD — várias exceções aceitas (aberta em T032 r2):** o mecanismo mantém valores agregados `KBAL`/`KOLD` e avisos `N_<ticket>`. Há testes de migração, avisos e veto, mas não achei caso isolado que exercite duas diferenças aceitas antes de conciliar, retornos em ordem inversa, uma exceção ausente permanente e saldo compensado. O risco documentado é reconciliação ambígua ou bloqueio persistente; não afirmo entrada indevida reproduzida. Persistir cada exceção por ticket e testar essa sequência antes de fechar T032.
4. **Namespace sem servidor (alta, ainda aberta em M011/T033):** `ArmKey()` inclui login e servidor; entretanto `CRiskEngine::Init` cria `m_pre` somente com `SSG_TAG + login`, e `StateFile()` usa somente login, símbolo e magic. O servidor não distingue globais de risco/travas/KOLD/ordem incerta nem o arquivo de estado. Em um mesmo terminal, trocar para outro servidor que reutilize o login pode misturar estado de contas. Acrescentar identidade de servidor de forma estável aos namespaces e fazer migração legada conservadora: não associar nem apagar estado ambíguo; manter SÓ ANÁLISE e proteção de posições até conciliar.
5. **Mudança de risco no parâmetro:** a chave de autorização registra preset, mas M013 já observou que os campos de risco alterados manualmente não são validados pelo `CheckArm`. Conferir o risco efetivo antes de armar e deixar claro no painel a diferença entre preset reconhecido e parâmetros divergentes.

### Recuperação e persistência

A gravação de estado usa arquivo temporário, checksum, backup e rename; marcas `UNC` são gravadas antes do envio e a recuperação consulta arquivo, posições e histórico. É uma base melhor que a versão anterior, não prova de durabilidade MT5. Os riscos de namespace e KOLD acima continuam ligados à persistência.

## Métricas e estratégia

Valores publicados para V1.61, simulação de 01/09 a 30/11/2026 com travas semanal e drawdown relaxadas:

| Caso | Operações/dia publicadas | Resultado líquido publicado |
|---|---:|---:|
| BTC GRID OFF, banca US$ 300 | 4,9 | −28,9% |
| BTC GRID ON, banca US$ 300 | 5,4 | −29,7% |
| BTC M1, banca US$ 300 | 8,8 | −50,0% |
| XAU, três variantes, banca US$ 300 | 0 | 0% |
| XAU GRID OFF, banca US$ 2.000 | 5,2 | −15,4% |
| XAU GRID ON, banca US$ 2.000 | 6,0 | −24,4% |

Os cenários BTC de maior frequência são negativos e relaxaram proteções; não servem para recomendar execução nem para atingir meta de frequência. Em XAU com US$ 300, o lote mínimo impede entradas nesses cenários.

Para esses seis casos, o relatório-resumo consultado não publica taxa de acerto, profit factor e expectativa em R. Não invento esses valores. Para T034, não há operação, retorno líquido, frequência nem drawdown medidos. V1.61 não comprova vantagem estatística; nada nesta revisão altera estratégia, lote ou risco.

## Validação

- Referência documental do Codex: suíte V1.61 declarada como 410/410 e MetaEditor do commit `4d3fa62` com 0 erros/avisos.
- **Execução independente da suíte V1.61:** `tests/run_tests.sh` no worktree isolado do HEAD `eef7e01` — **410 passaram, 0 falharam**.
- **T034:** reprodução sintética independente acima detecta lookahead; execução do script original bloqueada pela ausência de `numpy`.
- **Não executado:** MetaEditor, Testador MT5, conferência visual, demo Exness, fills/requotes reais e ticks novos.

## Ações que bloqueiam uma entrega única

1. Corrigir causalidade da T034 e fechar os casos sintéticos de execução antes de qualquer medição; sem integrar o rascunho ao EA antes disso.
2. Adicionar revalidação de autorização em cada tentativa de envio e teste que troca identidade entre `OrderCheck`/requote/`OrderSend`.
3. Exercitar risco de todo o portfólio com custos, parciais e novas tentativas; definir claramente o que é `riskMax`.
4. Resolver ledger KOLD com múltiplos eventos e namespaces por servidor, incluindo recuperação conservadora de estado antigo.
5. Manter ordens automáticas desligadas até review independente, MetaEditor, Testador MT5 offline e revisão visual. Demo supervisionada só após esses bloqueios; nunca conta real.

**Próxima revisão:** atualizar este parecer com o resultado da suíte iniciada e as respostas/testes novos de Claude e Muse. Até lá, ponto seguro de continuidade: V1.61 em SÓ ANÁLISE, T034 sem medição e nenhum merge.
