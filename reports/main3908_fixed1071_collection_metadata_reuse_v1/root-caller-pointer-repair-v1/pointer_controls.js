async function runMetadataPointerControls43(D){
"use strict";
const {U,T,G,J,C,CF,freeze,makeIO,beforeSource,afterSource}=D;
const full=s=>({blob_sha:G(s),...U.identity(s)}),render=v=>JSON.stringify(v,null,2)+"\n";
const checks=[],runs=[];
function need(v,m){checks.push({name:m,passed:!!v});if(!v)throw Error("metadata pointer regression: "+m);}
async function run(source,old,mode){
 const st=new Map(),blobs=new Map(),treeFiles=new Map(),calls=[],commits=[],pointerWrites=[];let commitOrdinal=0,previousManifest=null;
 const state={get:k=>st.get(k),set:(k,v)=>st.set(k,v)},putRaw=s=>{const p=full(s);blobs.set(p.blob_sha,s);return p;};
 state.set("dev_head","1".repeat(40));state.set("dev_tree","2".repeat(40));state.set("branch","source-only-fixture");
 const sourcePublication="aabdc5b41106f99af0b82ffc8079a58cca49e3a5",dummy=putRaw("source-only-required-pin\n");
 const fakeTools={
  mcp__codex_apps__github_fetch_blob:async p=>{calls.push({operation:"GET",blob_sha:p.blob_sha});return blobs.has(p.blob_sha)?{structuredContent:{content:blobs.get(p.blob_sha),sha:p.blob_sha}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};},
  mcp__codex_apps__github_create_blob:async p=>{const q=putRaw(p.content);calls.push({operation:"CREATE",complete_pin:q});return{structuredContent:{sha:q.blob_sha}};}
 };
 const same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function mockPublish(p){
  if(p.parent!==state.get("dev_head")||p.parent_tree!==state.get("dev_tree"))throw Error("fixture exact parent CAS failed");
  const changes=[];
  for(const row of p.files){
   const present=treeFiles.get(row.path);
   if(present&&!same(present,row)){
    if(!row.before||!same(row.before,present))throw Error("fixture exact mutable path beforeimage mismatch");
   }else if(!present&&row.before)throw Error("fixture beforeimage unexpectedly absent");
   if(p.require_all_paths_new&&present&&!same(present,row))throw Error("fixture new path constraint");
   if(!blobs.has(row.blob_sha)||!same(full(blobs.get(row.blob_sha)),row))throw Error("fixture publisher requires whole immutable body");
   changes.push({path:row.path,...full(blobs.get(row.blob_sha))});
   if(row.path.endsWith("/journal/current-prefix.json"))pointerWrites.push({path:row.path,after:full(blobs.get(row.blob_sha)),before:row.before??null});
  }
  changes.forEach(r=>treeFiles.set(r.path,r));commitOrdinal++;
  const parent=p.parent,commit=G(render({fixture_commit:commitOrdinal,parent,changes})),tree=G(render(Array.from(treeFiles.values())));
  state.set("dev_head",commit);state.set("dev_tree",tree);
  const output={commit,tree,parent,complete_roster:changes,classification:"SOURCE_ONLY_FAKE_REF"};
  commits.push({ordinal:commitOrdinal,label:p.capture_namespace,commit,files:changes.length});return output;
 }
 const snapshot={schema:"source-only-complete-snapshot.v1",phase:"NOT_STARTED",metadata_tool_calls:0,logical_preload_deliveries:0,borrowed_metadata_deliveries:0,validation_cache_deliveries:0,saved_journal_storage_reads:0,actual_original_calls:0};
 const req={authorization:"ROOT_REVIEWED_FIXED1071_REUSE_DURABLE_METADATA_V1",batch_events:8,batch_declared_bytes:2097152,capture_ascii_part_bytes:600000,maximum_original_metadata_calls:4096,original_source_publication:"2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617",complete_original_profile:dummy,complete_original_Root02_observation:dummy,complete_program:dummy,complete_saved_cache_input:dummy,complete_cache_program:dummy,largest_original_metadata_bytes:16777216,maximum_logical_preload_deliveries:4096,maximum_validation_cache_deliveries:4096,cache_unique_byte_limit:67108864};
 const prepared={requirements:()=>req,source_receipt:{schema:"source-only-prepared.v1",complete_fixture:dummy},snapshot:()=>snapshot,runActual:async(scope,_,__,onCheckpoint)=>{
  snapshot.phase="SOURCE_ONLY_THREE_BATCHES";
  for(let i=0;i<3;i++){
   const raw=render({schema:"source-only-distinct-batch.v1",ordinal:i,complete_value:{empty:"",zero:0,explicit_null:null,values:[i,"original fixture bytes"]}}),piece=putRaw(raw),kind=i===0?"authorization":i===1?"saved-input-custody":"final-outcome";
   const manifest={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-batch.v1",execution_id:scope.execution_id,ordinal:i,kind,complete_GO:scope.complete_GO,complete_START:scope.complete_START,source_publication:scope.source_publication,batch_source_publication:sourcePublication,complete_previous_manifest:i===1&&mode==="bad-chain"?dummy:previousManifest,complete_capture:piece,logical_delivery_range:{start:i,end_exclusive:i},all_capture_parts_whole_readback_verified:true,borrowed_responses_claimed_as_fresh:false,complete_parts:[{ordinal:0,start:0,end_exclusive:piece.bytes,complete_piece:piece}]};
   const mp=putRaw(render(manifest)),receipt={ordinal:i,kind,complete_manifest:mp,complete_capture:piece,logical_delivery_range:manifest.logical_delivery_range};
   if(i===1&&mode==="foreign-pointer"){
    const pointerPath=Array.from(treeFiles.keys()).find(p=>p.endsWith("/journal/current-prefix.json"));
    treeFiles.set(pointerPath,{path:pointerPath,...putRaw("independent foreign current pointer\n")});
   }
   const ack=await onCheckpoint(receipt);if(ack.status!=="ACK_COMPLETE_DURABLE_BATCH"||!same(ack.complete_manifest,mp))throw Error("fixture exact ACK required");
   previousManifest=mp;
  }
  snapshot.phase="SOURCE_ONLY_COMPLETE";return{status:"PASS_SOURCE_ONLY_POINTER_REGRESSION",fixture_batches:3,native_or_Torch_executed:false};
 }};
 const readSource=async()=>{throw Error("fixture SOURCE loader must not dispatch");};readSource.mockPrepared=prepared;
 const fixturePrepare='async function prepareFixed1071DurableMetadataReuseSource(input,readSource){return readSource.mockPrepared;}';
 const fn=new Function(source+";return "+(old?"executeFixed1071MetadataReuse42":"executeFixed1071MetadataReuse43")+";")();
 let result,throwValue,thrown=false;try{result=await fn({U,T,G,J,C,CF,tools:fakeTools,state,freeze,makeIO,publish:mockPublish,readSource,prepareSource:fixturePrepare,fixedInput:{schema:"source-only-fixture"},sourcePublication,callerPin:full(source)});}catch(e){thrown=true;throwValue=e;}
 const namespace=old?"MetadataActual42":"MetadataActual43";
 const primary=state.get(namespace+":CompletePrimary"),completeRootFailure=state.get(namespace+":CompleteRootFailure"),io=state.get(namespace+":Freeze:IO");
 return{mode,old,source:full(source),result,thrown,complete_thrown_value:throwValue,complete_primary_capture:primary,complete_Root_failure_capture:completeRootFailure,pointerWrites,commits,calls,final_tree:Array.from(treeFiles.values()),complete_IO:io,real_network_calls:0,real_refs_written:0};
}
runs.push(await run(beforeSource,true,"original"));
need(runs[0].result?.status==="THROWN_OR_UNKNOWN_ACTUAL_METADATA_REUSE"&&runs[0].result.complete_durable_batches===1,"original caller reproduces duplicate-label failure after first ACK");
need(runs[0].complete_primary_capture.raw.includes("same complete publication label"),"original observed failure cause reproduced");
runs.push(await run(afterSource,false,"fixed"));
need(runs[1].result?.status==="PASS_SOURCE_ONLY_POINTER_REGRESSION"&&runs[1].result.complete_durable_batches===3,"repaired exact caller completes three distinct checkpoints");
need(runs[1].pointerWrites.length===3&&runs[1].pointerWrites[0].before===null&&runs[1].pointerWrites.slice(1).every((r,i)=>r.before.blob_sha===runs[1].pointerWrites[i].after.blob_sha),"mutable current pointer uses exact preceding complete beforeimage");
need(runs[1].final_tree.filter(r=>/\/journal\/pointers\/batch-\d{4}\.json$/.test(r.path)).length===3,"all three immutable pointer versions retained");
need(runs[1].complete_IO.quarantined===false&&runs[1].complete_IO.unknown_creates.length===0,"corrected complete IO finishes without quarantine");
runs.push(await run(afterSource,false,"bad-chain"));
need(runs[2].result?.status==="THROWN_OR_UNKNOWN_ACTUAL_METADATA_REUSE"&&runs[2].result.complete_durable_batches===1,"wrong manifest predecessor remains rejected before second ACK");
need(runs[2].complete_primary_capture.raw.includes("entire contiguous manifest chain"),"manifest chain rejection is exact");
runs.push(await run(afterSource,false,"foreign-pointer"));
need(runs[3].result?.status==="THROWN_OR_UNKNOWN_ACTUAL_METADATA_REUSE"&&runs[3].result.complete_durable_batches===1,"independently changed current pointer is rejected");
need(runs[3].complete_primary_capture.raw.includes("fixture exact mutable path beforeimage mismatch"),"original full beforeimage protection remains effective");
return{schema:"heptatorch.Root.fixed1071.mutable-prefix-label-regression.v1",status:"PASS_SOURCE_ONLY",checks,runs,real_network_calls:0,real_refs_written:0,native_or_Torch_executed:false,full_rewrite_qualified:false};
}
