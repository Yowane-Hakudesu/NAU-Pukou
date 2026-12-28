// Batch optical simplification of repeated road props at their original scale.
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {join} from "node:path";
const root=process.argv[2], lib=process.argv[3];
const {MeshoptSimplifier:z}=await import(pathToFileURL(join(lib,"meshopt_simplifier.js")).href);
await z.ready;
const spec=JSON.parse(readFileSync(join(root,"list.json"),"utf8"));
for(const [key,mode] of spec) {
 const bin=readFileSync(join(root,key+".bin"));
 const view=new Float32Array(bin.buffer,bin.byteOffset,bin.byteLength/4);
 let buckets=new Map();
 for(let i=0;i<view.length;i+=10){
    let mid=view[i+9];
    if(!buckets.has(mid))buckets.set(mid,[]);
    buckets.get(mid).push(...view.subarray(i,i+9));
 }
 let out=[];
 for(const [id,vals]of buckets){
   const p=Float32Array.from(vals);
   const remap=z.generatePositionRemap(p,3);
   // Preserve complete low-poly modules and planar markings.
   let idx=remap;
   if(vals.length>=9*90){
     const count=Math.max(36,Math.floor(vals.length/9*mode[0]));
     idx=z.simplify(remap,p,3,count*3,mode[1],["ErrorAbsolute","Prune","RegularizeLight"])[0];
     if(idx.length>count*4.5 && /^(car|walker)/.test(key)) {
       const [v]=z.simplifySloppy(idx,p,3,null,count*3,.085);
       if(v.length>=36 && v.length<idx.length)idx=v;
     }
   }
   for(let i=0;i<idx.length;i+=3){
     for(let j=0;j<3;j++){let k=idx[i+j]*3;out.push(p[k],p[k+1],p[k+2]);}
     out.push(id);
   }
 }
 writeFileSync(join(root,key+".out"),Buffer.from(Float32Array.from(out).buffer));
}

