return async function publish(prefix,files,message,guards=[]){
 if(!/^[a-zA-Z0-9_]+$/.test(prefix))throw Error("safe publication prefix");
 if(!files.length||new Set(files.map(f=>f.path)).size!==files.length)throw Error("complete unique publication paths");
 const repository="TrillionniumFoundation/HeptaTorch", api="https://api.github.com/repos/"+repository;
 const journal={schema:"heptatorch.root.fresh-cas-publication.v19-git-checkpoints-parallel-frozen-guards",prefix,files,message,attempts:[],force:false,main_only:true};
 const path="/home/agent/heptatorch-root-continuation-v13/root_publication_"+prefix+".json";
 function un(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent??JSON.parse(r.content[0].text);}
 async function doc(url){const d=un(await tools.mcp__codex_apps__github_fetch({url}));return typeof d.content==="string"?JSON.parse(d.content):(d.structuredContent??d);}
 async function persist(){
 store(prefix,journal);
 const raw=JSON.stringify(journal,null,2)+"\n";
 const created=un(await tools.mcp__codex_apps__github_create_blob({repository_full_name:repository,encoding:"utf-8",content:raw}));
 const fetched=un(await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repository,blob_sha:created.sha}));
 if(fetched.content!==raw)throw Error("Complete durable publication checkpoint Git readback");
 store(prefix+"_latest_durable_checkpoint",{blob:created.sha,complete_bytes_equal:true,body:raw});
}
 for(let attempt=0;attempt<4;attempt++){
  const head=await doc(api+"/git/ref/heads/main");const parent=head.object.sha;
  const current=await doc(api+"/git/commits/"+parent);
  const record={parent,base_tree:current.tree.sha,started_utc:new Date().toISOString()};journal.attempts.push(record);await persist();
  const guardResults=await Promise.allSettled(guards.map(guard=>tools.mcp__codex_apps__github_fetch_file({repository_full_name:repository,path:guard.path,ref:parent,encoding:"utf-8"})));
  const conflicts=[];record.guard_readbacks=[];
  for(let i=0;i<guards.length;i++){
   const guard=guards[i],result=guardResults[i];
   try{
    if(result.status!=="fulfilled")throw Error(String(result.reason));
    const body=un(result.value);
    record.guard_readbacks.push({path:guard.path,expected:guard.blob,actual:body.sha});
    if(body.sha!==guard.blob)conflicts.push({path:guard.path,expected:guard.blob,actual:body.sha});
   }catch(error){conflicts.push({path:guard.path,expected:guard.blob,error:String(error)});}
  }
  if(conflicts.length){record.guard_conflicts=conflicts;await persist();throw Error("Frozen parent source guard conflicts: "+JSON.stringify(conflicts));}

  const tree=un(await tools.mcp__codex_apps__github_create_tree({repository_full_name:repository,base_tree_sha:current.tree.sha,
   tree_elements:files.map(f=>({path:f.path,mode:f.mode??"100644",type:"blob",sha:f.blob}))}));
  record.tree=tree.sha;await persist();
  const commit=un(await tools.mcp__codex_apps__github_create_commit({repository_full_name:repository,parent_sha:parent,tree_sha:tree.sha,message}));
  record.commit=commit.sha;await persist();
  let moved;
  try{moved=un(await tools.mcp__codex_apps__github_update_ref({repository_full_name:repository,branch_name:"main",sha:commit.sha,expected_sha:parent,force:false}));}
  catch(error){
   record.update_error=String(error);await persist();
   if(/expected.{0,100}(mismatch|does not match)|ref.{0,60}(mismatch|conflict)|non.fast.forward|sha mismatch|409 Conflict/i.test(String(error))){record.retry_on_fresh_head=true;continue;}
   throw error;
  }
  if(moved.success!==true){record.update_response=moved;await persist();throw Error("Main update did not report success");}
  record.update_succeeded=true;await persist();
  let after=await doc(api+"/git/ref/heads/main");
  record.head_readbacks=[after.object.sha];
  for(let recheck=0;after.object.sha===parent&&recheck<3;recheck++){
   after=await doc(api+"/git/ref/heads/main");record.head_readbacks.push(after.object.sha);
  }
  record.readback=after.object.sha;
  let queue=[after.object.sha],seen=new Set(),found=false;
  while(queue.length&&seen.size<20){
   const sha=queue.shift();if(sha===commit.sha){found=true;break;}if(seen.has(sha))continue;seen.add(sha);
   const node=await doc(api+"/git/commits/"+sha);for(const p of node.parents??[])queue.push(p.sha);
  }
  record.commit_present_in_main_ancestry=found;
  journal.status=found?"PUSHED":"PUSHED_ANCESTRY_NOT_FULLY_VERIFIED";journal.commit=commit.sha;journal.parent=parent;journal.readback=after.object.sha;
  await persist();if(!found)throw Error("Main advanced; current ancestry requires further readback");
  const raw=JSON.stringify(journal,null,2)+"\n";
  const blob=un(await tools.mcp__codex_apps__github_create_blob({repository_full_name:repository,encoding:"utf-8",content:raw}));
  const check=un(await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repository,blob_sha:blob.sha}));
  if(check.content!==raw)throw Error("Whole publication journal Git readback mismatch");
  store(prefix+"_journal_blob",blob.sha);
  journal.journal_blob=blob.sha;await persist();
  text({publication:prefix,status:journal.status,commit:commit.sha,parent,readback:after.object.sha,files:files.length,journal_blob:blob.sha});
  return journal;
 }
 await persist();throw Error("Main changed across four CAS attempts; all competing work preserved");
};