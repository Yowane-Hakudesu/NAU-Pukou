// Khronos validator. Usage: node validate.cjs [file.glb] ...
const validator=require('gltf-validator'), fs=require('node:fs'), path=require('node:path');
(async()=>{let ok=true;
for(const filename of process.argv.slice(2)){
 const bytes=fs.readFileSync(filename);
 const report=await validator.validateBytes(new Uint8Array(bytes.buffer,bytes.byteOffset,bytes.byteLength),{uri:path.basename(filename),maxIssues:4096});
 const c=report.issues;
 const count={};for(const j of c.messages)count[j.code]=(count[j.code]??0)+1
 console.log(path.basename(filename),c.numErrors,'errors',c.numWarnings,'warnings',c.numInfos,'info',c.truncated||'',JSON.stringify(count))
 const high=c.messages.filter(j=>j.severity<2);
 if(high.length)console.log(JSON.stringify(high.slice(0,2)).slice(0,600))
 if(c.numErrors || c.truncated)ok=false;
 const dir=process.env.REPORT;
 if(dir)fs.writeFileSync(path.join(dir,path.basename(filename)+'.json'),JSON.stringify(report,null,1));
}
if(!ok)process.exitCode=1
})().catch(e=>{console.error(e);process.exitCode=1});
