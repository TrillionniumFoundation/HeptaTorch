async function runFixed1071DurableBatchNonNativeControls(U,T,G,C,CaptureFactory,createInvoker,programPin){
"use strict";const checks=[],observations=[],caseResults=[];
function need(v,s){if(!v)throw Error("NON_NATIVE durable batch control: "+s);checks.push(s);}
const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const specs=[
{name:"nine-successful-metadata",count:9},
{name:"single-large-metadata-keeps-original-limit",count:1,large:true},
{name:"returned-isError",count:12,errorAt:4},
{name:"metadata-throw-null",count:12,throwAt:4,thrown:null},
{name:"metadata-throw-undefined",count:12,throwAt:4,thrown:undefined},
{name:"metadata-throw-object-and-secondary-null",count:12,throwAt:4,thrown:{sentinel:"original"},createUnknownAt:3,createThrown:null},
{name:"metadata-isError-and-secondary-undefined",count:12,errorAt:4,createUnknownAt:3,createThrown:undefined},
{name:"unknown-create-after-eight-reads",count:12,createUnknownAt:3,createThrown:"NON_NATIVE_UNKNOWN_CREATE"},
{name:"isError-create-after-eight-reads",count:12,createErrorAt:3},
{name:"readback-missing-body-after-eight",count:12,readbackFailAt:3},
{name:"readback-throw-null-after-eight",count:12,readbackThrowAt:3},
{name:"checkpoint-ack-fails-after-eight",count:12,ackFailure:true},
{name:"forbidden-old-receipt",count:1,forbidden:true},
{name:"metadata-over16mib-before-read",count:1,oversize:true}
];
for(const spec of specs){
 const localChecks=checks.length,db=new Map(),meta=new Map(),trace=[],acks=[],storage=new Map();let reads=0,creates=0,originalCalls=0;
 const controller=createInvoker(U,T,G,C,CaptureFactory,{complete_program:programPin}),req=controller.requirements();
 const scope={schema:"heptatorch.Root.fixed1071.durable-batch-invocation.v1",execution_id:"fixed1071-durable-metadata-control-"+spec.name.toLowerCase(),authorization:req.authorization,source_publication:req.original_source_publication,batch_source_publication:"1111111111111111111111111111111111111111",START_publication:"2222222222222222222222222222222222222222",complete_profile:req.complete_original_profile,complete_original_observation:req.complete_original_Root02_observation,complete_program:programPin};
 const go={schema:"heptatorch.Root.fixed1071.durable-batch-GO.v1",status:"AUTHORIZE_ONE_NEW_DURABLE_SAVED_METADATA_COLLECTION",...scope,batch_events:8,batch_declared_bytes:2097152,capture_ascii_part_bytes:600000,largest_original_metadata_bytes:16777216,maximum_original_metadata_calls:4096,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_invocations_restarted:false,old_guard_cleared:false,old_capture_reconstructed:false,actual_payload_or_log_reads:0,native_or_Torch_executed:false};
 go.schema="heptatorch.Root.fixed1071.durable-batch-GO.v1";
 const goRaw=JSON.stringify(go)+"\n";scope.complete_GO=id(goRaw);db.set(scope.complete_GO.blob_sha,goRaw);
 const start={...scope,schema:"heptatorch.Root.fixed1071.durable-batch-START.v1",status:"START_ONE_NEW_DURABLE_SAVED_METADATA_COLLECTION",automatic_retry:false},startRaw=JSON.stringify(start)+"\n";
 scope.complete_START=id(startRaw);db.set(scope.complete_START.blob_sha,startRaw);
 const rows=[];for(let n=0;n<spec.count;n++){const raw=JSON.stringify({NON_NATIVE_CONTROL_ONLY:true,ordinal:n,text:spec.large?"x".repeat(2097152):"fixture-"+n})+"\n",p=id(raw);rows.push({p,raw});db.set(p.blob_sha,raw);meta.set(p.blob_sha,n);}
 if(spec.forbidden)rows[0].p={blob_sha:"c9524ed3a622ea546ef6f0f1388fa8bdac17e171",bytes:0,sha256:"0".repeat(64)};
 if(spec.oversize)rows[0].p={blob_sha:"b".repeat(40),bytes:16777217,sha256:"0".repeat(64)};
 const tools={
 async mcp__codex_apps__github_fetch_blob(args){
  const m=meta.has(args.blob_sha),record={kind:m?"metadata-GET":db.has(args.blob_sha)?"scope-or-journal-GET":"unknown-GET",blob_sha:args.blob_sha};trace.push(record);
  if(m){reads++;if(reads===spec.throwAt){record.throw_present=true;record.original_throw=spec.thrown;throw spec.thrown;}if(reads===spec.errorAt){const response={isError:true,content:[{type:"text",text:"NON_NATIVE_COMPLETE_ERROR_RESPONSE"}],structuredContent:{reason:"fixed mock failure",sentinel:[null,0,false]}};record.error_return=true;return response;}}
  if(!m&&creates===spec.readbackThrowAt&&trace[trace.length-2]?.kind==="CREATE"){record.throw_present=true;record.original_throw=null;throw null;}
  if(!m&&creates===spec.readbackFailAt&&trace[trace.length-2]?.kind==="CREATE")return{isError:false,structuredContent:{missing:true}};
  return{isError:false,structuredContent:{content:db.get(args.blob_sha)}};
 },
 async mcp__codex_apps__github_create_blob(args){
  creates++;const p=id(args.content);trace.push({kind:"CREATE",ordinal:creates,pin:p,whole_content_identity_only_in_trace:true});
  db.set(p.blob_sha,args.content);
  if(creates===spec.createUnknownAt)throw spec.createThrown;
  if(creates===spec.createErrorAt)return{isError:true,content:[{type:"text",text:"NON_NATIVE_UNKNOWN_CREATE_RESPONSE"}]};
  return{isError:false,structuredContent:{sha:p.blob_sha}};
 }};
 const state={get:k=>storage.get(k),set:(k,v)=>{storage.set(k,v);}};
 let preparedThrow={present:false,value:undefined},returnedRaw=null;
 const prepared={source_receipt:{source_publication:req.original_source_publication,complete_profile:req.complete_original_profile,original_Plan_admit_calls:0,original_CollectionJoin_calls:0,NON_NATIVE_FAKE_PREPARED_INTERFACE:true},
 async runActual(auth,read){originalCalls++;need(auth===req.original_authorization,spec.name+" retains original authorization");try{for(const row of rows){const raw=await read(row.p,"NON_NATIVE/"+meta.get(row.p.blob_sha));need(raw===row.raw,spec.name+" complete original metadata returned unchanged");}const value={status:"NON_NATIVE_FAKE_OPERATION_COMPLETED",count:rows.length,actual_native:false};returnedRaw=JSON.stringify(value)+"\n";return value;}catch(e){preparedThrow={present:true,value:e};throw e;}},
 getCompleteReturnRaw:()=>returnedRaw,getOriginalThrow:()=>preparedThrow,snapshot:()=>({terminal:{status:preparedThrow.present?"NON_NATIVE_FAKE_OPERATION_STOPPED":"NON_NATIVE_FAKE_OPERATION_COMPLETED"},actual_Plan_Join_Window_calls:0})};
 let result,thrown,present=false;
 try{result=await controller.invoke(prepared,tools,state,scope,async receipt=>{acks.push(receipt);trace.push({kind:"ACK",batch_kind:receipt.kind,manifest:receipt.complete_manifest});if(spec.ackFailure&&receipt.kind==="metadata")throw "NON_NATIVE_CHECKPOINT_ACK_THROW";return{status:"ACK_COMPLETE_DURABLE_BATCH",complete_manifest:receipt.complete_manifest};});}
 catch(e){thrown=e;present=true;}
 const snapshot=controller.snapshot();

 const expectedReads=spec.errorAt??spec.throwAt??((spec.createUnknownAt||spec.createErrorAt||spec.readbackFailAt||spec.readbackThrowAt||spec.ackFailure)?8:(spec.forbidden||spec.oversize)?0:spec.count);
 need(originalCalls===1,spec.name+" calls only the fake prepared interface once");
 need(reads===expectedReads&&snapshot.metadata_tool_calls===expectedReads,spec.name+" stops at exact original metadata boundary");
 need(snapshot.actual_original_calls===1,spec.name+" exact wrapper invocation count");
 need(trace.every(r=>r.kind!=="metadata-GET"||r.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"),spec.name+" no forbidden object requested");
 if(spec.throwAt)need(controller.originalThrown().present&&controller.originalThrown().value===spec.thrown,spec.name+" original throw including null or undefined remains exact");
 if(spec.errorAt)need(controller.originalThrown().present&&controller.originalThrown().value instanceof Error&&controller.originalThrown().value.message.startsWith("Complete immutable saved metadata body unavailable:"),spec.name+" original isError rejection message retained");
 if(spec.createUnknownAt||spec.createErrorAt){need(present&&snapshot.storage_blocked&&creates===(spec.createUnknownAt??spec.createErrorAt),spec.name+" unknown write stops every later write");need(snapshot.active_publication.status.startsWith("UNKNOWN_CREATE"),spec.name+" complete uncertain publication remains inspectable");}
 if(spec.readbackFailAt||spec.readbackThrowAt){need(present&&snapshot.storage_blocked&&creates===3,spec.name+" confirmed create readback failure stops");need(snapshot.active_publication.wanted.blob_sha===trace.find(r=>r.kind==="CREATE"&&r.ordinal===3).pin.blob_sha,spec.name+" exact pending journal identity retained");}
 if(spec.ackFailure)need(present&&snapshot.storage_blocked&&snapshot.complete_durable_batch_receipts.length===2,spec.name+" unacknowledged durable batch forbids next request");
 if((spec.throwAt||spec.errorAt)&&(spec.createUnknownAt||spec.createErrorAt))need(present&&thrown===controller.originalThrown().value&&snapshot.complete_secondary_observations.length>0,spec.name+" persistence secondary does not replace primary");
 let observedMetadata=0,rangeNext=0;
 function restoreRecord(snap){
  const p=snap.complete_events[0].complete_value;let root=C.unpack(p.complete_value);
  const at=path=>{let v=root;for(const key of path)v=v[key];return v;};
  const put=(path,v)=>{if(!path.length)root=v;else at(path.slice(0,-1))[path[path.length-1]]=v;};
  for(const ref of p.complete_string_references){const v=snap.complete_string_vault[ref.vault_index];need(same(U.identity(v.complete_text),v.identity)||U.identity(v.complete_text).sha256===v.identity.sha256,spec.name+" full string-vault identity");put(ref.path,v.complete_text);}
  for(const ref of p.complete_numeric_bit_paths){const b=new Uint8Array(8);for(let k=0;k<8;k++)b[k]=parseInt(ref.binary64_bits.slice(k*2,k*2+2),16);put(ref.path,new DataView(b.buffer).getFloat64(0,false));}
  for(const ref of p.complete_reference_paths)put(ref.path,at(ref.target));return root;
 }
 let prior=null;
 for(const r of snapshot.complete_durable_batch_receipts){
  const raw=db.get(r.complete_manifest.blob_sha);need(same(id(raw),r.complete_manifest),spec.name+" whole durable manifest identity");
  const m=JSON.parse(raw);need((prior===null&&m.complete_previous_manifest===null)||same(m.complete_previous_manifest,prior),spec.name+" full checkpoint chain");
  let text="",offset=0;for(const part of m.complete_parts){const q=db.get(part.complete_piece.blob_sha);need(typeof q==="string"&&same(id(q),part.complete_piece)&&q.length<=600000&&part.start===offset&&part.end_exclusive===offset+q.length,spec.name+" complete bounded durable piece");text+=q;offset+=q.length;}
  need(same(id(text),m.complete_capture),spec.name+" entire original capture reassembled exactly");
  const snap=C.parse(text);need(snap.original_fallback_ordinals.length===0&&snap.complete_events.length===1,spec.name+" original Error-aware capture complete");
  if(r.kind==="metadata"){
   const packet=restoreRecord(snap),events=packet.complete_original_events;need(events.length<=8&&events[0].ordinal===rangeNext,spec.name+" bounded contiguous batch event range");
   for(const e of events){need(e.ordinal===rangeNext++,spec.name+" exact global event ordering");if(e.returned&&e.complete_original_return?.structuredContent?.content!==undefined)need(e.complete_original_return.structuredContent.content===db.get(e.pin.blob_sha),spec.name+" entire original returned metadata body preserved");observedMetadata++;}
   need(events.length===r.metadata_range.count,spec.name+" exact manifest population");
  }
  prior=r.complete_manifest;
 }
 if(!present){need(result.complete_original_tool_responses_remotely_captured===true&&observedMetadata===reads,spec.name+" every original metadata result durable before successful wrapper return");need(result.whole_project_status==="HOLD"&&!result.numerical_qualification&&!result.native_or_Torch_executed,spec.name+" no native or numerical promotion");}
 if(spec.name==="nine-successful-metadata"){const ranges=snapshot.complete_durable_batch_receipts.filter(x=>x.kind==="metadata").map(x=>x.metadata_range.count);need(JSON.stringify(ranges)==="[8,1]","nine reads form exact eight plus one durable batches");const next=trace.findIndex(x=>x.kind==="metadata-GET"&&x.blob_sha===rows[8].p.blob_sha),ack=trace.findIndex(x=>x.kind==="ACK"&&x.batch_kind==="metadata");need(ack>=0&&ack<next,"first full durable metadata checkpoint acknowledged before ninth request");}
 if(spec.large)need(snapshot.complete_durable_batch_receipts.find(x=>x.kind==="metadata").complete_capture.bytes>2097152,"single allowed original metadata above batch byte target is split, not refused or truncated");
 const before=trace.length;let duplicateRejected=false;
 try{await controller.invoke(prepared,tools,state,scope,async()=>{throw "must never enter";});}catch(e){duplicateRejected=e instanceof Error&&e.message.includes("one invocation");}
 need(duplicateRejected&&trace.length===before&&originalCalls===1,spec.name+" duplicate invocation refused before tools");
 caseResults.push({name:spec.name,checks:checks.length-localChecks,metadata_calls:reads,fake_original_calls:originalCalls,journal_creates:creates,durable_manifests:snapshot.complete_durable_batch_receipts.length,checkpoint_acknowledgments:snapshot.checkpoint_notifications,wrapper_threw:present,original_throw_present:controller.originalThrown().present,metadata_results_durably_reassembled:observedMetadata,actual_tools:0,actual_Plan_Join_Window_calls:0});
 observations.push({name:spec.name,complete_mock_trace:trace,complete_local_snapshot:snapshot,complete_wrapper_return:result,complete_wrapper_throw:{present,value:thrown},complete_mock_journal_raws_not_in_report:true,exact_mock_journal_bytes_reconstructed_and_checked_from_fixed_control_source:true});
}
const summary={schema:"heptatorch.Root.fixed1071.durable-batch-NON_NATIVE-controls.v1",status:"PASS_NON_NATIVE_BOUNDED_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,cases:caseResults,case_count:specs.length,actual_tools:0,actual_plan_join_window_calls:0,actual_payload_or_log_reads:0,actual_STARTs:0,refs_written:false,numerical_or_native_qualification:false,whole_project_status:"HOLD"};
return{summary,complete_observations:observations};
}
