async function publish(ns,rows,message){
 const repo=load("repo"),branch=load("branch"),I=new Function(load("identityCode"))();
 function value(r){if(r.isError||!r.structuredContent)throw Error(JSON.stringify(r));return r.structuredContent;}
 function pin(raw,row){const got=I.identity(raw);if(got.bytes!==row.bytes||got.sha256!==row.sha256)throw Error("whole publication identity "+row.path);}
 let state=load(ns+":publication");
 if(!state){state={parent:load("dev_head"),base_tree:load("dev_tree"),rows:rows.map(r=>({...r})),message,published:false};store(ns+":publication",state);}
 if(state.message!==message||state.rows.length!==rows.length)throw Error("publication resume identity mismatch");
 for(let i=0;i<rows.length;i++){
  const r=state.rows[i],wanted=rows[i];
  if(r.path!==wanted.path||r.bytes!==wanted.bytes||r.sha256!==wanted.sha256)throw Error("publication row changed "+i);
  if(!r.blob){
   if(typeof wanted.content!=="string")throw Error("missing complete publication text "+r.path);
   pin(wanted.content,r);
   const w=value(await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:wanted.content,encoding:"utf-8"}));
   if(!/^[0-9a-f]{40}$/.test(w.sha))throw Error("invalid created blob");r.blob=w.sha;store(ns+":publication",state);
   const back=value(await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:r.blob})).content;
   if(back!==wanted.content)throw Error("whole remote publication readback "+r.path);pin(back,r);
  }else if(!/^[0-9a-f]{40}$/.test(r.blob))throw Error("invalid immutable blob "+r.path);
 }
 if(!state.tree){state.tree=value(await tools.mcp__codex_apps__github_create_tree({repository_full_name:repo,base_tree_sha:state.base_tree,tree_elements:state.rows.map(r=>({path:r.path,mode:"100644",type:"blob",sha:r.blob}))})).sha;store(ns+":publication",state);}
 if(!state.commit){state.commit=value(await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:state.parent,tree_sha:state.tree,message})).sha;store(ns+":publication",state);}
 if(!state.published){
  const result=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,expected_sha:state.parent,sha:state.commit,force:false});
  if(result.isError||result.structuredContent?.success!==true){
   const observed=value(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch}));
   const ref=JSON.parse(observed.content);
   if(ref.object?.sha!==state.commit)throw Error("publication lease not committed; inspect current head "+JSON.stringify({current:ref.object?.sha,parent:state.parent,commit:state.commit,result}));
  }
  state.published=true;state.rows=state.rows.map(({content,...r})=>r);store(ns+":publication",state);
 }
 store("dev_head",state.commit);store("dev_tree",state.tree);return state;
}