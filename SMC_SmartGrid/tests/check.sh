#!/bin/bash
# Verificacao estatica: compila o EA inteiro com avisos rigorosos.
cd "$(dirname "$0")"; B=${B:-/tmp/ssg_build}; python3 translate.py ../MQL5 $B
g++ -std=c++17 -fsyntax-only -DSYNTAX_ONLY -DINPUT_CONST=const -I. -I$B -O2 -Wall -Wextra -Wconversion -Wshadow -Wno-reorder -Wno-unused-function ea_module.cpp 2>&1 | grep -E 'error|warning'
exit ${PIPESTATUS[0]}
