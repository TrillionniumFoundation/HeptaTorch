function createPinnedDirectoryReader(H,G,T,load,store){
 const pending=new Map(),repo="TrillionniumFoundation/HeptaTorch",api="https://api.github.com/repos/"+repo;
 function stable(es){return es.sort((a,b)=>{const x=H.utf8(a.path+(a.type==="tree"?"/":"")),y=H.utf8(b.path+(b.type==="tree"?"/":""));for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]-y[i];return x.length-y.length;});}
 async function directory(commit,prefix,sha){
  if(pending.has(sha))return pending.get(sha);
  const task=(async()=>{
   const url="https://github.com/"+repo+"/tree/"+commit+(prefix?"/"+prefix:"");
   const response=await T.mcp__codex_apps__github_fetch({url});
   if(response.isError||typeof response.structuredContent?.content!=="string")throw Error("pinned directory unavailable "+prefix);
   const raw=response.structuredContent.content,rows=JSON.parse(raw);
   if(!Array.isArray(rows)||rows.length>=1000||new Set(rows.map(x=>x.name)).size!==rows.length)throw Error("complete bounded directory required");
   const entries=rows.map(e=>{
    if(typeof e.name!=="string"||e.name.includes("/")||e.name.includes("\0")||e.path!==(prefix?prefix+"/":"")+e.name||!e.url.endsWith("?ref="+commit)||!["dir","file"].includes(e.type))throw Error("fixed directory row");
    const type=e.type==="dir"?"tree":"blob",mode=type==="tree"?"040000":"100644";
    if(e.git_url!==api+"/git/"+(type==="tree"?"trees/":"blobs/")+e.sha)throw Error("complete Git object link");
    return{path:e.name,mode,type,sha:e.sha};
   });
   if(G.treeSHA(entries)!==sha)throw Error("directory canonical Git identity or regular-file mode mismatch "+prefix);
   const result={sha,tree:stable(entries)};
   store("VerifiedGit:Tree:"+sha,result);store("R408:PinnedDirectory:Raw:"+sha,raw);
   const proofs=load("R408:PinnedDirectory:Proofs")||[];
   if(!proofs.some(p=>p.tree===sha&&p.commit===commit))proofs.push({commit,path:prefix,tree:sha,response:H.identity(raw),entries:result.tree,whole_canonical_Git_tree_verified:true,regular_file_modes_validated_by_complete_tree_identity:true,raw_tree_endpoint_unavailable:true});
   store("R408:PinnedDirectory:Proofs",proofs);
   return result;
  })();pending.set(sha,task);try{return await task;}finally{pending.delete(sha);}
 }
 async function treeAt(commit,prefix,sha,fresh=false){try{return await G.tree(sha,fresh);}catch(error){if(String(error)!=="Error: GitHub GET error /git/trees/"+sha)throw error;return await directory(commit,prefix,sha);}}
 async function readPath(rootTree,path,commit){let sha=rootTree,prefix="";const parts=path.split("/");for(let i=0;i<parts.length;i++){const t=await treeAt(commit,prefix,sha),e=t.tree.find(x=>x.path===parts[i]);if(!e)return null;if(i===parts.length-1)return e;if(e.type!=="tree")throw Error("non-directory path component");sha=e.sha;prefix+=(prefix?"/":"")+parts[i];}throw Error("empty path");}
 return{treeAt,readPath};
}
