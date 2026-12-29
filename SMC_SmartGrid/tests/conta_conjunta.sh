#!/bin/bash
# Todos os graficos na mesma conta, com as travas do robo (auditoria T001, item 1). Uso: conta_conjunta.sh SALDO DE ATE COM_DAYTRADE(0|1) [Input=valor ...]
# Precisa de $B/exc/{BTCUSDm,ETHUSDm,XAUUSDm}.csv (t,o,h,l,c,ticks por minuto, de pesquisa/12_ticks_exness.py) e do build em tests/build.sh. Swap de 0,02% ao dia e spread de hoje; slip=0.0001 liga o deslize e real=1 usa o spread da 7a coluna do CSV.
cd "$(dirname "$0")/.."; b=$1; f=$2; t=$3; dt=$4; shift 4; X=$B/exc; P=Presets
g(){ echo "$1:$X/$1.csv:$P/$2.set:$3"; }
V="$(g BTCUSDm BTC_Pontuacao_H4 0.012) $(g BTCUSDm BTC_Impulso_H1 0.012) $(g ETHUSDm ETH_Pontuacao_H4 0.045) $(g ETHUSDm ETH_Impulso_H1 0.045) $(g XAUUSDm XAU_Pontuacao_H4 0.007)"
[ "$dt" = 1 ] && V="$V $(g BTCUSDm BTC_DayTrade_M5 0.012)"
# o limite de lote dos presets e retirado para nao distorcer contas grandes
"$B/sim" "$B/ea.so" conta "$B/conta_$$" "$b" from="$f" to="$t" swap=0.02 InpEnableNewsFilter=false InpMaximumLot=100000 InpMaxTotalLots=100000 "$@" $V
