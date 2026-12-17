const repo="TrillionniumFoundation/HeptaTorch";
const branch="evidence/prior-state-original131-transport-v6";
const root="/dev/shm/heptatorch-original131-transport-c10d-v6";
const prefix="reports/generator131_originals_transport_v1/checkpoint-v6";
function data(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent;}
function jsonResult(r){return JSON.parse(data(r).content);}
function base64(s){
 const bytes=[];for(const ch of s){let n=ch.codePointAt(0);if(n<128)bytes.push(n);else if(n<2048)bytes.push(192|(n>>6),128|(n&63));else if(n<65536)bytes.push(224|(n>>12),128|((n>>6)&63),128|(n&63));else bytes.push(240|(n>>18),128|((n>>12)&63),128|((n>>6)&63),128|(n&63));}
 const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="";
 for(let i=0;i<bytes.length;i+=3){let n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);out+=chars[n>>>18]+chars[(n>>>12)&63]+(i+1<bytes.length?chars[(n>>>6)&63]:"=")+(i+2<bytes.length?chars[n&63]:"=");}return out;
}
async function readState(){
 const r=await tools.exec_command({cmd:"python3.12 -I -S -B -c 'from pathlib import Path; print(Path(\""+root+"/state.json\").read_text())'",max_output_tokens:200000,yield_time_ms:1000});
 if(r.exit_code!==0)throw Error(r.output);return JSON.parse(r.output);
}
let state=await readState();
let ref=jsonResult(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch}));
let head=ref.object.sha;
let tree=jsonResult(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/commits/"+head})).tree.sha;
for(let round=0;round<20;round++){
 const tags=["original96","remaining35"].filter(t=>!state.prefixes[t].complete);if(!tags.length){notify({transport_complete:true,head});break;}
 const pending=await Promise.allSettled(tags.map(async tag=>{
  const index=state.prefixes[tag].next_text_shard,count=load("archive-v6-count-"+tag)||2,limit=tag==="original96"?348:519;
  const paths=Array.from({length:Math.min(count,limit-index)},(_,i)=>"/tmp/heptatorch-original131-xz-text-transport-c10d-v1/"+tag+"/shard-"+String(index+i).padStart(6,"0")+".b64");
  const result=await tools.mcp__codex_apps__h_read_multiple_files({host:"desktop",paths,max_file_bytes:65536,max_response_bytes:262144});
  const value={tag,index,paths,result};store("archive-v6-latest-"+tag,value);return value;
 }));
 store("archive-v6-full-pending-round",pending);
 const entries=[];let stop=false;
 for(let j=0;j<pending.length;j++){
  const result=pending[j];if(result.status!=="fulfilled"){notify({tag:tags[j],unresolved_read:String(result.reason)});stop=true;continue;}
  const x=result.value,ordinal=state.receipts.length;
  const envelope=root+"/envelopes/receipt-"+String(ordinal).padStart(6,"0")+".base64";
  await tools.apply_patch("*** Begin Patch\n*** Add File: "+envelope+"\n+"+base64(JSON.stringify(x.result))+"\n*** End Patch");
  const r=await tools.exec_command({cmd:"python3.12 -I -S -B "+root+"/receipt.py --root "+root+" --envelope "+envelope+" --ordinal "+ordinal+" --tag "+x.tag+" --index "+x.index,max_output_tokens:200000,yield_time_ms:1000});
  if(r.exit_code!==0)throw Error(r.output);
  const meta=JSON.parse(r.output);store("archive-v6-receipt-"+ordinal,meta);
  const blob=data(await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,encoding:"base64",content:meta.base64})).sha;
  if(blob!==meta.git_sha)throw Error("complete original receipt Git SHA");
  entries.push({path:meta.path,mode:"100644",type:"blob",sha:blob});
  const {base64:ignored,...record}=meta;state.receipts.push(record);
  if(meta.acceptance==="PASS_FIXED_COMPLETE_SHARDS"){
   const q=await tools.exec_command({cmd:"python3.12 -I -S -B -c 'import json; from pathlib import Path; j=json.loads(Path(\""+root+"/"+x.tag+"-ledger.json\").read_bytes()); print(json.dumps({k:j[k] for k in (\"durable_prefix_bytes\",\"durable_prefix_sha256\",\"next_text_shard\",\"complete\")}))'",max_output_tokens:400,yield_time_ms:1000});
   if(q.exit_code!==0)throw Error(q.output);Object.assign(state.prefixes[x.tag],JSON.parse(q.output));
  }else if(meta.acceptance==="TOOL_ERROR_NO_PREFIX_ADVANCE"&&x.paths.length===2){store("archive-v6-count-"+x.tag,1);}
  else stop=true;
 }
 if(entries.length){
  const stateText=JSON.stringify(state,null,2)+"\n";
  const blob=data(await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,encoding:"base64",content:base64(stateText)})).sha;
  entries.push({path:prefix+"/state.json",mode:"100644",type:"blob",sha:blob});
  const current=jsonResult(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch}));
  if(current.object.sha!==head)throw Error("evidence branch head changed; stop without overwriting");
  const nextTree=data(await tools.mcp__codex_apps__github_create_tree({repository_full_name:repo,base_tree_sha:tree,tree_elements:entries})).sha;
  const commit=data(await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:head,tree_sha:nextTree,message:"Preserve exact Generator131 original archive read receipts at "+state.prefixes.original96.durable_prefix_bytes+"/"+state.prefixes.remaining35.durable_prefix_bytes+" bytes"})).sha;
  store("archive-v6-pending-commit",{head,commit,tree:nextTree,state});
  const updated=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,expected_sha:head,sha:commit,force:false});
  const observed=jsonResult(await tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch}));
  if(observed.object.sha!==commit)throw Error("commit update unresolved; inspect original evidence ref");
  const saved=data(await tools.mcp__codex_apps__github_fetch_file({repository_full_name:repo,path:prefix+"/state.json",ref:commit,encoding:"utf-8"}));
  if(saved.content!==stateText||saved.sha!==blob)throw Error("complete published receipt index differs");
  head=commit;tree=nextTree;store("archive-v6-durable-head",{head,tree,state});
  const local=root+"/state.json.new-"+state.receipts.length;
  await tools.apply_patch("*** Begin Patch\n*** Add File: "+local+"\n+"+stateText.trimEnd().split("\n").join("\n+")+"\n*** End Patch");
  const moved=await tools.exec_command({cmd:"python3.12 -I -S -B -c 'from pathlib import Path; import os; a=Path(\""+local+"\"); os.replace(a,Path(\""+root+"/state.json\"))'",max_output_tokens:200,yield_time_ms:1000});
  if(moved.exit_code!==0)throw Error(moved.output);
  notify({git_durable_head:head,receipts:state.receipts.length,original96:state.prefixes.original96.durable_prefix_bytes,remaining35:state.prefixes.remaining35.durable_prefix_bytes,whole_archives_qualified:false});
 }
 if(stop)break;
}

