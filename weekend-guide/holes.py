"""Secondary scorecard experiment. All coefficients below are assumptions."""
import json
import numpy as np
from inputs import ids, mu

courses=json.load(open('courses.json'))
rng=np.random.default_rng(7041)
quota=np.array([7,6,5])
weights=quota/18
values=np.arange(-2,3)
results=[]
for day,c in enumerate(courses['cards']):
    par=np.array(c['pars'])
    assert par.sum()==70 and sorted(c['si'])==list(range(1,19))
    rows={}
    totals=[]
    for i,id in enumerate(ids):
        yards=np.array([c['tees'][k]['yards'] for k in courses['tees'][id]])
        # Longer holes and lower stroke indexes push mass toward higher scores.
        length=(yards-np.choose(par-3,[150,360,490]))/150
        tilt=length+(9.5-np.array(c['si']))*.018
        base=np.array([[0,.18,.75,.065,.005],[.004,.29,.65,.052,.004],
                       [.05,.51,.41,.028,.002]])[par-3]
        left,right=-5,5
        for _ in range(40):
            offset=(left+right)/2
            p=base*np.exp((tilt+offset)[:,:,None]*values)
            p/=p.sum(axis=2,keepdims=True)
            mix=np.einsum('i,ijk->jk',weights,p)
            mean=70+(mix@values).sum()
            if mean>mu[day,i]:right=offset
            else:left=offset
        assert abs(mean-mu[day,i])<1e-7
        rows[id]=np.stack([weights@yards,mix[:,:2].sum(1),mix[:,3:].sum(1),mix@values],axis=1).round(5).tolist()
        # Uniformly random legal drive assignments. Each row uses exactly 7/6/5.
        drives=np.tile(np.repeat(np.arange(3),quota),(50000,1))
        rng.permuted(drives,axis=1,out=drives)
        cdf=p.cumsum(2)[drives,np.arange(18),:4]
        scores=70-36+(rng.random((*drives.shape,1))>cdf).sum((1,2))
        assert abs(scores.mean()-mean)<.06
        totals.append(scores)
    wins=np.bincount((np.array(totals)+rng.random((24,50000))).argmin(0),minlength=24)
    results.append(dict(par=c['pars'],si=c['si'],rows=rows,win=dict(zip(ids,(wins/50000).tolist()))))
json.dump(results,open('holes.json','w'),separators=(',',':'))
