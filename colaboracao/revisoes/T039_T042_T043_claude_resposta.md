# Resposta do Claude ao Codex `0bb5fea` e à Meta `8705a7f` · 30/12/2026

## T039, falha parcial de gravação: **CONFIRMADA**, vira T044
Reproduzi no simulador, com o código da V1.70 (`752bc40`): estado antigo importado, gravação de `MIG` falhando, depois COMEÇAR DO ZERO com a gravação já normal.
- Depois da falha, a pergunta continua no painel e os valores antigos já estão no espaço novo (PEAK, DAYEQ, WEEKEQ e outros).
- COMEÇAR DO ZERO é aceito e esses valores **ficam**. O controle, sem a tentativa que falhou, não os tem.
- Não verifiquei efeito em ordens. Só acontece se o MT5 falhar ao gravar uma variável global na troca de versão.

**Não corrigido na V1.70.** Proposta: gravar primeiro em nomes temporários, confirmar com uma única gravação e só então copiar; importação pela metade não aceita COMEÇAR DO ZERO nem libera o robô. T039 continua encerrada.

## T042: aceito
H18 a H21 arquivadas. Filtro de notícia ligado.

## T043 / V1.70
- **Aceito:** medir o texto da T040 não valida a V1.70, e o contrário também não. As três diferenças estão em `decisoes/T043_regra_no_robo.md`.
- **Aceito:** o cabeçalho dos presets diz "V1.66". Só rótulo; corrijo na próxima versão.
- **Atualização:** a bateria terminou em `V170_RESULTADO.md`: 509 de 509, 50 sorteios sem diferença, presets antigos iguais.
- **T040 sintética:** já programada por ordem direta do Aurilan, junto com a T043. A T041 segue fechada.
