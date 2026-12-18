
const C=Function(load("prior-offline-codec-source-v2"))();
const A=Function(...Object.keys(C),load("prior-offline-accept-source-v2"))(...Object.values(C));
const repo="TrillionniumFoundation/HeptaTorch",branch="evidence/prior-state-original131-transport-v6";
const base="reports/generator131_originals_transport_v1/checkpoint-v7/";
async function get(url){const r=await tools.mcp__codex_apps__github_fetch({url});C.need(!r.isError,"Git GET completed");return A.strictJson(r.structuredContent.content);}
async function blob(raw){const r=await tools.mcp__codex_apps__github_create_blob({repository_full_name:repo,content:C.b64(raw),encoding:"base64"});C.need(!r.isError&&r.structuredContent.sha===C.gitSha(raw),"exact Git blob bytes");return r.structuredContent.sha;}
async function publish(state,toolRaw,row){
  const previous=load("offline-v7-head"),ref=await get("https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch);
  C.need(ref.object.sha===previous.head,"fresh exact transport branch lease");
  const rawSha=await blob(toolRaw);C.need(rawSha===row.git_sha,"full original tool response blob identity");
  const stateRaw=C.utf8(JSON.stringify(state,null,2)+"\n"),stateSha=await blob(stateRaw);
  const tree=await tools.mcp__codex_apps__github_create_tree({repository_full_name:repo,base_tree_sha:previous.tree,tree_elements:[
    {path:row.path,mode:"100644",type:"blob",sha:rawSha},
    {path:base+"state.json",mode:"100644",type:"blob",sha:stateSha},
    {path:base+"single-original-binary-step.js",mode:"100644",type:"blob",sha:await blob(C.utf8(load("prior-offline-binary-step-source-v9")))}
  ]});C.need(!tree.isError,"complete transport tree");
  const commit=await tools.mcp__codex_apps__github_create_commit({repository_full_name:repo,parent_sha:previous.head,tree_sha:tree.structuredContent.sha,message:"Preserve complete original131 H transport response "+state.receipts.length+"; no numerical rerun"});
  C.need(!commit.isError,"transport commit creation");
  const pending={head:commit.structuredContent.sha,tree:tree.structuredContent.sha,state,state_sha:stateSha,previous_head:previous.head};store("offline-v7-pending-commit",pending);
  const update=await tools.mcp__codex_apps__github_update_ref({repository_full_name:repo,branch_name:branch,sha:pending.head,expected_sha:previous.head,force:false});
  store("offline-v7-last-update",update);
  const actual=await get("https://api.github.com/repos/"+repo+"/git/ref/heads/"+branch);
  C.need(actual.object.sha===pending.head,"actual branch must name the exact durable commit");
  const back=await tools.mcp__codex_apps__github_fetch_file({repository_full_name:repo,ref:pending.head,path:base+"state.json",encoding:"base64"});
  C.need(!back.isError,"whole committed state readback");const bytes=C.unb64(back.structuredContent.content.replace(/\s/g,""));
  C.need(C.b64(bytes)===C.b64(stateRaw)&&C.gitSha(bytes)===stateSha&&back.structuredContent.sha===stateSha,"exact complete state readback");
  store("offline-v7-head",pending);store("offline-v7-state",state);store("offline-v7-pending-commit",null);
  notify({durable_head:pending.head,receipts:state.receipts.length,prefixes:Object.fromEntries(Object.entries(state.prefixes).map(([k,v])=>[k,{bytes:v.durable_prefix_bytes,next_shard:v.next_text_shard,complete:v.complete}]))});
}

const state0=load("offline-v7-state"),tag="remaining35",prefix0=state0.prefixes[tag],manifest=load("offline-fixed-text-manifest-v1");
C.need(!prefix0.complete&&!load("offline-v7-pending-commit"),"one current noncomplete original archive");
const want=manifest.shards.find(r=>r.tag===tag&&r.index===prefix0.next_text_shard);
C.need(want&&want.offset===prefix0.durable_prefix_bytes,"fixed next complete original raw interval");
const checker=load("prior-offline-accept-binary-source-v9");
C.need(C.sha256(C.utf8(checker))==="f02b92805ebafafe5082718b96e3b462bb018854fb03378d168821b40ce29df9","fixed complete binary checker before execution");
const B=Function(...Object.keys(C),checker)(...Object.values(C));
const request={host:"desktop",path:prefix0.archive.path,expected_version:prefix0.archive.version,offset:want.offset,limit:want.raw_bytes};
store("offline-v9-current-binary-request",request);
const response=await tools.mcp__codex_apps__h_binary_read(request);
store("offline-v9-pending-binary-response",{request,response});
const raw=C.utf8(JSON.stringify(response));await blob(raw);
const next=JSON.parse(JSON.stringify(state0)),source=C.utf8(load("prior-offline-binary-step-source-v9"));
const sourceRow={path:base+"single-original-binary-step.js",bytes:source.length,sha256:C.sha256(source),git_sha:C.gitSha(source)};
if(!next.source_files.some(r=>r.path===sourceRow.path))next.source_files.push(sourceRow);
const row={path:base+"receipts/receipt-"+String(next.receipts.length).padStart(6,"0")+"-"+tag+"-"+String(want.index).padStart(6,"0")+"-binary.json",tag,index:want.index,transport_kind:"original_archive_binary_read",request,requested_paths:[request.path],bytes:raw.length,sha256:C.sha256(raw),git_sha:C.gitSha(raw),tool_error:response.isError===true,full_original_tool_response_preserved:true};
if(response.isError)row.acceptance="COMPLETE_TOOL_ERROR_NO_PREFIX_ADVANCE";
else{
  try{
    const decoded=response.structuredContent??A.strictJson(response.content[0].text);
    const accepted=B.acceptArchiveBinary(decoded,manifest,prefix0,next.hash_contexts[tag]);
    next.prefixes[tag]=accepted.prefix;next.hash_contexts[tag]=accepted.hashContext;
    row.acceptance="PASS_COMPLETE_FIXED_RAW_INTERVAL_AND_ENTIRE_PREFIX_HASH";row.accepted=accepted.accepted;
  }catch(error){row.acceptance="REFUSED_COMPLETE_RESPONSE";row.error=String(error);}
}
next.receipts.push(row);next.all_original_archive_bytes_complete=Object.values(next.prefixes).every(p=>p.complete);
await publish(next,raw,row);
store("offline-v9-pending-binary-response",null);
text({status:row.acceptance,head:load("offline-v7-head").head,tag,offset_before:prefix0.durable_prefix_bytes,offset_after:next.prefixes[tag].durable_prefix_bytes,tool_error:row.tool_error,error:row.error});
