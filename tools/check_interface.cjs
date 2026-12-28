// Extract the actual UI dictionary as data. Do not execute page scripts.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawnSync}=require('node:child_process');
const html=fs.readFileSync(path.join(__dirname,'..','review.html'),'utf8');
const block=html.split('const copy={')[1]?.split('};')[0];
if(!block)throw Error('Missing interface dictionary');
const en={},fa={};
for(const line of block.trim().split('\n')){
 let rest=line.trim();
 while(rest){
  const match=rest.match(/^'?([\w-]+)'?:\['((?:\\.|[^'\\])*)','((?:\\.|[^'\\])*)'\],?\s*/u);
  if(!match||Object.hasOwn(en,match[1])||!match[2].trim()||!match[3].trim())throw Error('Unsupported, duplicate or incomplete interface entry');
  en[match[1]]=match[2];fa[match[1]]=match[3];rest=rest.slice(match[0].length);
 }
}
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'pb-ui-'));
try {
 for(const [lang,obj] of Object.entries({en,fa}))fs.writeFileSync(path.join(dir,lang+'.json'),JSON.stringify(obj));
 const result=spawnSync(process.env.PYTHON||'python3',[path.join(__dirname,'..','catalog.py'),path.join(dir,'fa.json'),'--source',path.join(dir,'en.json')],{stdio:'inherit'});
 process.exitCode=result.status??2;
}finally{fs.rmSync(dir,{recursive:true,force:true});}
