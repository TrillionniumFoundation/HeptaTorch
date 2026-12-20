async function readPublicationTrees(rootTree,paths,io){
 const cache=new Map(),chains=new Map(),resolved=new Map();
 for(const path of paths){if(chains.has(path))throw Error("duplicate target");chains.set(path,{tree:rootTree,parts:path.split("/"),index:0});}
 while(chains.size){
  const needed=[...new Set([...chains.values()].map(x=>x.tree))].filter(sha=>!cache.has(sha));
  for(let start=0;start<needed.length;start+=8){
   const batch=needed.slice(start,start+8),out=await Promise.allSettled(batch.map(async sha=>{
    const response=await io.fetchTree(sha);const raw=response?.structuredContent?.content;
    if(typeof raw!=="string"||response.isError)throw Error("complete tree missing "+sha);
    const parsed=JSON.parse(raw);if(parsed.sha!==sha||parsed.truncated!==false||!Array.isArray(parsed.tree))throw Error("complete untruncated tree identity "+sha);
    const entries=new Map();for(const row of parsed.tree){if(entries.has(row.path))throw Error("duplicate tree name");entries.set(row.path,row);}
    return{sha,parsed,entries};
   }));
   for(let i=0;i<out.length;i++){if(out[i].status!=="fulfilled")throw out[i].reason;cache.set(out[i].value.sha,out[i].value);}
  }
  for(const[path,x]of [...chains]){
   const row=cache.get(x.tree).entries.get(x.parts[x.index]);
   if(!row){resolved.set(path,{path,exists:false,missing_component:x.parts[x.index],at_tree:x.tree});chains.delete(path);continue;}
   if(x.index===x.parts.length-1){resolved.set(path,{...row,path,exists:true});chains.delete(path);continue;}
   if(row.type!=="tree"||row.mode!=="040000")throw Error("non-directory ancestor "+path);
   x.tree=row.sha;x.index++;
  }
 }
 return{root_tree:rootTree,trees:cache.size,complete_trees:[...cache.values()].map(x=>x.parsed),files:paths.map(p=>resolved.get(p))};
}