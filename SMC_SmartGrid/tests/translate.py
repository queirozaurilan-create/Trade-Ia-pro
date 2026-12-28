#!/usr/bin/env python3
"""Converte os fontes MQL5 do EA em C++ para execucao no simulador de testes.

A conversao e puramente sintatica (arrays dinamicos, literais de cor/data,
inputs); a logica compilada e exatamente a do EA.
"""
import re, sys, pathlib

TYPES = r'(?:[A-Za-z_][A-Za-z_0-9]*)'

def conv(text, inputs, enums):
    out = []
    for line in text.split('\n'):
        s = line.strip()
        if s.startswith('#property') or s.startswith('input group'):
            out.append(''); continue
        m = re.match(r'\s*input\s+(\w+)\s+(\w+)\s*=\s*(.*?);(.*)$', line)
        if m:
            t, n, v, rest = m.groups()
            inputs.append((t, n))
            line = f'INPUT_CONST {t} {n} = {v};{rest}'
        line = re.sub(r'#include <SMC_SmartGrid/(\w+\.mqh)>', r'#include "\1"', line)
        line = re.sub(r"C'(\d+),(\d+),(\d+)'", r'RGBC(\1,\2,\3)', line)
        line = re.sub(r"D'([^']*)'", r'StringToTime("\1")', line)
        # parametros array por referencia
        line = re.sub(rf'\b(const\s+)?({TYPES})\s*&\s*(\w+)\[\]', lambda m: f'{m.group(1) or ""}MArr<{m.group(2)}> &{m.group(3)}', line)
        # declaracao de arrays dinamicos
        line = re.sub(rf'^(\s*)({TYPES})(\s+)(\w+)\[\]\s*;', r'\1MArr<\2>\3\4;', line)
        if not s.startswith('#include') and 'StringToTime("' not in line:
            line = re.sub(r'"(?:[^"\\]|\\.)*"', lambda m: f'MString({m.group(0)})', line)
        out.append(line)
    text = '\n'.join(out)
    for m in re.finditer(r'enum\s+(ENUM_SSG_\w+)\s*\{(.*?)\}', text, re.S):
        items = [re.sub(r'//.*', '', x).split('=')[0].strip() for x in re.sub(r'//[^\n]*', '', m.group(2)).split(',')]
        enums.append((m.group(1), [i for i in items if i]))
    text = re.sub(r'\benum\s+(ENUM_SSG_\w+)', r'enum \1 : int', text)
    return text

def main(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    inputs, enums = [], []
    files = sorted((src/'Include/SMC_SmartGrid').glob('*.mqh')) + [src/'Experts/SMC_SmartGrid/SMC_SmartGrid_Sniper.mq5']
    for f in files:
        t = f.read_text(encoding='utf-8-sig')
        t = conv(t, inputs, enums)
        name = f.name if f.suffix == '.mqh' else 'ea.inc'
        (dst/name).write_text(f'#line 1 "{f.name}"\n' + t, encoding='utf-8')
    fwd = ['#pragma once'] + [f'enum {e} : int; MString EnumToString({e} v);' for e, _ in enums]
    (dst/'gen_fwd.h').write_text('\n'.join(fwd) + '\n')
    g = []
    for e, items in enums:
        g.append(f'MString EnumToString({e} v) {{ switch((int)v) {{')
        seen = set()
        for i in items:
            if i in seen: continue
            seen.add(i); g.append(f'  case (int){i}: return MString("{i}");')
        g.append('} return MString("?"); }')
    g.append('extern "C" bool ea_set_input(const char* n,const char* v) {')
    for t, n in inputs:
        if t == 'string': e = f'{n}=MString(v);'
        elif t == 'bool': e = f'{n}=(!strcmp(v,"true")||!strcmp(v,"1"));'
        elif t in ('double',): e = f'{n}=atof(v);'
        else: e = f'{n}=({t})atoll(v);'
        g.append(f'  if(!strcmp(n,"{n}")) {{ {e} return true; }}')
    g.append('  return false; }')
    (dst/'gen_tail.inc').write_text('\n'.join(g) + '\n', encoding='utf-8')
    (dst/'inputs.txt').write_text('\n'.join(f'{t} {n}' for t, n in inputs) + '\n')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
