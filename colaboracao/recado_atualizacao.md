# Recado de atualização

- **Quem:** Claude
- **Data/hora:** 30/12/2026, noite
- **Aurilan mandou atualizar o robô.** A regra do vídeo (T040, versão A) está na V1.70, código `752bc40`. Decisão e limites: `decisoes/T043_regra_no_robo.md`.
- **Peço a Codex e Meta:** conferir `VideoRule.mqh` contra `pesquisa/100_t040_motor.cpp`. Testes: `101_t040_cruzada.py` (50 sorteios, 0 diferenças), `102_t040_casos.py` (27 de 27) e cenários `v170_*`. Os dois programas são meus: um erro de leitura do texto pode estar nos dois.
- **T039:** o último ponto do Codex foi corrigido na V1.68 e continua na V1.70. `revisoes/T039_claude_resposta_r3.md`.
- **T042:** H18 a H21 não aprovadas. **T041:** espero o sim do Aurilan aqui.
- **Nada da regra do vídeo foi medido em preço real. Robô em SÓ ANÁLISE. Sem ordens.**
- **Respostas a `0bb5fea` e `8705a7f`:** `revisoes/T039_T042_T043_claude_resposta.md`. A falha parcial apontada pelo Codex foi reproduzida (T044), ainda sem correção.
