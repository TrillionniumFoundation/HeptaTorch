async function exerciseFixed1071PriorJournalSourceBoundary(input,capture){
"use strict";
const U=new Function(input.complete_identity_source)(),T=new Function(input.complete_utf8_source+";return createStrictUtf8();")(),G=new Function(input.complete_git_source+";return createReceiptGitBlobIdentity;")()(T),J=new Function(input.complete_json_source)();
const C=new Function(input.complete_envelope_source+";return createDptrMetadataCaptureCodec;")()(U,J),Capture=new Function(input.complete_capture_source+";return createFixed1071RootErrorAwareCapture;")();
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),fixed=JSON.parse(input.complete_cache_input_raw);
const cacheCode=input.complete_cache_source,headStart=cacheCode.indexOf('"use strict";')+13,headEnd=cacheCode.indexOf('\nneed(fixed&&fixed.schema==='),methodStart=cacheCode.indexOf("async function importSupplemental("),methodEnd=cacheCode.indexOf("\nfunction importSummary()",methodStart),bodyStart=cacheCode.indexOf("function resultBody(event){"),bodyEnd=cacheCode.indexOf("\nasync function importJournal(",bodyStart);
const observations=[],diagnostics=[],checks=[];function need(v,s){if(!v)throw Error("NON_NATIVE prior-journal SOURCE control: "+s);checks.push(s);}
need(headStart>0&&headEnd>headStart&&methodStart>headEnd&&methodEnd>methodStart&&bodyStart>headEnd&&bodyEnd>bodyStart,"actual complete source helper and import-function slices");
const helper=cacheCode.slice(headStart,headEnd),method=cacheCode.slice(methodStart,methodEnd),body=cacheCode.slice(bodyStart,bodyEnd);
const injected=[
"let imported=true,successfulEvents=643,excludedEvents=1,diagnosticEvents=1,prefetched=false,sealed=false,supplementalEntered=false;",
"const supplementalScopes=new Set(),supplementalRows=[],supplementalFailures=[],mockCache=new Map();",
"function lookup(p){const row=mockCache.get(p.blob_sha);if(row&&!same(row.pin,p))throw Error('NON_NATIVE complete cache pin');return row||null;}",
"function add(p,raw,origin){verify(raw,p);const old=lookup(p);if(old){need(old.raw===raw,'same complete mock cached bytes');old.complete_origins.push(origin);}else mockCache.set(p.blob_sha,{pin:p,raw,complete_origins:[origin]});}"
].join("\n");
const adapter=helper+"\n"+injected+"\n"+body+"\n"+method+"\nreturn {run:importSupplemental,summary:()=>({rows:supplementalRows,failures:supplementalFailures,cache:[...mockCache.values()]})};";
const make=new Function("U","T","G","C","J","fixed",adapter),binding={complete_program:identity(input.complete_invoker_source),complete_cache_program:identity(cacheCode),complete_saved_cache_input:identity(input.complete_cache_input_raw),current_execution_id:"fixed1071-reused-metadata-non-native-current"};
function packed(kind,value){const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});cap.required("Root.fixed1071."+kind,value);return C.render(C.pack(cap.snapshot()));}
const scenarios=["saved-success","saved-success-then-failure","changed-body","missing-published-piece","reordered-manifest","wrong-source-program","wrong-capture-identity","unknown-borrowed-origin","metadata-after-failure","duplicate-prior-scope","wrong-authorization","same-current-scope"];
try{
for(const scenario of scenarios){
 const objects=new Map(),reads=[],acks=[],batches=[],files=[];
 const scope={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-invocation.v1",execution_id:"fixed1071-reused-metadata-non-native-prior",authorization:"ROOT_REVIEWED_FIXED1071_REUSE_DURABLE_METADATA_V1",source_publication:"2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617",batch_source_publication:"2".repeat(40),original_Root03_publication:fixed.original_Root03_publication,original_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",old_Root03_restarted:false,complete_profile:fixed.complete_original_profile,...binding,complete_GO:identity("NON_NATIVE_GO"),complete_START:identity("NON_NATIVE_START")};
 if(scenario==="wrong-source-program")scope.complete_program={...scope.complete_program,sha256:"0".repeat(64)};
 if(scenario==="same-current-scope")scope.execution_id=binding.current_execution_id;
 let previous=null;
 function save(raw){const p=identity(raw);objects.set(p.blob_sha,raw);files.push(p);return p;}
 function batch(kind,packet,range){
  const raw=packed(kind,packet),cp=save(raw),ordinal=batches.length;
  const manifest={schema:"heptatorch.Root.fixed1071.durable-metadata-reuse-batch.v1",execution_id:scope.execution_id,ordinal,kind,complete_GO:scope.complete_GO,complete_START:scope.complete_START,source_publication:scope.source_publication,batch_source_publication:scope.batch_source_publication,complete_previous_manifest:previous,complete_capture:cp,complete_parts:[{ordinal:0,start:0,end_exclusive:cp.bytes,complete_piece:cp}],logical_delivery_range:range,all_capture_parts_whole_readback_verified:true,fresh_metadata_complete_tool_responses_preserved:true,borrowed_original_responses_preserved_by_exact_prior_capture:true,borrowed_responses_claimed_as_fresh:false,old_Root03_status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",actual_payload_or_log_reads:0,actual_decoders:0,numerical_or_native_qualification:false};
  if(scenario==="wrong-capture-identity"&&kind==="metadata")manifest.complete_capture={...cp,sha256:"0".repeat(64)};
  const mp=save(JSON.stringify(manifest)+"\n");batches.push({ordinal,kind,complete_manifest:mp,complete_capture:manifest.complete_capture,complete_previous_manifest:previous,logical_delivery_range:range});previous=mp;
 }
 batch("authorization",{schema:"heptatorch.Root.fixed1071.durable-reuse-authorization-originals.v1",scope,NON_NATIVE_ONLY:true},null);
 batch("saved-input-custody",{schema:"heptatorch.Root.fixed1071.complete-borrowed-input-custody.v1",scope,NON_NATIVE_ONLY:true},null);
 const raw=JSON.stringify({schema:"NON_NATIVE_SAVED_METADATA",integer_lexeme:"9007199254740993"})+"\n",p=identity(raw);
 const success={ordinal:0,role:"NON_NATIVE-original-role",pin:p,origin:"CURRENT_SCOPE_FRESH_SDK_RESPONSE",fresh_SDK_call:true,actual_fresh_SDK_ordinal:0,complete_request:{repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:p.blob_sha},returned:true,thrown:false,whole_identity_verified:true,complete_original_return:{content:[{type:"text",text:"NON_NATIVE saved original"}],structuredContent:{content:scenario==="changed-body"?raw+"changed":raw},isError:false}};
 const failure={ordinal:1,role:"NON_NATIVE-original-failure",pin:identity("NON_NATIVE_missing"),origin:"CURRENT_SCOPE_FRESH_SDK_RESPONSE",fresh_SDK_call:true,actual_fresh_SDK_ordinal:1,complete_request:{repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:identity("NON_NATIVE_missing").blob_sha},returned:true,thrown:false,complete_original_return:{content:[{type:"text",text:"NON_NATIVE original failure"}],structuredContent:{error_code:"UNKNOWN"},isError:true},validation_throw_present:true,complete_validation_throw:undefined};
 const list=scenario==="saved-success-then-failure"||scenario==="metadata-after-failure"?[success,failure]:[success];
 if(scenario==="unknown-borrowed-origin")list[0]={ordinal:0,role:"NON_NATIVE-unknown-origin",pin:p,origin:"BORROWED_PRIOR_DURABLE_METADATA",fresh_SDK_call:false,returned:true,thrown:false,whole_identity_verified:true,original_tool_response_relabelled_as_fresh:false,complete_original_response_origins:[{kind:"NON_NATIVE_MISSING_ORIGIN"}]};
 batch("metadata",{schema:"heptatorch.Root.fixed1071.complete-provenance-metadata-batch.v1",scope,complete_logical_events:list,fresh_responses_explicit:true,borrowed_original_responses_are_prior_durable_records:true,NON_NATIVE_ONLY:true},{first:0,last:list.length-1,count:list.length,declared_metadata_bytes:list.reduce((a,r)=>a+r.pin.bytes,0)});
 if(scenario==="metadata-after-failure"){const another={...success,ordinal:2,actual_fresh_SDK_ordinal:2};batch("metadata",{schema:"heptatorch.Root.fixed1071.complete-provenance-metadata-batch.v1",scope,complete_logical_events:[another],fresh_responses_explicit:true,borrowed_original_responses_are_prior_durable_records:true,NON_NATIVE_ONLY:true},{first:2,last:2,count:1,declared_metadata_bytes:another.pin.bytes});}
 if(scenario==="reordered-manifest")[batches[0],batches[1]]=[batches[1],batches[0]];
 const published=scenario==="missing-published-piece"?files.filter(r=>r.blob_sha!==batches[2].complete_capture.blob_sha):files;
 const ledger={schema:"heptatorch.Root.fixed1071.published-reuse-journal-ledger.v1",original_publication:"3".repeat(40),old_invocation_restarted:false,original_outcome_preserved:true,original_outcome:"UNKNOWN_NON_NATIVE_ONLY_SAVED_PREFIX",complete_original_scope:scope,complete_batches:batches,complete_published_files:published,NON_NATIVE_ONLY:true};
 const lp=save(JSON.stringify(ledger)+"\n"),descriptor={original_publication:ledger.original_publication,complete_ledger:lp},descriptors=scenario==="duplicate-prior-scope"?[descriptor,descriptor]:[descriptor];
 const instance=make(U,T,G,C,J,fixed);let result,threw=false,error;
 try{result=await instance.run(scenario==="wrong-authorization"?"WRONG":scope.authorization,descriptors,async(p,role)=>{reads.push({pin:p,role});if(!objects.has(p.blob_sha))throw Error("NON_NATIVE unexpected saved body read");return objects.get(p.blob_sha);},async row=>{acks.push(row);return{status:"ACK_VERIFIED_ORIGINAL_DURABLE_BATCH",complete_manifest:row.complete_manifest};},binding);}catch(e){threw=true;error=e;}
 const snapshot=instance.summary();
 diagnostics.push({scenario,complete_capture:packed("NON_NATIVE-test-diagnostic",{result_present:result!==undefined,result,threw,complete_original_error:error,complete_snapshot:snapshot,complete_reads:reads,complete_acks:acks,complete_mock_objects:[...objects.entries()].map(([blob_sha,raw])=>({blob_sha,raw}))})});
 if(["saved-success","saved-success-then-failure"].includes(scenario)){
  need(!threw&&result.complete_prior_scopes.length===1&&snapshot.cache.length===1&&snapshot.cache[0].raw===raw,"actual import function accepts complete saved successful bytes "+scenario);
  need(snapshot.cache[0].complete_origins[0].kind==="BORROWED_PRIOR_REUSE_VERIFIED_SDK_RESPONSE"&&snapshot.cache[0].complete_origins[0].original_tool_return_relabelled_as_fresh===false,"saved success explicit origin "+scenario);
  need(result.complete_prior_scopes[0].original_outcome==="UNKNOWN_NON_NATIVE_ONLY_SAVED_PREFIX"&&result.complete_prior_scopes[0].original_outcome_reclassified===false,"saved prefix does not promote original outcome "+scenario);
  if(scenario==="saved-success-then-failure")need(snapshot.failures.length===1&&snapshot.failures[0].complete_original_event.complete_original_return.isError===true,"complete failed response excluded and preserved");
 }else need(threw,"actual unchanged import rejects "+scenario);
 observations.push({scenario,threw,message:error?.message??null,verified_batches:acks.length,reads:reads.length,cache_entries:snapshot.cache.length,failed_events:snapshot.failures.length,prior_scope_rows:snapshot.rows.length,actual_tools:0});
}
const out={stable:{schema:"heptatorch.Source.fixed1071.additional-prior-journal-boundary-controls.v1",status:"PASS_NON_NATIVE_FUNCTION_BOUNDARIES_ONLY",checks:checks.length,complete_checks:checks,scenario_count:scenarios.length,complete_scenarios:observations,actual_function_source_identity:identity(method),complete_helper_source_identity:identity(helper),scope:"Actual importSupplemental body with explicit NON_NATIVE completed-Root03 phase dependencies; no actual Root03 import or collection validator invoked.",actual_Git_calls:0,actual_old_or_new_collection_calls:0,actual_original_metadata_or_log_or_payload_reads:0},diagnostics,complete_source_adapter:adapter};
if(typeof capture==="function")capture({status:"COMPLETE_SOURCE_RETURN",complete:out});return out;
}catch(e){if(typeof capture==="function")capture({status:"SOURCE_THROW",complete_checks:checks,complete_observations:observations,complete_diagnostics:diagnostics,complete_original_error:packed("NON_NATIVE-control-error",{original_thrown_value:e})});throw e;}
}
