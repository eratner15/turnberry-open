const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const html = fs.readFileSync('dist/index.html','utf8')
const script = html.split('<script>')[1].split('</script>')[0]
const elements = {views:{children:[]},plan:{},content:{},share:{}}
const document = {getElementById:id=>elements[id],querySelectorAll:()=>[]}
const context = vm.createContext({document,location:{hash:''}})
vm.runInContext(script,context)
for(let v=0;v<3;v++)for(let p=0;p<5;p++)for(let d=0;d<2;d++){
 vm.runInContext('view='+v+';plan='+p+';day='+d+';draw()',context)
 const body=elements.content.innerHTML
 assert(!/NaN|undefined/.test(body))
 if(v===1){
   assert.equal(body.match(/<tr>/g).length,25)
   assert.equal(body.match(/<\/span>\d+[AB][*†]/g).length,9)
 }else assert(body.includes('Handicap sensitivity'))
}
console.log('All 30 view, strategy and day combinations passed.')
