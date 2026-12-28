#!/bin/bash
# Compila e executa todos os cenarios em paralelo. Relatorio em tests/resultados.txt
cd "$(dirname "$0")"; export B=${B:-/tmp/ssg_build}; ./build.sh || exit 2
export PRESETS="$PWD/../Presets"; rm -f $B/rep_*
names=${*:-$($B/sim $B/ea.so tests $B/sb_l /dev/null list | sed -n 's/^#//p')}
echo $names | tr ' ' '\n' | xargs -P $(nproc) -I{} sh -c '$B/sim $B/ea.so tests $B/sb_{} $B/rep_{} {} > $B/out_{} 2>&1; c=$?; [ $c -le 1 ] || echo "FALHOU {}: processo terminou com codigo $c" >> $B/rep_{}'
for n in $names; do grep -v '^TOTAL\|^$' $B/rep_$n; done > $B/all.txt
p=$(grep -c '^PASSOU' $B/all.txt); f=$(grep -c '^FALHOU' $B/all.txt); echo "TOTAL: $p passaram, $f falharam" >> $B/all.txt
[ $# -gt 0 ] || cp $B/all.txt resultados.txt; grep 'FALHOU\|TOTAL' $B/all.txt; [ "$f" = 0 ]
