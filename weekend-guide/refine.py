from pools import *
cards=json.load(open('selected.json'))
r,_=worlds(24000,943)
v,_=worlds(50000,101)
for name in ['Split markets','Two days','wps','Flexible split']:
 x=np.array(cards[name]);history=[x]
 for step in range(7):
  a=[x]
  for i in x.nonzero()[0]:
   for j in range(144):
    if name in ['Two days','wps'] and i//72!=j//72:continue
    if name=='wps' and x.reshape(6,24)[i//24].sum()==1 and i//24!=j//24:continue
    if j==i:continue
    y=x.copy();y[i]-=1;y[j]+=1;a.append(y)
  a=np.array(a);s=score(r,a);history.extend(a[s.argsort()[-5:]])
  if s.max()==s[0]:break
  x=a[s.argmax()]
 h=np.unique(history,axis=0);q=score(v,h);best=h[q.argmax()]
 print(name,q.max(),desc(best),flush=True)
 cards[name+' refined']=best.tolist()
 json.dump(cards,open('finalcards.json','w'))
