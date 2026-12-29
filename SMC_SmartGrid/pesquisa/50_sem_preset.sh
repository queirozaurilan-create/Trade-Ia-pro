#!/bin/bash
# T005: tres graficos SEM preset (inputs de fabrica). Uso: nome saldo spread_real(0|1) de ate [extras]. $B/t5/padrao_*.set so muda o InpMagicNumber; $B/simr e $B/ear.so sao o build de tests/build.sh
F=$4; T=$5; n=$1; b=$2; re=$3; shift 5; X=$B/exr
$B/simr $B/ear.so conta $B/x/R$n $b from=$F to=$T swap=0.02 slip=0.0001 real=$re InpEnableNewsFilter=false $* BTCUSDm:$X/BTCUSDm_m.csv:$B/t5/padrao_260100.set:0.012 ETHUSDm:$X/ETHUSDm_m.csv:$B/t5/padrao_260200.set:0.045 XAUUSDm:$X/XAUUSDm_m.csv:$B/t5/padrao_260300.set:0.007 > $B/x/R$n.txt 2>&1
