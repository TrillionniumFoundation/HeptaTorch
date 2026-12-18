async function verifyPublicationTree(tools,repo,tree,rows){
 const cache=new Map();
 async function read(sha){
  if(!cache.has(sha))cache.set(sha,(async()=>{
   const r=await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/trees/"+sha});
   if(r.isError||typeof r.structuredContent?.content!=="string")throw Error(JSON.stringify(r));
   const v=JSON.parse(r.structuredContent.content);
   if(v.sha!==sha||v.truncated||!Array.isArray(v.tree))throw Error("complete nonrecursive Git tree "+sha);
   return v.tree;
  })());return await cache.get(sha);
 }
 const checked=await Promise.allSettled(rows.map(async row=>{
  const parts=row.path.split("/");let at=tree;
  for(let i=0;i<parts.length;i++){
   const entries=await read(at),matches=entries.filter(x=>x.path===parts[i]);
   if(matches.length!==1)throw Error("unique complete path "+row.path);
   const e=matches[0];
   if(i===parts.length-1){if(e.type!=="blob"||e.mode!=="100644"||e.sha!==row.blob)throw Error("published blob binding "+row.path);}
   else {if(e.type!=="tree")throw Error("published parent tree "+row.path);at=e.sha;}
  }return{path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256};
 }));
 const errors=checked.filter(x=>x.status==="rejected").map(x=>String(x.reason));if(errors.length)throw Error(errors.join("\n"));
 return{schema:"heptatorch.complete-immutable-publication-tree-bindings.v1",tree,complete_files:checked.map(x=>x.value),all_expected_paths_and_blobs_bound:true};
}