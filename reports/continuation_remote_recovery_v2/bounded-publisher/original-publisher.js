async function gitPublish(ns,rows,message){
 const repo=load("repo"),branch=load("branch"),key=ns+":publication";
 if(load(key))throw Error("inspect previous publication "+ns);
 if(!rows.length||new Set(rows.map(x=>x.path)).size!==rows.length||rows.some(x=>!x.path||!(/^[0-9a-f]{40}$/).test(x.blob_sha||x.blob)))throw Error("unique blob rows required");
 const parent=load("dev_head"),base_tree=load("dev_tree"),s={parent,base_tree,rows,message,phase:"PREPARED",published:false};
 store(key,s);
 const h=await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch});
 if(h.isError||JSON.parse(h.structuredContent.content).object.sha!==parent)throw Error("branch changed");
 s.tree_batches=[];s.tree=base_tree;store(key,s);
 const U=new Function(load("identityCode"))();
 for(let at=0;at<rows.length;at+=128){
  const batch=rows.slice(at,at+128);
  const request={repository_full_name:repo,base_tree_sha:s.tree,tree_elements:batch.map(x=>({path:x.path,mode:"100644",type:"blob",sha:x.blob_sha||x.blob}))};
  const request_bytes=U.utf8(JSON.stringify(request)).length;
  if(request_bytes>65536)throw Error("bounded tree request exceeds64KiB");
  const step={first_row:at,rows:batch.length,request_bytes,request,phase:"CREATE_TREE_DISPATCHED"};
  s.tree_batches.push(step);s.phase="CREATE_TREE_DISPATCHED";store(key,s);
  const t=await tools.mcp__codex_apps__github_create_tree(request);
  step.complete_response=t;s.tree_response=t;store(key,s);
  if(t.isError||!t.structuredContent?.sha)throw Error("captured tree outcome needs readonly inspection");
  step.tree=t.structuredContent.sha;step.phase="TREE_CREATED";s.tree=step.tree;store(key,s);
 }
 s.phase="CREATE_COMMIT_DISPATCHED";store(key,s);
 const c=await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:parent,tree_sha:s.tree,message});
 s.commit_response=c;store(key,s);
 if(c.isError||!c.structuredContent?.sha)throw Error("commit outcome unknown");
 s.commit=c.structuredContent.sha;s.phase="UPDATE_REF_DISPATCHED";store(key,s);
 const u=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,expected_sha:parent,force:false,sha:s.commit});
 s.ref_response=u;store(key,s);
 if(u.isError||u.structuredContent?.success!==true)throw Error("ref result needs readonly inspection");
 s.published=true;s.phase="PUBLISHED";store(key,s);
 store("dev_head",s.commit);store("dev_tree",s.tree);
 const a=await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch});
 s.complete_post_ref_response=a;store(key,s);
 if(a.isError||JSON.parse(a.structuredContent.content).object.sha!==s.commit)throw Error("post publication mismatch");
 s.ref_verified=true;store(key,s);return s;
}