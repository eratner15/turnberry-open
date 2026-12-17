from pools import *
cards=json.load(open('finalcards.json'))
a=np.array(list(cards.values()))
with open('allocations.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Strategy','Day','Team','Win','Place','Show','Total'])
 for label,x in zip(cards,a):
  for d,day in enumerate(['Miller','Soffer']):
   for i,z in enumerate(x.reshape(2,3,24)[d].T*5):
    if z.sum():w.writerow([label,day,ids[i],*z,z.sum()])
with open('pool-results.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Scenario','Strategy','Weekends','Profit %','Average net','Median net','Lose $100 %','Lose $50 or more %','10th percentile net','90th percentile net'])
 def report(label,ret):
  for name,x in zip(cards,ret):
   y=np.round(x,2)-100
   w.writerow([label,name,len(y),round(100*(y>0).mean(),3),round(y.mean().item(),2),round(float(np.median(y)),2),round((y==-100).mean()*100,3),round((y<=-50).mean()*100,3),*np.quantile(y,[.1,.9]).round(2)])
 for title,size,shock in [('Base',1,0),('Small pools',.4,0),('Large pools',2,0),('Unverified indexes worse by 3',1,3),('Unverified indexes better by 3',1,-3)]:
  chunks=[];styles=[];lo=[];hi=[]
  for j in range(10 if title=='Base' else 3):
   r,s=worlds(30000,54890+j,size,shock)
   chunks.append(sim(r,a));styles.append(s)
   if title=='Base':
    lo.append(sim(r,a,0));hi.append(sim(r,a,.2))
  ret=np.concatenate(chunks,1);report(title,ret)
  if title=='Base':
   for i,l in enumerate(['Diffuse','Proportional','Favorite heavy']):report(l,ret[:,np.concatenate(styles)==i])
   report('Zero take',np.concatenate(lo,1));report('20% take',np.concatenate(hi,1))
