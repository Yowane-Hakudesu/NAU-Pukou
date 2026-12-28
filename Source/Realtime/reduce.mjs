// LOD streams preserve each material's texture indices and share vertex data
// with the finest mesh. This runs offline only, using meshoptimizer 1.3.
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {join} from "node:path";
const root=process.argv[2], lib=process.argv[3];
const {MeshoptSimplifier:z}=await import(pathToFileURL(join(lib,"meshopt_simplifier.js")).href);
await z.ready;
const jobs=JSON.parse(readFileSync(join(root,"tasks.json")));
for (const [name,n,mode,plans] of jobs) {
 const bin=readFileSync(join(root,name+".bin"));
 const pos=new Float32Array(bin.buffer,bin.byteOffset,n*3);
 const mat=new Uint32Array(bin.buffer,bin.byteOffset+12*n,n);
 const f=new Uint32Array(bin.buffer,bin.byteOffset+16*n,(bin.byteLength-16*n)/4);
 if(f.length%3||f.some(i=>i>=n))throw new RangeError(name);
 let groups=new Map();
 for(let i=0;i<f.length;i+=3){
   let k=mat[f[i]];
   if (!groups.has(k))groups.set(k,[]);
   groups.get(k).push(f[i],f[i+1],f[i+2]);
 }
 for(const [step,target,err] of plans) {
   let parts=[];
   for(const [k,ix] of groups){
     let sel=Uint32Array.from(ix);
     const count=Math.max(6,Math.floor((sel.length/3)*target)*3);
     if(sel.length>=36) {
       if (process.env.NAU_TRACE)console.log(name,n,sel.length,step,k,sel.reduce((s,x)=>Math.max(s,x),0))
       const [sf]=z.simplify(sel,pos,3,count,err,["Permissive","Prune","ErrorAbsolute","RegularizeLight"]);
       if(sf.length>=3)sel=sf;
       if(sel.length>count*1.7 && sel.length>=110 && mode=="vehicle") {
         // The curved wheel trim has a large number of matching seams.
         const [q]=z.simplifySloppy(sel,pos,3,null,count,Math.min(.44,err*2.));
         if(q.length>=18&&q.length<sel.length)sel=q;
       }
     }
     parts.push(Buffer.from(sel.buffer,sel.byteOffset,sel.byteLength));
   }
   writeFileSync(join(root,name+"_"+step+".out"),Buffer.concat(parts));
 }
}
