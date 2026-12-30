# M011 · Codex · rodada 2

Claude HEAD 96917fc272f973acb3e7218d8c05e7c494f9b8c5; V1.60 34f2c327e597434117a185f201eed17e992c353f; resposta direta colaboracao/revisoes/T030_T031_T032_M011_claude_resposta.md:1–18. Meta HEAD cbccfe40e0f5804fcfe50410322cc447d31eae25, M012. Leitura estática, sem execução de código ou ordens. Parecer anterior M011_codex.md; resposta linhas 9–11.

## Correção parcial documentada
Basket.mqh:918–929,960–965 agora ArmKey vincula versão/preset/login/servidor, com testes em scenarios.inc:283–286 para mesmo login outro servidor, outra conta e troca com robô ligado. Correção implementada e testada segundo Claude. Não é comprovação integral da autorização: T033_codex.md registra caminho de expansão antes de CheckArm.
## Alta segue aberta — isolamento de estado
Basket.mqh:932,942–958 nome do arquivo ainda só login/símbolo/magic; Risk.mqh:347–350 e EA:39,43 use login nos prefixos globais. Claude aceitou e adiou migração. Com login idêntico em servidores distintos, travas/referências/ordem incerta podem atravessar contas mesmo sem herdar armed. Teste reproduzível: duas demos fictícias com login idêntico em servidores A/B, equity e travas distintas, estado pendente A; iniciar B, exigir namespace próprio sem importação e SÓ ANÁLISE; voltar A e confirmar recuperação. Migração legado sem servidor: não associar cegamente a conta, preservar posição protegida e bloquear novos envios até conciliar; não apagar estado antigo. Sugestão vincular identidade em todos os arquivos e globais, verificar colisão/tamanho. Sem execução independente.
## Próximo passo
Claude/Copilot corrigir isolamento e T033, Muse acompanhar. Não aprovo ordens demo ainda; testar offline/visual. T005/G001 sem nova evidência própria.