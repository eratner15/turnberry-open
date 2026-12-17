from inputs import *
import csv
rng=np.random.default_rng(121826)
variants=['Base','Unverified +3 index','Unverified -3 index','Balanced weights','Half tee effect','More noise','Rating only']
def simulate(v,n):
 out=np.zeros((2,24,5));hist=np.zeros((2,100));ties=np.zeros(2);repeat=0
 for _ in range(n//10000):
  z=rng.standard_normal((10000,24))*1.2
  # approximate marginal effect of an uncertain index using finite differences
  err=rng.normal(0,3,(10000,24))
  for d in range(2):
   m=mu[d]+adjustments[d,v]
   scores=np.rint(m+z+err*diff[d]+rng.normal(0,([1.8,2.25][d] if v!=5 else 2.7),z.shape))
   lo=scores.min(1);same=scores==lo[:,None];cnt=same.sum(1)
   hist[d]+=np.bincount(lo.astype(int),minlength=100)
   ties[d]+=(cnt>1).sum()
   out[d,:,0]+=same.sum(0);out[d,:,1]+=(same&(cnt[:,None]==1)).sum(0)
   order=(scores+rng.random(z.shape)).argsort(1)[:,:3]
   if d==0: first=order[:,0]
   else: repeat+=(first==order[:,0]).sum()
   for k in range(3):out[d,:,2+k]+=np.bincount(order[:,:k+1].ravel(),minlength=24)
 out/=n
 assert np.allclose(out[:,:,2:].sum(1),[1,2,3])
 if v==0:
  with open('low-scores.json','w') as f:
   json.dump([dict(tie=ties[d]/n,median=int(np.searchsorted(hist[d].cumsum()/n,.5)),prob={int(i):x/n for i,x in enumerate(hist[d]) if x}) for d in range(2)],f,indent=2)
  print('repeat',repeat/n)
  for d in range(2):print('ties',ties[d]/n,'low',np.searchsorted(hist[d].cumsum()/n,[.1,.5,.9]),'mean',mu[d].mean())
 return out
s=np.array([simulate(i,1000000 if i==0 else 200000) for i in range(len(variants))])
data=[]
with open('forecasts.csv','w') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['Course','ID','Label','Mean gross','Low incl ties','Solo low','Win','Place','Show','Fair W','Fair P','Fair S','Stress W min','Stress P min','Stress S min']+[v+' win' for v in variants[1:]])
 for d in range(2):
  rows=[]
  for i in np.argsort(-s[0,d,:,2]):
   team={'hole':ids[i]};names=''
   a=s[0,d,i];floor=s[:,d,i,2:].min(0)
   row=[team['hole'],names,round(mu[d,i],2),*a,*floor]
   rows.append(row)
   writer.writerow([['Miller','Soffer'][d],*row[:8],*np.round(1/a[2:],3),*floor,*s[1:,d,i,2]])
   if len(rows)<=8:print(row[0],row[2],np.round(a*100,2),np.round(1.10/floor,2))
  data.append(rows)
json.dump(data,open('data.json','w'))
open('board.html','w').write(open('template.html').read().replace('DATA_HERE',json.dumps(data)))
