async function exerciseFixed1071MetadataReuseNonNative(input,capture){
"use strict";
const U=new Function(input.complete_identity_source)(),T=new Function(input.complete_utf8_source+";return createStrictUtf8();")(),G=new Function(input.complete_git_source+";return createReceiptGitBlobIdentity;")()(T),J=new Function(input.complete_json_source)();
const C=new Function(input.complete_envelope_source+";return createDptrMetadataCaptureCodec;")()(U,J),Capture=new Function(input.complete_capture_source+";return createFixed1071RootErrorAwareCapture;")();
const Make=new Function(input.complete_invoker_source+";return createFixed1071DurableMetadataReuseInvoker;")(),CacheMake=new Function(input.complete_cache_source+";return createFixed1071SavedMetadataReuse;")();
const pin=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const cacheInput=JSON.parse(input.complete_cache_input_raw),programPin=pin(input.complete_invoker_source),cachePin=pin(input.complete_cache_source),cacheInputPin=pin(input.complete_cache_input_raw);
const observations=[],checks=[],diagnostics=[];
function need(v,s){if(!v)throw Error("NON_NATIVE fixed1071 reuse control: "+s);checks.push(s);}
function reject(operation,label){let threw=false,error;try{operation();}catch(e){threw=true;error=e;}need(threw,label+" rejected");diagnostics.push({scenario:"NON_NATIVE rejection "+label,complete_source_control_capture:captured({original_thrown_value:error})});return error;}
function captured(value){const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});cap.required("NON_NATIVE.control",value);return C.render(C.pack(cap.snapshot()));}
try{
const actualCache=CacheMake(U,T,G,C,J,cacheInput),word={empty:undefined,negative_zero:-0,unsafe:9007199254740993n,decimal:0.1,text:"SOURCE_ONLY_".repeat(600)};word.alias=word.text;word.self=word;
const portable=captured(word),restored=actualCache.restoreCapture(portable).value;
need(restored.empty===undefined&&Object.is(restored.negative_zero,-0)&&restored.unsafe===9007199254740993n&&Object.is(restored.decimal,0.1),"typed undefined negative zero bigint and exact binary64 roundtrip");
need(restored.text===word.text&&restored.alias===word.text&&restored.self===restored,"complete vault text and object reference restored");
const broken=C.parse(portable);broken.complete_string_vault[0].complete_text+="changed";
reject(()=>actualCache.restoreCapture(C.render(C.pack(broken))),"whole original vault identity");
const missing=C.parse(portable);missing.complete_events[0].complete_value.complete_string_references[0].vault_index=99;
reject(()=>actualCache.restoreCapture(C.render(C.pack(missing))),"missing complete string reference");
const number=C.parse(portable);number.complete_events[0].complete_value.complete_numeric_bit_paths[0].binary64_bits="bad";
reject(()=>actualCache.restoreCapture(C.render(C.pack(number))),"malformed complete numeric bit path");
const original=actualCache.restoreCapture(input.complete_saved_last_capture_raw);
need(original.kind==="Root.fixed1071.metadata"&&original.value.complete_original_events.length===5,"existing complete Root03 last metadata format");
need(original.value.complete_original_events.slice(0,4).every(e=>e.whole_identity_verified===true&&e.complete_original_return.isError===false)&&original.value.complete_original_events[4].complete_original_return.isError===true,"four exact saved successes and one untouched original failure");
need(C.render(C.pack(original.value.complete_original_events[4]))===C.render(C.pack(JSON.parse(cacheInput.complete_root03_assessment_raw).complete_original_failing_tool_event)),"entire original failed SDK event restored without replacement");
const bodyStart=input.complete_cache_source.indexOf("function resultBody(event){"),bodyEnd=input.complete_cache_source.indexOf("\nasync function importJournal(",bodyStart);
need(bodyStart>=0&&bodyEnd>bodyStart,"actual source success predicate exact unique slice");
const bodySource=input.complete_cache_source.slice(bodyStart,bodyEnd);
const body=new Function("need","verify","REPO",bodySource+";return resultBody;")((v,s)=>{if(!v)throw Error(s);},(raw,p)=>{if(JSON.stringify(pin(raw))!==JSON.stringify(bare(p)))throw Error("whole source predicate identity");return raw;},"TrillionniumFoundation/HeptaTorch");
for(const e of original.value.complete_original_events.slice(0,4))need(body(e)===e.complete_original_return.structuredContent.content,"real saved success body source predicate "+e.ordinal);
reject(()=>body(original.value.complete_original_events[4]),"original isError never reusable");
const forged=JSON.parse(JSON.stringify(original.value.complete_original_events[0]));forged.complete_request.blob_sha="0".repeat(40);
reject(()=>body(forged),"wrong original SDK request");
const changed=JSON.parse(JSON.stringify(original.value.complete_original_events[0]));changed.complete_original_return.structuredContent.content+=" ";
reject(()=>body(changed),"changed complete original raw body");
const scenarios=[
 "borrowed-and-fresh-then-cache-validation","all-borrowed","two-bounded-batches",
 "fresh-isError","fresh-null-throw","fresh-undefined-throw","fresh-wrong-body",
 "saved-read-isError","saved-read-null-throw","saved-read-undefined-throw",
 "unknown-CREATE-response","unknown-CREATE-null-throw","unknown-CREATE-undefined-throw",
 "failed-journal-readback","failed-checkpoint-ack","primary-null-secondary-undefined",
 "original-validator-null-throw","original-validator-undefined-throw",
 "duplicate-factory-invocation","preexisting-independent-guard","wrong-GO-cache-pin","wrong-GO-prior-ledger","forbidden-unresolved-pin"
];
for(const scenario of scenarios){
 const data=Array.from({length:scenario==="two-bounded-batches"?9:2},(_,i)=>JSON.stringify({schema:"NON_NATIVE_ONLY_METADATA",i,raw_decimal_token:"9007199254740993"})+"\n"),pins=data.map(pin);
 const saved=new Map(),durable=new Set(),storage=new Map(),states=new Map(),requests=[],events=[];
 let imported=false,ready=false,originalCalls=0,networkDuringValidation=0,claimSets=0,checkpoints=0,created=0,metadataFetched=0,readbackFaultUsed=false,claimedAtFirstMetadata=false;
 const borrowCount=scenario==="all-borrowed"?data.length:1;
 for(let i=0;i<borrowCount;i++)saved.set(pins[i].blob_sha,{raw:data[i],pin:pins[i],complete_origins:[{kind:"NON_NATIVE_BORROWED_TAPE",original_tool_return_relabelled_as_fresh:false}]});
 let core,scope;
 const FakeCache=()=>({
  importJournal:async(auth,readSaved,ack)=>{events.push("import");if(scenario.startsWith("saved-read-"))await readSaved(pin("NON_NATIVE_SAVED_JOURNAL"),"NON_NATIVE-saved-journal");imported=true;return{schema:"NON_NATIVE_IMPORT_INTERFACE_RESULT",original_Join_calls:0};},
  importSupplemental:async(auth,rows)=>{need(imported&&Array.isArray(rows)&&rows.length===0,"NON_NATIVE explicit empty prior journal list "+scenario);events.push("prior-journals");return{schema:"NON_NATIVE_PRIOR_JOURNAL_INTERFACE_RESULT",actual_import:false};},
  lookup:p=>saved.get(p.blob_sha)||null,
  acceptFresh:(p,raw,origin)=>{saved.set(p.blob_sha,{raw,pin:p,complete_origins:[origin]});},
  markFreshDurable:(ordinal,p)=>{durable.add(ordinal);events.push("durable-fresh/"+ordinal);},
  prefetch:async(auth,read)=>{need(imported,"NON_NATIVE import before preload "+scenario);events.push("prefetch");for(let i=0;i<data.length;i++)await read(pins[i],"NON_NATIVE-preload/"+i);ready=true;return{schema:"NON_NATIVE_COMPLETE_PRELOAD_INTERFACE_RESULT",original_Plan_admit_calls:0,original_Join_calls:0};},
  readForValidation:(p,role)=>{need(ready,"NON_NATIVE all metadata ready before validator "+scenario);const row=saved.get(p.blob_sha);need(row,"NON_NATIVE no missing validation raw "+scenario);for(const origin of row.complete_origins)if(origin.kind==="CURRENT_SCOPE_FRESH_SDK_RESPONSE")need(durable.has(origin.logical_delivery_ordinal),"NON_NATIVE fresh durable before validator "+scenario);return row.raw;},
  summary:()=>({schema:"NON_NATIVE_CACHE_INTERFACE_SUMMARY",ready,imported,cache:size(),validation_is_mock:true})
 });
 function size(){return saved.size;}
 const sourceReceipt={source_publication:"2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617",complete_profile:cacheInput.complete_original_profile,original_Plan_admit_calls:0,original_CollectionJoin_calls:0};
 const prepared={source_receipt:sourceReceipt,runActual:async(auth,read)=>{originalCalls++;events.push("mock-validator-enter");need(ready,"NON_NATIVE validator cannot precede full cache "+scenario);const before=metadataFetched;for(const p of pins)await read(p,"NON_NATIVE-validation");networkDuringValidation+=metadataFetched-before;if(scenario==="original-validator-null-throw")throw null;if(scenario==="original-validator-undefined-throw")throw undefined;return{status:"NON_NATIVE_MOCK_VALIDATOR_RETURN",actual_collection_called:false};},snapshot:()=>({schema:"NON_NATIVE_PREPARED_SNAPSHOT",terminal:null,actual_collection_called:false}),getOriginalThrow:()=>({threw:false,value:undefined}),getCompleteReturnRaw:()=>null};
 const sourceBinding={complete_program:programPin,complete_cache_program:cachePin,complete_saved_cache_input:cacheInputPin,parseJSON:J};
 core=Make(U,T,G,C,Capture,sourceBinding,FakeCache,cacheInput);
 const req=core.requirements();
 scope={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-invocation.v1",execution_id:"fixed1071-reused-metadata-non-native-"+scenario.toLowerCase(),authorization:req.authorization,source_publication:req.original_source_publication,batch_source_publication:"1".repeat(40),START_publication:"2".repeat(40),complete_profile:req.complete_original_profile,complete_original_observation:req.complete_original_Root02_observation,complete_program:programPin,complete_saved_cache_input:cacheInputPin,complete_cache_program:cachePin,original_Root03_publication:cacheInput.original_Root03_publication,original_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_restarted:false,complete_prior_reuse_journals:[]};
 const go={...scope,schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-GO.v1",status:"AUTHORIZE_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION",batch_events:8,batch_declared_bytes:2097152,capture_ascii_part_bytes:600000,largest_original_metadata_bytes:16777216,maximum_original_metadata_calls:4096,old_Root01_status:"UNKNOWN",old_Root02_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_invocations_restarted:false,old_guard_cleared:false,old_capture_reconstructed:false,actual_payload_or_log_reads:0,native_or_Torch_executed:false,borrowed_responses_claimed_as_fresh:false,all_metadata_required_before_original_validation:true,NON_NATIVE_ONLY:true};
 if(scenario==="wrong-GO-cache-pin")go.complete_cache_program={...cachePin,sha256:"0".repeat(64)};
 if(scenario==="wrong-GO-prior-ledger")go.complete_prior_reuse_journals=[{original_publication:"3".repeat(40),complete_ledger:cacheInputPin}];
 const goRaw=JSON.stringify(go)+"\n";scope.complete_GO=pin(goRaw);storage.set(scope.complete_GO.blob_sha,goRaw);
 const start={...scope,schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-START.v1",status:"START_ONE_NEW_DURABLE_METADATA_REUSE_COLLECTION",automatic_retry:false,NON_NATIVE_ONLY:true},startRaw=JSON.stringify(start)+"\n";scope.complete_START=pin(startRaw);storage.set(scope.complete_START.blob_sha,startRaw);
 if(scenario==="forbidden-unresolved-pin")scope.complete_GO={...scope.complete_GO,blob_sha:"c9524ed3a622ea546ef6f0f1388fa8bdac17e171"};
 const state={get:k=>states.get(k),set:(k,v)=>{claimSets++;states.set(k,v);}};
 if(scenario==="preexisting-independent-guard")states.set("Fixed1071DurableMetadataReuse:"+scope.execution_id+":issued",{old:true});
 const sdk=raw=>({content:[{type:"text",text:"NON_NATIVE mock response"}],structuredContent:{content:raw},isError:false});
 const tools={
  mcp__codex_apps__github_fetch_blob:async request=>{
   requests.push({kind:"GET",request});
   if(storage.has(request.blob_sha)){
    if(scenario==="failed-journal-readback"&&!readbackFaultUsed&&request.blob_sha!==scope.complete_GO.blob_sha&&request.blob_sha!==scope.complete_START.blob_sha){readbackFaultUsed=true;return{structuredContent:{content:"wrong"},isError:false};}
    return sdk(storage.get(request.blob_sha));
   }
   if(request.blob_sha===pin("NON_NATIVE_SAVED_JOURNAL").blob_sha){if(scenario==="saved-read-null-throw")throw null;if(scenario==="saved-read-undefined-throw")throw undefined;return{content:[{type:"text",text:"NON_NATIVE saved read fail"}],structuredContent:{error_code:"UNKNOWN"},isError:true};}
   const i=pins.findIndex(p=>p.blob_sha===request.blob_sha);need(i>=0,"NON_NATIVE no unplanned raw request "+scenario);metadataFetched++;claimedAtFirstMetadata=claimSets===1;
   if(scenario==="fresh-null-throw"||scenario==="primary-null-secondary-undefined")throw null;
   if(scenario==="fresh-undefined-throw")throw undefined;
   if(scenario==="fresh-isError")return{content:[{type:"text",text:"NON_NATIVE Action failed"}],structuredContent:{error_code:"UNKNOWN"},isError:true};
   return sdk(scenario==="fresh-wrong-body"?data[i]+"bad":data[i]);
  },
  mcp__codex_apps__github_create_blob:async request=>{
   created++;requests.push({kind:"CREATE",request:{repository_full_name:request.repository_full_name,encoding:request.encoding,complete_content:pin(request.content)}});
   if(scenario==="unknown-CREATE-response")return{structuredContent:{error_code:"UNKNOWN"},isError:true};
   if(scenario==="unknown-CREATE-null-throw")throw null;
   if(scenario==="unknown-CREATE-undefined-throw")throw undefined;
   if(scenario==="primary-null-secondary-undefined"&&request.content.includes("fresh-tool-throw"))throw undefined;
   const p=pin(request.content);storage.set(p.blob_sha,request.content);return{structuredContent:{sha:p.blob_sha},isError:false};
  }
 };
 const checkpoint=async receipt=>{checkpoints++;events.push("checkpoint/"+receipt.kind);if(scenario==="failed-checkpoint-ack")return{status:"NON_NATIVE_WRONG_ACK"};return{status:"ACK_COMPLETE_DURABLE_BATCH",complete_manifest:receipt.complete_manifest};};
 let result,thrown=false,thrownValue;
 try{result=await core.invoke(prepared,tools,state,scope,checkpoint);}catch(e){thrown=true;thrownValue=e;}
 const snap=core.snapshot();
 diagnostics.push({scenario,complete_source_control_capture:captured({result_present:result!==undefined,result,thrown,complete_original_thrown_value:thrownValue,complete_invoker_snapshot:snap,complete_mock_requests:requests,complete_mock_stored_texts:[...storage.entries()].map(([blob_sha,raw])=>({blob_sha,complete_raw:raw}))})});
 need(networkDuringValidation===0,"NON_NATIVE original validator has zero network "+scenario);
 need(requests.every(r=>r.request.repository_full_name==="TrillionniumFoundation/HeptaTorch"),"NON_NATIVE exact request repository "+scenario);
 need(requests.filter(r=>r.kind==="GET"&&pins.slice(0,borrowCount).some(p=>p.blob_sha===r.request.blob_sha)).length===0,"NON_NATIVE no fresh GET for borrowed metadata "+scenario);
 if(["borrowed-and-fresh-then-cache-validation","all-borrowed","two-bounded-batches","duplicate-factory-invocation"].includes(scenario)){
  need(!thrown&&result.status==="NON_NATIVE_MOCK_VALIDATOR_RETURN"&&originalCalls===1&&result.metadata_tool_calls===data.length-borrowCount&&result.borrowed_metadata_deliveries===borrowCount&&result.logical_preload_deliveries===data.length,"NON_NATIVE separate complete fresh/borrowed counts "+scenario);
  need(result.validation_cache_deliveries===data.length&&result.old_Root03_status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&result.borrowed_responses_claimed_as_fresh===false,"NON_NATIVE exact cache validation and original failure preserved "+scenario);
  need(events.indexOf("checkpoint/metadata-cache-ready")<events.indexOf("mock-validator-enter"),"NON_NATIVE ready manifest durable before unchanged validation "+scenario);
 }
 if(scenario==="two-bounded-batches")need(snap.complete_durable_batch_receipts.filter(r=>r.kind==="metadata").map(r=>r.logical_delivery_range.count).join(",")==="8,1","NON_NATIVE original8event bounded batches");
 if(scenario.startsWith("fresh-")||scenario.startsWith("saved-read-"))need(originalCalls===0&&result?.status==="FAIL_OR_UNKNOWN_DURABLE_METADATA_PRELOAD_OR_IMPORT","NON_NATIVE missing bytes stop before original validator "+scenario);
 if(scenario==="fresh-null-throw"||scenario==="saved-read-null-throw")need(snap.prevalidation_throw.present&&snap.prevalidation_throw.value===null,"NON_NATIVE exact null primary "+scenario);
 if(scenario==="fresh-undefined-throw"||scenario==="saved-read-undefined-throw")need(snap.prevalidation_throw.present&&snap.prevalidation_throw.value===undefined,"NON_NATIVE exact undefined primary "+scenario);
 if(scenario==="primary-null-secondary-undefined")need(thrown&&thrownValue===null&&snap.prevalidation_throw.present&&snap.prevalidation_throw.value===null&&snap.complete_secondary_observations.some(x=>x.original_throw_present&&x.original_thrown_value===undefined)&&snap.storage_blocked,"NON_NATIVE primary null remains independent of secondary undefined");
 if(scenario.startsWith("unknown-CREATE")||scenario==="failed-journal-readback"||scenario==="failed-checkpoint-ack")need(thrown&&originalCalls===0&&snap.storage_blocked&&created<=2,"NON_NATIVE unknown journal stops once before any original validation "+scenario);
 if(scenario==="unknown-CREATE-null-throw")need(thrownValue===null,"NON_NATIVE null storage throw retained");
 if(scenario==="unknown-CREATE-undefined-throw")need(thrownValue===undefined,"NON_NATIVE undefined storage throw retained");
 if(scenario==="original-validator-null-throw")need(!thrown&&snap.original_throw.present&&snap.original_throw.value===null&&originalCalls===1,"NON_NATIVE unchanged validator null outcome durable");
 if(scenario==="original-validator-undefined-throw")need(!thrown&&snap.original_throw.present&&snap.original_throw.value===undefined&&originalCalls===1,"NON_NATIVE unchanged validator undefined outcome durable");
 if(scenario==="preexisting-independent-guard")need(thrown&&requests.length===0&&claimSets===0&&originalCalls===0,"NON_NATIVE prior issued guard never cleared");
 if(scenario==="forbidden-unresolved-pin")need(thrown&&requests.length===0&&created===0&&originalCalls===0,"NON_NATIVE unresolved original object forbidden before every tool");
 if(scenario==="wrong-GO-cache-pin"||scenario==="wrong-GO-prior-ledger")need(thrown&&created===0&&metadataFetched===0&&originalCalls===0,"NON_NATIVE wrong complete GO source rejects before cache");
 if(scenario==="duplicate-factory-invocation"){const before=requests.length;let failed=false;try{await core.invoke(prepared,tools,state,scope,checkpoint);}catch(e){failed=true;}need(failed&&requests.length===before&&originalCalls===1,"NON_NATIVE second invocation forbidden before any tool");}
 const stable={scenario,status:result?.status??null,thrown,thrown_type:thrown?(thrownValue===null?"null":typeof thrownValue):null,thrown_message:thrownValue instanceof Error?thrownValue.message:null,metadataFetched,borrowed_deliveries:snap?.borrowed_metadata_deliveries??0,logical_deliveries:snap?.logical_preload_deliveries??0,originalCalls,networkDuringValidation,created,checkpoints,claimSets,claimedAtFirstMetadata,storage_blocked:snap?.storage_blocked??false,events,request_shapes:requests.map(r=>({kind:r.kind,repository:r.request.repository_full_name,encoding:r.request.encoding??null,scope:r.kind==="CREATE"?"mock-journal-create":r.request.blob_sha===scope.complete_GO.blob_sha?"mock-GO":r.request.blob_sha===scope.complete_START.blob_sha?"mock-START":pins.some(p=>p.blob_sha===r.request.blob_sha)?"mock-metadata":r.request.blob_sha===pin("NON_NATIVE_SAVED_JOURNAL").blob_sha?"mock-saved-storage":"mock-journal-readback"}))};
 observations.push(stable);
}
const complete={stable:{schema:"heptatorch.Source.fixed1071.metadata-reuse-controls.v1",status:"PASS_NON_NATIVE_BOUNDARIES_ONLY",checks:checks.length,complete_checks:checks,complete_scenarios:observations,scenario_count:scenarios.length,actual_original_collection_calls:0,actual_saved_import85_calls:0,actual_Git_tool_calls:0,actual_original_log_or_payload_reads:0,actual_GO_or_START_created:0,native_or_Torch_executed:false},diagnostics,diagnostic_scope:"Full synthetic runtime stacks are preserved per execution; stable comparison does not claim stack identity across executions."};
if(typeof capture==="function")capture({status:"COMPLETE_SOURCE_CONTROLS_RETURN",complete});
return complete;
}catch(e){if(typeof capture==="function")capture({status:"SOURCE_CONTROLS_THROW",complete_checks:checks,complete_observations:observations,complete_diagnostics:diagnostics,complete_original_throw_capture:captured({original_thrown_value:e})});throw e;}
}
