import ctypes as ct, csv, json,numpy as np
from pathlib import Path
from inputs import ids,mu,diff,adjustments
P=np.array([[[next(r for r in day if r[0]==i)[5+k] for i in ids] for k in range(3)] for day in json.load(open('data.json'))])
def worlds(n,seed,size=1,shock=0):
 g=np.random.default_rng(seed)
 z=g.normal(0,1.2,(n,24)); err=g.normal(0,3,(n,24))
 if shock not in (-3,0,3): raise ValueError("Expected a precomputed index scenario")
 offset=adjustments[:,{0:0,3:1,-3:2}[shock]]
 style=g.integers(3,size=n)
 power=np.array([.45,1,1.45])[style,None]
 pop=g.normal(0,.35,z.shape)
 result=np.zeros((n,6,7),np.float32)
 for d in range(2):
  scores=np.rint(mu[d]+offset[d]+z+diff[d]*err+g.normal(0,[1.8,2.25][d],z.shape))
  top=(scores+g.random(z.shape)).argsort(1)[:,:3]
  if d==0: news=np.zeros_like(pop)
  buzz=pop+news+g.normal(0,.2,z.shape)
  scale=g.uniform(.6,1.4,n)*size
  for k,units in enumerate([300,180,120]):
   prob=P[d,k]**power*np.exp(buzz+g.normal(0,.18,z.shape))
   prob=.9*prob/prob.sum(1,keepdims=True)+.1/24
   money=g.multinomial(np.rint(scale*units).astype(int),prob)
   h=result[:,3*d+k]
   h[:,0]=money.sum(1);h[:,1:4]=top;h[:,4:]=np.take_along_axis(money,top,axis=1)
  news=np.clip((scores.mean(1,keepdims=True)-scores)*.12,-.8,.8)
 return result,style
lib=ct.CDLL('./payout.so')
def sim(r,cards,take=.15):
 a=np.ascontiguousarray(cards,dtype=np.int32).reshape(-1,144)
 assert (a.sum(1)==20).all() and a.min()>=0
 out=np.empty((len(a),len(r)),np.float32)
 lib.calc(len(r),len(a),ct.c_void_p(r.ctypes.data),ct.c_void_p(a.ctypes.data),ct.c_void_p(out.ctypes.data),ct.c_float(1-take))
 return out
def score(r,a):
 return np.concatenate([(sim(r,a[i:i+80])>100.0001).mean(1) for i in range(0,len(a),80)])
old=np.zeros((6,24),int)
for d in range(2):
 for k,num in enumerate([2,3,5]):
  old[3*d+k,P[d,0].argsort()[-num:]]=1
old=old.flatten()
g=np.random.default_rng(822)
def search(r,mode):
 elite=[old]
 hist=[]
 for gen in range(26):
  pool=list(elite)
  for t in range(350):
   if gen==0 or t<25:
    x=np.zeros(144,int)
    for d,num in enumerate([10,10]):
     k=g.integers(3)
     w=P[d].flatten()**g.uniform(.1,3)
     if g.random()<.75:w=w*np.repeat(np.arange(3)==k,24)
     x[d*72:d*72+72]=g.multinomial(num,w/w.sum())
   else:
    x=elite[g.integers(len(elite))].copy()
    for _ in range(g.choice([1,1,1,2,3,6])):
     i=g.choice(x.nonzero()[0]);j=g.integers(144)
     if mode!='free':j=i//72*72+j%72
     if g.random()<.45:j=j//24*24+g.choice(P.reshape(6,24)[j//24].argsort()[-8:])
     amt=g.integers(1,x[i]+1);x[i]-=amt;x[j]+=amt
   if mode=='wps' and not x.reshape(6,24).sum(1).all():continue
   pool.append(x)
  a=np.unique(pool,axis=0)
  s=score(r,a);elite=a[s.argsort()[-25:]]
  hist.extend(elite[-4:])
  if gen%5==0:print(mode,gen,s.max(),flush=True)
 return np.unique(hist,axis=0)
def desc(a):
 return [[ids[i]+' $'+str(int(x*5)) for i,x in enumerate(row) if x] for row in a.reshape(6,24)]
if __name__=='__main__':
 train,_=worlds(12000,100)
 valid,_=worlds(50000,101)
 cards={'Original':old.tolist()}
 for mode in ['free','equal','wps']:
  a=search(train,mode);s=score(valid,a);best=a[s.argmax()]
  print(mode,s.max(),desc(best),flush=True)
  cards[mode]=best.tolist()
  json.dump(cards,open('cards.json','w'))
