const [field,stakes,stats,summary,low,model,holes]=DATAHERE
const flags=summary.flags
let selected='3B',sortBy=2,changes={},draftTeam='3B',outcome=null
const options=id=>model.ids.map(x=>'<option '+(x===id?'selected':'')+'>'+x+'</option>').join('')
const stamp=id=>flags[id]==='unverified'?'*':flags[id]?'†':''
const signed=v=>(v>0?'+':'')+v
const teamPicks=()=>field[day].map(([id,avg,...a])=>({id,avg,p:a.slice(0,3)}))
function chart(){
 const {median:m,tie,prob}=low[day]
 const bins=Array.from({length:7},(_,i)=>Object.entries(prob).reduce((acc,[k,v])=>acc+(Math.max(-3,Math.min(3,+k-m))===i-3?v:0),0))
 return '<div class="dark"><div class="teamhead"><div class="tag">Median low score<br>'+days[day]+' · Par 70</div><div class="big">'+m+'</div></div><div class="hist">'+bins.map((v,i)=>'<div class="'+(i===3?'peak':'')+'">'+pct(v*100)+'<i style="height:'+Math.max(2,v*220)+'px"></i><b>'+(i===0?'≤':'')+(i+m-3)+(i===6?'+':'')+'</b></div>').join('')+'</div><p class="chartnote">Two or more teams tie for first in <b>'+pct(100*tie)+'</b> of simulations.</p></div>'
}
function detail(){
 const [id,avg,w,p,s,lowTie,solo]=field[day].find(a=>a[0]===selected)
 const tee=summary.teeEffect[day][model.ids.indexOf(id)]
 return '<div class="box" id="teamdetail"><div class="teamhead"><label for="pick" class="tag">Team breakdown</label><select aria-label="Select team" id="pick">'+options(id)+'</select></div><p class="note">Team '+id+' posts the low score <b>'+pct(100*lowTie)+'</b> of the time, including ties. It wins outright in <b>'+pct(100*solo)+'</b>.</p><p class="note">'+(tee===0?'All three players start from blue.':'Assigned tees '+(tee>0?'cost ':'save ')+'an estimated <b>'+Math.abs(tee).toFixed(2)+' strokes</b> versus all blue.')+'</p><hr style="border:0;border-top:1px solid #d6e1d9;margin:17px 0"><div class="tag">Break-even return per $1</div><div class="prices">'+[w,p,s].map((v,i)=>'<div>'+['Win','Place','Show'][i]+'<b>'+cash(1/v)+'</b></div>').join('')+'</div><p class="note">Includes your stake. Compare with the average payout when the ticket cashes. Pool prices can change.</p>'+(flags[id]?'<div class="minor">'+(flags[id]==='estimated'?'One index is estimated.':'One player match is uncertain.')+'</div>':'')+'</div>'
}
function ranking(){
 const rows=field[day].slice().sort((a,b)=>sortBy===1?a[1]-b[1]:b[sortBy]-a[sortBy])
 return '<div class="scoregrid"><div class="box rankbox"><table aria-label="Team probabilities"><thead><tr>'+['Team','Avg','Win','Place','Show'].map((n,k)=>k?'<th '+(sortBy===k?'aria-sort="'+(k===1?'ascending':'descending')+'"':'')+'><button data-sort="'+k+'">'+n+(sortBy===k?' ▾':'')+'</button></th>':'<th>Team</th>').join('')+'</tr></thead><tbody>'+rows.map(([id,avg,...a],j)=>'<tr class="'+(id===selected?'picked':'')+'"><td><button data-team="'+id+'" aria-pressed="'+(id===selected)+'"><span>'+(j+1)+'</span>'+id+stamp(id)+'</button></td><td>'+avg.toFixed(1)+'</td>'+a.slice(0,3).map(x=>'<td>'+pct(x*100)+'<div class="mini"><i style="width:'+x*100/.35+'%"></i></div></td>').join('')+'</tr>').join('')+'</tbody></table><p class="note legend">* Uncertain identity &nbsp; † Estimated index · Bars share a 35% scale. Average scores are gross strokes.</p></div><aside class="cards">'+chart()+detail()+'</aside></div>'
}
function simulateRound(d,adjust,n=50000){
 const base=model.ids.map((id,i)=>model.mu[d][i]+(adjust[id]||0)),counts=base.map(()=>[0,0,0])
 const sigma=model.diff[d].map(x=>Math.hypot(1.2,3*x,d?2.25:1.8))
 const values=new Float64Array(24)
 for(let k=0;k<n;k++){
  let a=-1,b=-1,c=-1
  for(let i=0;i<24;i++){
   const z=Math.sqrt(-2*Math.log(1-Math.random()))*Math.cos(2*Math.PI*Math.random())
   const x=values[i]=Math.round(base[i]+sigma[i]*z)+Math.random()
   if(a<0||x<values[a]){c=b;b=a;a=i}else if(b<0||x<values[b]){c=b;b=i}else if(c<0||x<values[c])c=i
  }
  counts[a][0]++;counts[b][1]++;counts[c][2]++
 }
 return model.ids.map((id,i)=>({id,avg:base[i],p:counts[i].map((_,k)=>sum(counts[i].slice(0,k+1))/n)})).sort((a,b)=>b.p[0]-a.p[0])
}
function scenario(){
 const rows=outcome||teamPicks()
 const rank=rows.findIndex(r=>r.id===draftTeam)
 const result=outcome?'<strong>Team '+draftTeam+' · #'+(rank+1)+' of 24 · '+pct(rows[rank].p[0]*100)+' win</strong><br>':''
 return '<p class="sub">Adjust expected strokes for any team. A negative number improves its score. Changes stay in this tab and apply only to this simulation.</p><div class="box"><div class="controls"><label>Team<select id="adjustTeam">'+options(draftTeam)+'</select></label><label>Strokes<select id="adjustVal">'+Array.from({length:25},(_,i)=>i/2-6).map(v=>'<option value="'+v+'" '+(v===(changes[draftTeam]||0)?'selected':'')+'>'+signed(v)+'</option>').join('')+'</select></label><button id="run" class="run">Simulate 50,000 rounds</button><button id="reset">Reset</button></div><div id="summary" class="note"></div><div id="localResults" aria-live="polite"><div class="simnote">'+result+(outcome?'Your simulation · '+days[day]+' · Change in win probability shown in percentage points.':'Published baseline · Choose a team and adjustment, then run the simulation.')+'</div><table><thead><tr><th>Team</th><th>Avg</th><th>Win</th><th>Place</th><th>Show</th></tr></thead><tbody>'+rows.map(({id,avg,p})=>'<tr><td>'+id+stamp(id)+'</td><td>'+avg.toFixed(1)+'</td>'+p.map((x,i)=>'<td>'+pct(x*100)+(i===0&&outcome?'<div class="betline">'+signed(+((x-field[day].find(r=>r[0]===id)[2])*100).toFixed(1))+' pp</div>':'')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><p class="note">Small changes can reflect simulation noise. Published tickets, pool estimates and shared links always use the original field.</p></div>'
}
function wire(){
 document.querySelectorAll('[data-sort]').forEach(el=>el.onclick=()=>{sortBy=+el.dataset.sort;draw()})
 function showDetail(){
  const sheet=$('sheet'),panel=$('teamdetail')
  sheet.append(panel)
  sheet.onclose=()=>{
   document.querySelector('.rankbox + .cards').append(sheet.querySelector('#teamdetail'))
   document.querySelector('[data-team="'+selected+'"]')?.focus({preventScroll:true})
  }
  $('dismiss').onclick=()=>sheet.close()
  sheet.onclick=e=>{if(e.target===sheet)sheet.close()}
  sheet.showModal()
 }
 document.querySelectorAll('[data-team]').forEach(el=>{
  el.closest('tr').onclick=()=>{
   selected=el.dataset.team
   draw()
   if(innerWidth<=900)showDetail()
   else if($('teamdetail').getBoundingClientRect().bottom>innerHeight)$('teamdetail').scrollIntoView({block:'center'})
  }
 })
 if(view===1||view===4)$('pick').onchange=e=>{
  selected=e.target.value
  const sheet=$('sheet')
  if(sheet.open){
   sheet.querySelector('#teamdetail').remove()
   draw()
   sheet.append($('teamdetail'))
   $('pick').focus()
  }else draw()
 }
 if(view===3){
  function status(){$('summary').textContent=Object.entries(changes).map(([id,v])=>id+' '+signed(v)).join('   •   ')||'No adjustments'}
  status()
  $('adjustTeam').onchange=e=>{draftTeam=e.target.value;if(outcome)draw();else $('adjustVal').value=changes[draftTeam]||0}
  $('adjustVal').onchange=e=>{outcome=null;let x=+e.target.value;if(x)changes[draftTeam]=x;else delete changes[draftTeam];status();$('localResults').innerHTML='<p>Run again to see the updated chances.</p>'}
  $('run').onclick=()=>{
   outcome=simulateRound(day,changes)
   draw()
   if(innerWidth<=900)$('run').scrollIntoView({block:'start'})
  }
  $('reset').onclick=()=>{changes={};outcome=null;draw()}
 }
}

const photos=[
  [
    "https://marriott.scene7.com/is/image/marriotts7prod/miajt-miller-6393:Classic-Hor?wid=1336&fit=constrain",
    "https://cache.marriott.com/content/dam/marriott-renditions/MIAJT/miajt-miller-6383-hor-clsc.jpg?output-quality=70&interpolation=progressive-bilinear&downsize=1300px:*"
  ],
  [
    "https://marriott.scene7.com/is/image/marriotts7prod/jw-miajt-soffer-15-18-jpg-38330:Classic-Hor?wid=1336&fit=constrain",
    "https://cache.marriott.com/content/dam/marriott-renditions/MIAJT/miajt-soffer-6382-hor-clsc.jpg?output-quality=70&interpolation=progressive-bilinear&downsize=1336px:*"
  ]
]
function holeView(){
 const {rows,par,si,win}=holes[day], team=rows[selected]
 const edge=team.map((r,h)=>sum(Object.values(rows).map(a=>a[h][3]))/24-r[3])
 const best=edge.indexOf(Math.max(...edge)),worst=edge.indexOf(Math.min(...edge))
 const primary=field[day].find(r=>r[0]===selected)[2]
 const caption=day?'Soffer · Holes 16 & 17':'Miller · Hole 7'
 const row=([yards,bird,bogey],i)=>`<tr><td>${i+1}</td><td>${par[i]}</td><td>${Math.round(yards)}</td><td>${si[i]}</td>
 <td><span class="bird" style="--fill:${bird*100}%">${Math.round(100*bird)}%</span></td>
 <td>${Math.round(100*bogey)}%</td><td class="${edge[i]<0?'cost':'gain'}">${signed(edge[i].toFixed(2))}</td></tr>`
 return `<div class="scoregrid holes"><div class="box">
 <div class="teamhead"><label for="pick" class="tag">Team scorecard</label><select id="pick">${options(selected)}</select></div>
 <p class="note">Yards average the team’s tees using the drive quotas. SI is stroke index. Birdie includes better scores and bogey includes worse. Positive edge means strokes saved against the field.</p>
 <table><thead><tr><th>No.</th><th>Par</th><th>Yds</th><th>SI</th><th>Birdie</th><th>Bogey</th><th>Edge</th></tr></thead><tbody>${team.map(row).join('')}</tbody></table></div>
 <div class="cards"><div class="dark course"><img referrerpolicy="no-referrer" src="${photos[day][1]}" alt="${caption}"><div class="tag">${caption}</div>
 <h3>Team ${selected}</h3><p>Strongest relative hole <b>№ ${best+1}</b> (${signed(edge[best].toFixed(2))}). Weakest relative hole <b>№ ${worst+1}</b> (${signed(edge[worst].toFixed(2))}).</p>
 <div class="prices">${[3,4,5].map(p=>`<div>Par ${p}s<b>${signed(sum(edge.filter((_,i)=>par[i]===p)).toFixed(2))}</b></div>`).join('')}</div>
 <p class="note">Total strokes saved by hole type</p></div>
 <div class="box"><div class="tag">Win chance · ${selected}</div>
 <div class="prices"><div>Rankings<b>${pct(100*primary)}</b></div><div>By hole<b>${pct(100*win[selected])}</b></div></div>
 <p class="note">50,000 rounds per course shuffle seven, six and five drives across the holes, assuming A, B and C follow handicap order. Par, length and stroke index shape scoring chances. Each team keeps its projected round average.</p>
 <p class="note">This comparison varies scoring by hole independently, with random tiebreaks. It leaves the betting card unchanged. Hole effects are estimates without player shot histories or measured hazard penalties.</p></div></div></div>`
}

// Pairwise gross scores use the same marginal distribution as model.py.
// Independent team draws allow a direct sum over rounded score bands.
function distribution(id,d){
 const i=model.ids.indexOf(id),m=model.mu[d][i]
 const sd=Math.hypot(1.2,3*model.diff[d][i],d?2.25:1.8)
 function cdf(score){
  const z=(score-m)/sd,t=1/(1+.2316419*Math.abs(z))
  const tail=.3989422804014327*Math.exp(-z*z/2)*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))))
  return z<0?tail:1-tail
 }
 return Array.from({length:91},(_,k)=>cdf(k+25.5)-cdf(k+24.5))
}
function match(a,b,d){
 const A=distribution(a,d),B=distribution(b,d)
 const tied=sum(A.map((v,i)=>v*B[i]))
 const ahead=sum(A.map((v,i)=>v*sum(B.slice(i+1))))
 return [ahead,tied,1-ahead-tied]
}
function other(id){return id==='18B'?'3B':'18B'}
function comparePanel(){
 const ids=[selected,rival]
 const picker=i=>`<select aria-label="${i?'Second':'First'} team" id="pair${i}">${options(ids[i]).replace('<option >'+ids[1-i]+'<','<option disabled>'+ids[1-i]+'<')}</select>`
 const panel=days.map((name,d)=>{
  const odds=match(...ids,d)
  const rows=ids.map(id=>field[d].find(r=>r[0]===id))
  const line=(label,get)=>`<div class="pairline"><b>${get(rows[0])}</b><span>${label}</span><b>${get(rows[1])}</b></div>`
  return `<article class="box matchup"><h3>${name}</h3><div class="pairline labels">${[selected,'Tie',rival].map((id,i)=>'<b>'+id+' '+pct(100*odds[i])+'</b>').join('')}</div>
   <div class="race">${odds.map(p=>'<i style="flex:'+p+'"></i>').join('')}</div>
   ${line('Avg gross',r=>r[1].toFixed(2))}
   ${line('Tee cost vs blue',r=>signed(summary.teeEffect[d][model.ids.indexOf(r[0])]))}
   ${line('Field win',r=>pct(100*r[2]))}
   ${line('Top three',r=>pct(100*r[4]))}
   ${line('Hole model win',r=>pct(100*holes[d].win[r[0]]))}
   ${line('Win break-even',r=>cash(1/r[2]))}</article>`
 }).join('')
 return `<div class="pairpick">${picker(0)}<span>vs</span>${picker(1)}</div>
 <p class="sub">The bars show who shoots lower, with ties in gold. Field percentages include all 24 teams and a random tiebreak. Negative tee costs mean strokes saved.</p>
 <div class="duo">${panel}</div><p class="note">${ids.map(id=>id+' · '+(flags[id]==='estimated'?'Estimated index':flags[id]?'Uncertain player match':'All three club-linked')).join(' &nbsp; / &nbsp; ')}</p>`
}
function compareTickets(){
 const cases=['Base','Diffuse','Favorite heavy','Exact probability shares','Small pools','20% take']
 const labels=['Base pools','Widely spread bets','Heavy favorite backing','Exact probability shares','Smaller pools','20% fee']
 return `<div class="box portfolio"><div class="flex"><h3>Compare $100 tickets</h3><select id="market" aria-label="Pool scenario">${cases.map((k,i)=>'<option '+(market===i?'selected':'')+'>'+labels[i]+'</option>').join('')}</select></div>
 <p class="note">Select a ticket to see its bets. Profit means returning more than $100. Loss columns include the stake.</p>
 <table><thead><tr><th>Ticket</th><th>Profit</th><th>Mean net</th><th>Lose $50+</th><th>Lose $100</th></tr></thead><tbody>
 ${names.map((name,i)=>{
  const [p,net,,all,half]=stats[i][cases[market]]
  return `<tr class="${i===plan?'current':''}"><td><button data-ticket="${i}">${name}</button></td><td>${pct(p)}</td><td class="${net<0?'cost':'gain'}">${cash(net)}</td><td>${pct(half)}</td><td>${all.toFixed(2)}%</td></tr>`
 }).join('')}</tbody></table>
 <p class="note">This scenario affects only this comparison. The cards below show the base case and individual sensitivity tests.</p></div>`
}
function bindExtras(){
 for(const i of [0,1]){
  const el=$('pair'+i)
  if(el)el.onchange=e=>{if(i)rival=e.target.value;else selected=e.target.value;draw();$('pair'+i).focus()}
 }
 if($('compare'))$('compare').onclick=()=>{view=view===5?1:5;draw();if(innerWidth<=900)$('views').parentElement.scrollIntoView()}
 if($('market'))$('market').onchange=e=>{market=e.target.selectedIndex;draw();$('market').focus()}
 document.querySelectorAll('[data-ticket]').forEach(el=>el.onclick=()=>{
  plan=+el.dataset.ticket;view=0;day=0;draw();$('content').scrollIntoView()
 })
}
function leaders(){
 const [first,second]=field[day]
 const lead=(team,label)=>`<div><small>${label}</small><strong>${team[0]}${stamp(team[0])}</strong><span>${pct(team[2]*100)} win</span></div>`
 return `<div class="leaders">${lead(first,'Favorite')}${lead(second,'Challenger')}<div><small>Median low</small><strong>${low[day].median}</strong><span>${low[day].median-70} vs par</span></div><div><small>Tie for low</small><strong>${pct(low[day].tie*100)}</strong></div></div>
 <p class="sub rankhint">Select a team for tee effects and payouts.<span class="wide"> Win uses a random tiebreak. Place covers the top two and show the top three.</span></p>`
}
