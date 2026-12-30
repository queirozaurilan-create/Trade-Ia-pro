#!/bin/bash
# Compila o EA e o simulador. Uso: B=/pasta ./build.sh
set -e
cd "$(dirname "$0")"; B=${B:-/tmp/ssg_build}; mkdir -p $B; rm -f $B/ea.so
python3 translate.py ../MQL5 $B
g++ -std=c++17 -O2 -w -DSSG_TESTE -shared -fPIC -fno-gnu-unique -Wl,-Bsymbolic -I. -I$B ea_module.cpp -o $B/ea.so & ea=$!
[ $B/host.o -nt host.cpp ] || g++ -std=c++17 -O2 -w -c -I. host.cpp -o $B/host.o
g++ -std=c++17 -O2 -w -c -I. sim.cpp -o $B/sim.o
wait $ea   # se o EA nao compilar, para aqui: nunca testar o binario antigo
g++ -rdynamic $B/host.o $B/sim.o -o $B/sim -ldl
