# Converte os .zip de velas de 1 minuto (data.binance.vision) em $B/data/z/<SERIE>/ para o CSV do simulador. Ouro: remove fim de semana e pausa diaria.
import zipfile,glob,sys,csv,io,datetime as dt,os
from multiprocessing import Pool
B=os.environ['B']+'/data/'
def ny_dst(d):
    y=d.year; a=dt.datetime(y,3,8); a+=dt.timedelta((6-a.weekday())%7); b=dt.datetime(y,11,1); b+=dt.timedelta((6-b.weekday())%7); return a<=d<b
def run(n):
    out=[];gap=0
    for z in sorted(glob.glob(B+f'z/{n}/*.zip')):
        with zipfile.ZipFile(z) as Z:
            for r in csv.reader(io.TextIOWrapper(Z.open(Z.namelist()[0]))):
                if not r[0].isdigit(): continue
                t=int(r[0]); t=t//1000000 if t>10**14 else t//1000
                if float(r[5])==0: continue
                if n!='BTCUSDT':
                    d=dt.datetime.utcfromtimestamp(t); e=21 if ny_dst(d) else 22; w=d.weekday(); h=d.hour
                    if w==5 or (w==4 and h>=e) or (w==6 and h<=e) or h==e: continue
                out.append((t,r[1],r[2],r[3],r[4],int(r[8])))
    with open(B+n+'.csv','w') as f:
        for r in out: f.write('%d,%s,%s,%s,%s,%d\n'%r)
    return n,len(out),out[0][:5],out[-1][:5]
print(*Pool(3).map(run,['BTCUSDT','PAXGUSDT','XAUF']),sep='\n')
