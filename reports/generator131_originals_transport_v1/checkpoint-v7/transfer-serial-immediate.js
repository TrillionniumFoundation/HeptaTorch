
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
    {path:base+"state.json",mode:"100644",type:"blob",sha:stateSha}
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
let state=load("offline-v7-state");
C.need(state&&state.schema==="heptatorch.original131.git-direct-transport.v7","complete explicitly initialized state");
const manifest=load("offline-fixed-text-manifest-v1");
C.need(C.sha256(C.unb64(load("offline-fixed-text-manifest-raw-v1")))===state.fixed_manifest_sha256,"whole immutable shard manifest");
const fatal=[];
for(let round=0;round<4;round++){
  const requests=[];
  for(const tag of ["original96","remaining35"]){
    const p=state.prefixes[tag];if(p.complete)continue;
    const n=load("offline-v7-count-"+tag)||4;
    const paths=manifest.shards.filter(r=>r.tag===tag&&r.index>=p.next_text_shard&&r.index<p.next_text_shard+n).map(r=>r.path);
    C.need(paths.length>0&&paths.length<=4,"bounded next complete shard batch");
    requests.push({tag,index:p.next_text_shard,paths});
  }
  if(!requests.length)break;
  const returned=[];
  for(let i=0;i<requests.length;i++){
    const requestNow=requests[i];
    let result;
    try{
      const response=await tools.mcp__codex_apps__h_read_multiple_files({host:"desktop",paths:requestNow.paths,max_file_bytes:65536,max_response_bytes:262144});
      const item={request:requestNow,response};store("offline-v7-pending-response-"+requestNow.tag,item);
      result={status:"fulfilled",value:item};
    }catch(reason){result={status:"rejected",reason};}
    returned.push(result);store("offline-v7-last-complete-round",returned);if(result.status!=="fulfilled"){fatal.push({request:requests[i],reason:String(result.reason),outcome:"NO_COMPLETE_RESPONSE_NOT_RETRIED"});continue;}
    const {request,response}=result.value;
    const raw=C.utf8(JSON.stringify(response)),row={path:base+"receipts/receipt-"+String(state.receipts.length).padStart(6,"0")+"-"+request.tag+"-"+String(request.index).padStart(6,"0")+".json",tag:request.tag,index:request.index,requested_paths:request.paths,bytes:raw.length,sha256:C.sha256(raw),git_sha:C.gitSha(raw),tool_error:response.isError===true,full_original_tool_response_preserved:true};
    const next=JSON.parse(JSON.stringify(state));
    if(response.isError===true){
      row.acceptance="COMPLETE_TOOL_ERROR_NO_PREFIX_ADVANCE";
      if(request.paths.length>1)store("offline-v7-count-"+request.tag,Math.max(1,Math.floor(request.paths.length/2)));
      else fatal.push({request,outcome:"COMPLETE_SINGLE_FILE_TOOL_ERROR_NOT_RETRIED"});
    }else{
      try{
        C.need(response.content.length===1&&response.content[0].type==="text","one entire original H text result");
        const decoded=A.strictJson(response.content[0].text);
        const accepted=A.acceptShards(decoded,manifest,next.prefixes[request.tag],next.hash_contexts[request.tag],4);
        next.prefixes[request.tag]=accepted.prefix;next.hash_contexts[request.tag]=accepted.hashContext;
        row.acceptance="PASS_COMPLETE_FIXED_SHARDS_AND_ENTIRE_PREFIX_HASH";row.accepted=accepted.accepted;
      }catch(error){row.acceptance="REFUSED_COMPLETE_RESPONSE";row.error=String(error);fatal.push({request,outcome:"SEMANTIC_REFUSAL_NOT_RETRIED",error:String(error)});}
    }
    next.receipts.push(row);
    next.all_original_archive_bytes_complete=Object.values(next.prefixes).every(p=>p.complete);
    await publish(next,raw,row);state=next;store("offline-v7-pending-response-"+request.tag,null);
  }
  if(fatal.length)break;
}
store("offline-v7-stop-reasons",fatal);
text({status:fatal.length?"STOPPED_AFTER_PRESERVING_COMPLETE_RESPONSES":"BOUNDED_TRANSPORT_BATCH_FINISHED",head:load("offline-v7-head").head,reasons:fatal,all_original_archive_bytes_complete:state.all_original_archive_bytes_complete});
