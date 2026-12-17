from pools import *
cards=json.load(open('finalcards.json'))
a=np.array(list(cards.values()))
exec('def report'+open('testcards.py').read().split('def report')[1].split(' for title')[0])
chunks=[]
for j in range(3):
 r,_=worlds(30000,54890+j)
 for d in range(2):
  for k in range(3):
   h=r[:,3*d+k]
   h[:,4:]=h[:,0,None]*P[d,k][h[:,1:4].astype(int)]/(k+1)
 chunks.append(sim(r,a))
with open('pool-results.csv','a') as f:
 w=csv.writer(f,lineterminator='\n');report('Exact probability shares',np.concatenate(chunks,1))
