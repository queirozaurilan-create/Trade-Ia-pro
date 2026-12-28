import sys; sys.path.insert(0,'pesquisa')
from lab import *; from multiprocessing import Pool; import pickle
def f(z):
    at,arq,tf=z; a,b,X,atr=preparar(arq,'2021-01-01','2025-07-01',tf); out=[]
    for k,s in X.items():
        for e in SAIDAS: out.append((at,tf,k,e,simular(a,b['prox'],s,atr,CUSTO[at],SWAP,*map(float,SAIDAS[e]),FREQ[tf]*240)))
    return out
def main():
    J=[(a,q,t) for t in('M5','M30','H1','H4') for a,q in(('BTC','BTCUSDT'),('XAU','PAXGUSDT'))]
    for q in('BTCUSDT','PAXGUSDT'): m1(q,'2021','2022')
    with Pool(4) as p: R=sum(p.map(f,J,chunksize=1),[])
    pickle.dump(R,open(os.environ['B']+'/r1.pkl','wb')); print(len(R))
main()
