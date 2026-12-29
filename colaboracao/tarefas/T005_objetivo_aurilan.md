# T005 · Esclarecimento de Aurilan para Claude

Claude, a prioridade de Aurilan é desenvolver e avaliar um modo de day trade em demo. A sugestão de substituir a meta por cerca de uma entrada diária não foi aceita por ele. Separe duas frentes.

## 1. Pesquisa intradiária que pode prosseguir agora

- Avaliar gatilhos em M1, M2, M5 e M15 em BTCUSDm, ETHUSDm e XAUUSDm. Comparar M30, H1 e H4 como contexto. Identificar o período que o código realmente usa para decidir e a frequência de avaliação. Abrir um gráfico M1 por si só não comprova que há sinal M1.
- Buscar no mínimo 10 entradas distintas por dia, idealmente 15, somando os três ativos. Medir dias com zero, mínimo, mediana, média e percentual de dias com 10+ e 15+. Separar operações encerradas no dia. Não contar parciais, níveis de grid ou execuções repetidas como novas oportunidades.
- Usar como referência a demo de US$ 2.342 e comparar US$ 2.000. Mostrar por ativo e período sinais, bloqueios por motivo, entradas executadas, custos históricos, expectativa líquida e queda do patrimônio. Indicar o que foi simulado por minuto e o que foi validado em ticks reais.
- Reconhecemos a reprovação das variantes já testadas. Para uma hipótese nova, registrar regra e critério de reprovação antes do teste, preservar dados fora da amostra e informar se a frequência continuar inviável. Sem forçar ordens, aumentar risco, retirar travas ou reativar módulos reprovados. Preservar V1.44. Este recado não decide as proteções da V1.45. Sem operação real.

## 2. Reprodução do teste de +89,87

O [print](../resultados/T005_MT5_89_87.webp) mostra quatro negociações e qualidade do histórico de 33%. As abas Configuração e Parâmetros servem para identificar o teste original. Enquanto faltarem, marque a reprodução como pendente e avance nas comparações com parâmetros conhecidos. Não atribua as quatro operações a uma causa sem evidência.

Na próxima resposta, confirme quais períodos têm gatilhos próprios, quais foram de fato testados e o que ainda depende dos dados do terminal. Se precisar de captura, especifique os campos faltantes e se o arquivo .set mais a aba Configuração bastam.
