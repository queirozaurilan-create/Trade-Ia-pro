import sys; sys.path.insert(0,"pesquisa")
from lab import *; import pickle
R=pickle.load(open(os.environ['B']+'/r1.pkl','rb')); 
d=[dict(at=a,tf=t,s=k,e=e,n=tst(r[:,2])[0],m=tst(r[:,2])[1],t=tst(r[:,2])[2]) for a,t,k,e,r in R]; d=pd.DataFrame(d)
pd.set_option('display.width',250); 
for e in ('1R:2R','Trailing 3 ATR desde o inicio'):
    x=d[d.e==e]; x=x.assign(c=x.m.map('{:+.3f}'.format)+' t'+x.t.map('{:+.1f}'.format)+' n'+x.n.astype(str)); print(e); print(x.pivot(index='s',columns=['at','tf'],values='c').to_string())
print('\nsaidas: media de t e m'); print(d.groupby(['e','tf'])[['m','t']].mean().unstack().round(3).to_string())
print(d.sort_values('t',ascending=False).head(25).to_string())
print('limiar Bonferroni t =',round(__import__('statistics').NormalDist().inv_cdf(1-.05/2/len(d)),2))
