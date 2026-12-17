from pools import *
valid,_=worlds(50000,101)
cards=json.load(open('cards.json'))
def grid(day,n,markets):
 for m in markets:
  for k in range(1,min(n,24)+1):
   x=np.zeros((6,24),int)
   order=P[day,m].argsort()[::-1]
   x[day*3+m,order[:k]]=n//k
   x[day*3+m,order[:n%k]]+=1
   yield x.ravel()
def check(name,a):
 a=np.unique(a,axis=0)
 r,_=worlds(8000,109)
 a=a[score(r,a).argsort()[-35:]]
 s=score(valid,a);b=a[s.argmax()];print(name,s.max(),desc(b),flush=True)
 cards[name]=b.tolist()
check('Single market',[x for d in range(2) for x in grid(d,20,range(3))])
check('Split markets',[x+y for d in range(2) for n in range(1,20) for x in grid(d,n,[1]) for y in grid(d,20-n,[2])])
check('Two days',[x+y for x in grid(0,10,range(3)) for y in grid(1,10,range(3))])
check('Flexible split',[x+y for n in range(1,20) for x in grid(0,n,[2]) for y in grid(1,20-n,[2])])
json.dump(cards,open('selected.json','w'))
