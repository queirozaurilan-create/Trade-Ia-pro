"""Das ordens enviadas (conta grande, so para o lote minimo nao esconder nada): custo (spread + folga de deslize) em % do risco e saldo necessario para arriscar 1% com 0,01 lote.
Uso: python3 94_custo_e_capital.py pasta"""
import sys, glob, csv, re, statistics as st
print(f"{'':14s}{'ordens':>8s}{'custo/risco':>12s}{'risco US$ de 0,01 lote':>26s}{'saldo p/ 1%':>28s}{'cabe em 300 a 1%':>18s}{'cabe em 200 a 1%':>18s}")
print(f"{'':14s}{'':>8s}{'mediana':>12s}{'25%   50%   75%':>26s}{'50%        75%':>28s}")
for f in sorted(glob.glob(sys.argv[1] + '/*_10000/Common/SSG/tester/*_decisoes.csv')):
    c, r = [], []
    for x in csv.reader(open(f, encoding='utf-8-sig', errors='replace'), delimiter=';'):
        if len(x) < 22 or x[-2] != 'OK': continue
        lot, ris = float(x[-4]), float(x[-3]); m = re.search(r'custo ([\d.,]+)/lote', x[-1])
        if lot <= 0 or ris <= 0 or not m: continue
        sp = float(x[16]) * (.01 if x[1].startswith('BTC') else .001 * 100)      # spread em US$ por lote
        c.append((float(m[1].replace(',', '.')) + sp) * lot / ris); r.append(ris / lot * .01)
    q = st.quantiles(r, n=4)
    print(f"{f.split('/')[-5]:14s}{len(r):8d}{100 * st.median(c):11.1f}%{q[0]:12.2f}{q[1]:7.2f}{q[2]:7.2f}{100 * q[1]:18.0f}{100 * q[2]:10.0f}{100 * sum(v <= 3 for v in r) / len(r):17.0f}%{100 * sum(v <= 2 for v in r) / len(r):17.0f}%")
