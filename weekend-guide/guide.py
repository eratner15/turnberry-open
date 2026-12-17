import json,csv,random,math
from pathlib import Path
random.seed(12)
def rows(file):return list(csv.DictReader(open(''+file+'.csv')))
strategies=['Two days refined','Split markets','Flexible split refined','wps refined','Original']
data=[[[r[0],r[2],*r[5:8]] for r in day] for day in json.load(open('data.json'))]
stakes=[{d:{r['Team']:list(map(int,[r['Win'],r['Place'],r['Show']])) for r in rows('allocations') if r['Strategy']==s and r['Day']==d} for d in ['Miller','Soffer']} for s in strategies]
stats=[{r['Scenario']:[float(r[k]) for k in ['Profit %','Average net','Median net','Lose $100 %','Lose $50 or more %']] for r in rows('pool-results') if r['Strategy']==s} for s in strategies]
for s in stakes:assert sum(sum(x) for d in s.values() for x in d.values())==100
def palm(x,y,h,lean):
 a=f'<g transform="translate({x} {y}) scale({h/200})" fill="currentColor"><path d="M-6 0 Q-6 -120 {lean} -200 Q3 -120 6 0Z"/><g transform="translate({lean} -198)">'
 for k in [-1,1]:
  for i in range(5):
   angle=i*29-63+random.randrange(-9,9)
   a+=f'<g transform="scale({k} 1) rotate({angle}) scale({random.uniform(.55,1):.2f})"><path d="M0 0Q48 -37 88 25Q50 -17 0 3"/>'
   for u in range(3,88,4):
    v=u/88;z=-56*v*(1-v)+25*v*v
    a+=f'<path d="M{u} {z:.1f}l{6+v*6:.1f} {math.sin(v*3)*14+4:.1f} -8 -9Z"/>'
   a+='</g>'
 return a+'</g></g>'
city=''
for x in range(480,1450,32):
 h=random.randint(16,85)
 city+=f'<rect x="{x}" y="{290-h}" width="29" height="{h}" fill="#81aaa0"/><rect x="{x}" y="{290-h}" width="8" height="{h}" fill="#bfd0b0"/>'
for x in range(400,1470,13):
 city+=f'<circle cx="{x}" cy="288" r="{random.randrange(8,25)}" fill="#497d68"/>'
city+='<g color="#376957">'+''.join(palm(x,297,random.randrange(40,87),random.randrange(-30,30)) for x in [611,645,755,812,850,1175,1218,1285,1350])+'</g>'
ripples=''.join(f'<rect x="{random.randrange(540,1430)}" y="{random.randrange(307,458)}" width="{random.randrange(10,110)}" height="1.6" fill="#e2edbc" opacity=".42"/>' for i in range(90))
art=Path('guide.tpl').read_text().replace('CITY',city).replace('RIPPLES',ripples).replace('PALMS',palm(1420,381,344,-41)+palm(1320,351,225,19)+palm(718,320,125,-20))
Path('dist/index.html').write_text(art.replace('DATAHERE',json.dumps([data,stakes,stats],separators=(',',':'))))
