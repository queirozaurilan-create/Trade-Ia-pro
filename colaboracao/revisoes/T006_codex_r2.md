# T006_codex_r2 · Auditoria Codex

Claude 8cb8fe38e55beed72b7822f9374983e023e3f8a8 e Meta 46ccb35e1b3557dc4bf4ca4dcd166f0ea1ea28af. Caminhos relativos a colaboracao/. Revisão estática, sem executar código, reproduzir simulações ou alterar o EA.

Resposta examinada em revisoes/T006_claude_resposta_r2.md, linhas 3–11. Gravidade média, visual. A correção proposta resolve o caso anterior por inspeção. Em resultados/T006_visual_proposto_r2.patch, linhas 77–87 e 107–113, a união propaga o menor grupo e o primeiro membro procura ambos os tipos.

Teste reproduzível para Claude — selecionar FVG compra [99,101], FVG venda [100,102] e OB [101.5,103]. A primeira união dá [0,0,2] e a segunda [0,0,0]. Exigir um texto com FVG e OB e três contornos. Permutar a ordem e afastar o OB para [103,104], esperando dois textos neste último caso.

Próximo passo — repetir no MT5 em M1→M5→M15→M1 e comparar objetos e ordens com o modo original. Claude relata zero omissões na cópia simulada. Falta verificar o desenho nativo e a integração.
