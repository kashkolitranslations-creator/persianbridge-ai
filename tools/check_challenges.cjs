// Exercise the standalone browser code against a trusted checkout. Do not log pair text.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..');
const script=fs.readFileSync(process.argv[2]||path.join(root,'review.html'),'utf8').split('<script>')[1].split('</script>')[0];
const document={documentElement:{},location:{protocol:'file:'},getElementById:()=>({replaceChildren(){}})};
const {csvRows,inspectPair}=vm.runInNewContext(script+'\n({csvRows,inspectPair})',{document});
const [head,...rows]=csvRows(fs.readFileSync(path.join(root,'data/persian-challenges.csv'),'utf8')).rows;
assert.equal(head.join(','),'id,expectation,category,source,target');
assert.equal(rows.length,1000);
assert.equal(new Set(rows.map(x=>x[0])).size,1000);
assert.equal(new Set(rows.map(x=>JSON.stringify(x.slice(3)))).size,1000);
const expected={number:'number',currency:'writtenMoney',unit:'unit',date:'date',reference:'identifier',field:'placeholder',weekday:'weekday',timing:'sequence',negation:'negation',destination:null};
let detected=0,clean=0,failures=0;
const byKind={};
for(const [id,label,kind,a,b] of rows){
 assert.ok(Object.hasOwn(expected,kind)&&['valid','error'].includes(label));
 const count=byKind[kind]??={error:0,valid:0};
 count[label]++;
 const flags=inspectPair(a,b).flags;
 if(label==='valid'){
  if(!flags.length)clean++;else failures++;
 }else if(expected[kind]){
  if(flags.includes(expected[kind]))detected++;else failures++;
 }else if(flags.length)failures++;
}
for(const key of Object.keys(expected))assert.deepEqual(byKind[key],{error:50,valid:50});
console.log({rows:rows.length,targetedDetections:detected,clearControls:clean,knownDestinationMisses:50,unexpected:failures});
assert.equal(failures,0);
for(const [a,b,changed] of [
 ['%(x).2f','%(y).2f',true],['%(x).2f','%(x).3f',true],['%1$.2f','%2$.2f',true],
 ['%.3f %.2f','%.2f %.3f',true],['%04d','%03d',true],['%s %.2f','%.2f %s',true],
 ['%%(x).2f','%%(y).2f',false],['%(x).2f %(y).3f','%(y).3f %(x).2f',false]
])assert.equal(inspectPair(a,b).flags.includes('placeholder'),changed);
