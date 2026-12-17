import json,csv
from pathlib import Path

def rows(file):return list(csv.DictReader(open(''+file+'.csv')))
strategies=['Two days refined','Split markets','Flexible split refined','wps refined','Original']
data=[[[r[0],r[2],*r[5:8],r[3],r[4]] for r in day] for day in json.load(open('data.json'))]
stakes=[{d:{r['Team']:list(map(int,[r['Win'],r['Place'],r['Show']])) for r in rows('allocations') if r['Strategy']==s and r['Day']==d} for d in ['Miller','Soffer']} for s in strategies]
stats=[{r['Scenario']:[float(r[k]) for k in ['Profit %','Average net','Median net','Lose $100 %','Lose $50 or more %']] for r in rows('pool-results') if r['Strategy']==s} for s in strategies]
for s in stakes:assert sum(sum(x) for d in s.values() for x in d.values())==100
summary,low,model=[json.loads(Path(f+'.json').read_text()) for f in ('field-summary','low-scores','teams')]
del model['adjustments']
art=Path('guide.tpl').read_text()
holes=json.loads(Path("holes.json").read_text())
Path('dist/index.html').write_text(art.replace('VISUALS_HERE',Path('type.css').read_text()+Path('visuals.css').read_text()).replace('RANKINGS_HERE',Path('rankings.js').read_text()).replace('DATAHERE',json.dumps([data,stakes,stats,summary,low,model,holes],separators=(',',':'))))
