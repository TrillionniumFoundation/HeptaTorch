async function reviewPublicationLease(H,IO,G,load,store,label,currentPins,payloadPins,retainedPins,retainedTree) {
 const ref=await G.getJSON("/git/ref/heads/hia/continuation-20261215");
 if(ref.object.sha!==load("Root:CurrentHead"))throw Error("unexpected root branch head");
 const commit=await G.getJSON("/git/commits/"+ref.object.sha),tree=commit.tree.sha;
 const payload=new Map(payloadPins.map(p=>[p.path,p]));
 const checks=[];
 async function batch(pins,t,isRetained) {
   for(let i=0;i<pins.length;i+=8) {
     const chunk=pins.slice(i,i+8),rr=await Promise.allSettled(chunk.map(p=>G.readPath(t,p.path)));
     for(let j=0;j<rr.length;j++) {
       if(rr[j].status!=="fulfilled")throw rr[j].reason;
       const p=chunk[j],r=rr[j].value,declaredNew=!isRetained&&payload.has(p.path)&&payload.get(p.path).blob_sha===p.blob_sha;
       if(!r&&!declaredNew)throw Error("required checkout path absent "+p.path);
       if(r&&(r.type!=="blob"||!["100644","100755"].includes(r.mode)||r.sha!==p.blob_sha))throw Error("checkout identity or file mode mismatch "+p.path);
       checks.push({path:p.path,blob_sha:p.blob_sha,tree:t,before:r?.sha??null,mode:r?.mode??null,new_path:!r,retained:isRetained});
     }
   }
 }
 const unique=ps=>[...new Map(ps.map(p=>[p.path,p])).values()];
 await batch(unique(currentPins),tree,false);
 if(retainedPins?.length)await batch(unique(retainedPins),retainedTree,true);
 const value={schema:"heptatorch.root.complete-publication-lease.v1",head:ref.object.sha,tree,current_count:unique(currentPins).length,retained_count:unique(retainedPins||[]).length,checks};
 store(label,value);return value;
}