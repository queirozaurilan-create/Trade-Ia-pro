#!/bin/bash
# Funil de recusas: roda o robo de verdade no simulador com as regras SMC (retorno a zona, tendencia/pullback, rompimento, reversao)
# em M1, M5 e M15 e conta por que cada vela nao virou ordem. So contagem: resultado financeiro nao e lido nem publicado.
# Uso: SIM=pasta_do_simulador DADOS=pasta_dos_precos OUT=saida pesquisa/92_funil_recusas.sh
cd "$(dirname "$0")/.."; export SIM DADOS OUT EXTRA DE=${DE:-2026.09.01} ATE=${ATE:-2026.12.01}; mkdir -p $OUT
um(){ a=$1; tf=$2; saldo=$3; case $tf in 1) c=5; r=1; p=M1;; 5) c=15; r=1; p=M5;; 15) c=30; r=5; p=M15;; esac; n=$OUT/${a}_M${tf}_$saldo; f=0.02; [ $a = XAU ] && f=0.001
  $SIM/sim $SIM/ea.so conta $n $saldo from=$DE to=$ATE swap=0.02 slip=0.0001 real=1 InpEnableNewsFilter=false InpPresetId=${a}_TESTE InpEntryTimeframe=$tf InpConfirmTimeframe=$c InpRefineTimeframe=$r InpEnableTrendFollowing=true InpEnableBreakout=true InpEnableScalping=true InpEnableReversal=true InpEnableSmartGrid=false InpRiskPercent=1 InpMaxTradesPerDay=100 InpMaxTradesPerSession=100 InpMaxDrawdownPercent=60 InpMaxWeeklyLossPercent=60 InpMaxDailyLossPercent=60 InpMaxConsecutiveLosses=1000 InpMaxOpenRiskPercent=3 InpLogLevel=2 $EXTRA ${a}USDm:$DADOS/${a}USDm_m.csv:Presets/Estudo/${a}_Scalping_M5.set:$f > $n.txt 2>&1 || echo "erro em $n"; sed -i "s/ expR=[-0-9.]*//; s/ net=[-0-9.]*//" $n.txt; }
export -f um
for s in ${SALDOS:-300 10000}; do for a in BTC XAU; do for tf in 1 5 15; do echo $a $tf $s; done; done; done | xargs -P 4 -L1 bash -c 'um $0 $1 $2'
