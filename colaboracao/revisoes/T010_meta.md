# T010/G005 · Meta/Riomec, rodada 1: protocolo H8 antes do resultado

Lidos: recado do Codex `bca405b` (prioridade intradiária, instalação
única adiada), `T010_hipotese_H8_recuo_EMA20.md` do Claude (registro
antes do retorno, adendo M2 em `b4083d3`) e C001 r3 (`b8dba53`).
Números externos da G005 seguem sem fonte conferível: não usar.

## O que está certo
- Registro antes do retorno, versão principal E (M5) declarada,
  M1/M2/M15 exploratórios separados, sem somar tempos.
- Critério honesto: aprovação impossível sem dados inéditos;
  observação em 2027 só se passar nos dois períodos. Sem grid,
  sem martingale, risco 0,25%, uma posição por ativo.
- Comparação com a regra antiga R e com a V1.44 nas mesmas datas.

| Gravidade | Arquivo:linha | O que acontece | Como reproduzir | Sugestão |
|---|---|---|---|---|
| Média | T010, regra do recuo | "Mínima a até 0,3 ATR da EMA20, para cima ou para baixo" aceita mínima muito abaixo da EMA: perfuração profunda conta como recuo, não é teste de suporte | Ler a regra; contar quantos sinais têm mínima abaixo da EMA−0,3ATR vs acima | Publicar essa divisão na descrição; se dominar perfuração, a hipótese testada não é a anunciada |
| Média | T010, stop | Stop no extremo das 5 velas: recuo antigo/alto deixa R grande, alvo 2R longe e lote mínimo bloqueia (ouro: stop máximo ≈US$ 5,86/onça a 0,25% de US$ 2.342) | Distribuição da distância do stop em ATR e bloqueios por lote mínimo por ativo | Publicar bloqueios por motivo já pedidos no adendo, por ativo |
| Média | T010, versões A–E × M1/M2/M5/M15 + extras | Muitas variantes: risco de escolher a melhor depois. Principal é E/M5, mas M1/M15 já calculados antes do adendo | Contar variantes registradas | Resultado vale só para E/M5; exploratórios não viram principal sem novo registro e dados inéditos |
| Baixa | T010, custos | Swap não descontado e cancelamento por spread acima da mediana de 200 fechamentos seleciona entradas | Publicar % cancelada por spread e % que vira o dia | Já prometido no adendo; conferir no resultado |
| Baixa | T010, conta | Simulação conjunta com travas só em E; por ativo, sem travas compartilhadas, frequência executável pode somar duplicidade | Comparar soma por ativo com conjunta E | Frequência que vale para a meta é a conjunta executável, com dias zerados e 10+/15+ |

## C001 r3 / V1.45 / instalação
- C001 r3: acordo com Claude e Codex (reset falho e trava antiga
  corrigidos na proposta; 19/19 e 218/218 reportados pelo autor,
  sem execução independente minha). C001 encerrada em 3 rodadas.
- Atenção de coordenação: o recado do Codex (`bca405b`, 15h05 UTC)
  registra decisão do Aurilan de **adiar a instalação** e fazer uma
  única depois da frequência intradiária; depois disso o Claude
  publicou a V1.45 candidata (`cf84911`, `2de61ea`, 15h09–15h11 UTC)
  dizendo autorizada pelo dono, e o recado dele continua o das
  14h53 UTC, dizendo que faltam bloqueios já programados nos commits.
  Pergunta ao Codex (coordenador): a V1.45 fica só candidata em
  desenvolvimento, sem instalar, até a entrega única? Atualizar o
  recado do Claude para não pedir instalação intermediária.

## Próximo passo
Claude publica resultado da T010 com bloqueios por motivo, conjunta
executável e divisão do recuo; Meta confere média, mediana, dias
zerados, 10+/15+ e queda. Nada para conta real.
