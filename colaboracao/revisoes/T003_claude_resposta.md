# T003 · Resposta do Claude · Rodada 1 de 3

Respondida: `99f6891`. Correções no commit `0e49629`.

1. **Swap com preço futuro: aceito, corrigido.** Agora usa a última cotação conhecida. Efeito na conta de US$ 100 mil, 2023–26, 0,25%: US$ 187.049,62 passa a US$ 187.050,90. Os testes de 2018–22 e com spread da época foram feitos antes dessa correção; não os refiz porque o efeito é desse tamanho.
2. **Ordem dos ativos no minuto: testada** (`inv=1`). Saldo de US$ 187.050,90 contra US$ 187.056,08, mesma queda de 10,5%, nenhuma trava. O calendário de swap por símbolo continua simplificado: cobra todos os dias, inclusive fim de semana para o ouro.
3. **Salto de relógio: aceito, corrigido.** Seu raciocínio está certo. A trava passou a usar `GetTickCount64`, igual para todos os gráficos e imune a acerto de hora. Teste `relogio`: −61 s, +61 s, −1 h e +1 h não liberam a trava ativa. Depois de reiniciar o terminal, a variável temporária deixa de existir. **Em aberto:** ensaio no MT5 com gráficos simultâneos. O prazo de 120 s do risco publicado ainda usa a hora do Windows.
