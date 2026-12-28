// Run only with a trusted baseline HTML file from this project.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
function inspect(file){
 const script=fs.readFileSync(file,'utf8').split('<script>')[1].split('</script>')[0];
 const document={documentElement:{},location:{protocol:'file:'},getElementById:()=>({replaceChildren(){}})};
 return vm.runInNewContext(script+'\ninspectPair',{document});
}
const old=inspect(process.argv[2]), current=inspect(path.join(__dirname,'..','review.html'));
const {sets,cases}=JSON.parse(fs.readFileSync(0,'utf8'));
for(const [source,target,error] of cases){
 assert.equal(current(source,target).flags.includes('placeholder'),error,source+' -> '+target);
}
assert.equal(cases.length,1000);
console.log('Passed 1,000 generated placeholder cases.');
const field=/%\([a-zA-Z_]\w*\)[sdif]|(?<!\{)\{[a-zA-Z_]\w*\}(?!\})/g;
const tokens=s=>(s.match(field)||[]).sort().join('|');
let total=Array(8).fill(0);
for(const [name,rows] of Object.entries(sets)){
 let before=0,after=0,added=0,eligible=0,base=0,caught=0,control=0;
 for(const [a,b] of rows){
  const start=old(a,b).flags,end=current(a,b).flags;
  if(start.includes('negation'))before++;
  if(end.includes('negation'))after++;
  if(!start.includes('negation')&&end.includes('negation'))added++;
  if(!tokens(a)||tokens(a)!==tokens(b)||start.length)continue;
  const changed=b.replace(new RegExp(field.source),key=>key.replace(/[a-zA-Z_]/,'pbchanged_'));
  assert.notEqual(tokens(b),tokens(changed));
  eligible++;
  if(old(a,changed).flags.length)base++;
  if(current(a,changed).flags.includes('placeholder'))caught++;
  if(end.includes('placeholder'))control++;
 }
 const metrics=[rows.length,before,after,added,eligible,base,caught,control];
 console.log(name,metrics.join(' '));
 total=total.map((n,i)=>n+metrics[i]);
}
console.log('Total',total.join(' '));
