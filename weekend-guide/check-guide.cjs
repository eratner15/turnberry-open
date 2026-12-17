const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const html = fs.readFileSync('dist/index.html','utf8')
const script = html.split('<script>')[1].split('</script>')[0]
const elements = {views:{children:[]},plan:{},pick:{},summary:{},adjustVal:{},adjustTeam:{},run:{},reset:{},content:{},share:{}}
const document = {getElementById:id=>elements[id],querySelectorAll:()=>[]}
const context = vm.createContext({document,location:{hash:''}})
vm.runInContext(script,context)
for(let v=0;v<6;v++)for(let p=0;p<5;p++)for(let d=0;d<2;d++){
 vm.runInContext('view='+v+';plan='+p+';day='+d+';draw()',context)
 const body=elements.content.innerHTML
 assert(!/NaN|undefined/.test(body))
 if(v===5)assert(body.includes('Field win'));else if(v===1){
   assert.equal(body.match(/<tr[ >]/g).length,25)
   assert.equal(body.match(/<\/span>\d+[AB][*†]/g).length,9)
 }else if(v===4)assert.equal(body.match(/<tr>/g).length,19);else if(v===3)assert(body.includes('50,000 rounds'));else assert(body.includes('Handicap sensitivity'))
}
console.log('All 60 view, strategy and day combinations passed.')
for (let d=0;d<2;d++) {
 const a=vm.runInContext('simulateRound('+d+',{ "1A":-6 })',context)
 assert.equal(a.length,24)
 for(let k=0;k<3;k++)assert(Math.abs(a.reduce((s,row)=>s+row.p[k],0)-k-1)<1e-8)
 assert(a.find(row=>row.id==='1A').p[0]>.25)
}
for(let d=0;d<2;d++){
 for(const id of vm.runInContext('model.ids',context)){
  const pair=vm.runInContext("match('"+id+"','3B',"+d+")",context)
  const rev=vm.runInContext("match('3B','"+id+"',"+d+")",context)
  assert(pair.every(x=>x>=0&&x<=1))
  assert(Math.abs(pair[0]-rev[2])<1e-8)
  if(id==='18B')console.log('3B, tie, 18B',rev)
 }
}
for(let m=0;m<6;m++){
 vm.runInContext('view=2;market='+m+';draw()',context)
 assert.equal(elements.content.innerHTML.match(/data-ticket=/g).length,5)
 assert(!/NaN|undefined/.test(elements.content.innerHTML))
}
