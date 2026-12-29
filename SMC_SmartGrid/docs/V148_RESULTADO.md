# V1.48: revisão de engenharia

Só para demo. Código no commit `bfe7ee4`. Substitui a V1.47 como candidata; nenhuma das duas foi instalada. Ainda **não é a V2.00**: falta estratégia nova aprovada e confirmação no MT5.

## Defeito achado e corrigido
Com o saldo alterado e o registro do histórico ilegível por mais de 10 segundos, o robô supunha o que tinha acontecido:

| Teste, 180 s sem ler | V1.47 | V1.48 |
|---|---|---|
| Saque de US$ 4.000 | queda falsa de 40%, travas acionadas | entradas suspensas, sem trava falsa |
| Depósito de US$ 5.000 | lucro falso de 33% no dia | entradas suspensas, referência certa quando volta |
| Saque com o MT5 fechado e histórico ilegível na volta | não medido | entradas suspensas, normaliza sozinho |

O mesmo cuidado entrou no resultado da cesta e nas estatísticas. **Efeito colateral aceito:** enquanto o histórico não volta, as travas de perda não atualizam. Não há entrada nova, e o stop continua na corretora.

Suspeita que **não** se confirmou: ordem sem stop que o robô não consegue proteger nem fechar por 3 ou 40 minutos. Ele já cuidava dela e não abria outra; ficou o teste.

## Compilação e testes
- MetaEditor real, execução 52573953436: **0 erros, 0 avisos**. EX5 SHA-256 `2d003021a6fb291e8c36ab1eb34709b1795081b7fe7ddab69816e9245b966ec0`.
- Simulador: **277 de 277**.
- Backtests: **os quatro da carteira deram as mesmas operações da V1.47, uma por uma** (comparação de arquivo inteiro).

Pacote `pacotes/SMC_SmartGrid_V1.48_DEMO.zip`, SHA-256 `3b19ea4a9fbae73044284080a117789166ddf53aaea66206f820875ebde251c5`.

Desempenho completo: [DESEMPENHO.md](DESEMPENHO.md). Segurança: [SEGURANCA.md](SEGURANCA.md). Limites: [LIMITACOES_E_RESPOSTAS.md](LIMITACOES_E_RESPOSTAS.md).

## Prova em moedas inéditas
O próprio EA, com os presets do ETH, em oito moedas nunca usadas: Impulso +0,037R e Pontuação +0,026R, **sem se distinguir de zero**. Não passou no critério registrado (T018). A V1.48 é candidata a teste em demo pela segurança, não por lucro comprovado.

## Falta
Testador do MT5, conferência visual no gráfico e demo.
