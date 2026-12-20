async function reviewTensor3908Member002RecoverySource(input,readSource){
"use strict";
const need=(v,m)=>{if(!v)throw Error("member002 NON_NATIVE SOURCE control: "+m);};
need(input&&input.schema==="heptatorch.public.tensor3908.member002-recovery-review-input.v1"&&input.scope==="SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY","explicit control scope");
const sourceReads=[],raws=Object.create(null),cache=new Map();
async function read(p,role){let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await readSource(p,role);need(typeof raw==="string","whole source text");cache.set(p.blob_sha,raw);}sourceReads.push({role,...p});raws[role]=raw;return raw;}
const prepRaw=await read(input.prepare,"prepare"),prepare=new Function(prepRaw+";return prepareTensor3908Member002ReadonlyCompletion;")();
const prepared=await prepare(input.source_input,read),manifest=JSON.parse(raws.manifest),s=manifest.fixed_support,checks=[],observed=[];
const U=new Function(raws.identity)(),UTF8=new Function(raws.utf8+";return createStrictUtf8();")(),Git=new Function(raws.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(raws.lossless_json)();
const C=new Function(raws.capture_codec+";return createDptrMetadataCaptureCodec;")()(U,J),S=new Function(raws.storage+";return createTensor3908IndependentMemberStorage;")()(U,UTF8,x=>Git.gitBlob(UTF8.encode(x)),J,C);
const readJSON=(raw)=>{const p=J(raw);need(p.stats.complete_parse&&p.stats.all_unsafe_numeric_lexemes_preserved,"full lossless JSON");return p.value;};
const profile=readJSON(raws["program/profile"]),fixed={profile};
for(const k of ["plan","wrapperProfile","intent","readStart","publicationStart"])fixed[k]=readJSON(raws["metadata/"+k]);
const factory=(key,name)=>new Function(raws[key]+";return "+name+";")();
const Model=factory("program/model","createTensor3908Member002CompletionModel"),Bindings=factory("bindings","createTensor3908RootPhaseBindings"),Capture=factory("Root_capture","createFixed1071RootErrorAwareCapture"),Receiver=factory("program/receive","createTensor3908Member002ReadonlyCompletion");
const deps={U,UTF8,Git,J,C,S,Model,Bindings,Capture,IO:factory("durable_io","createMain3908CompleteGlobalGithubIO"),Boundary:factory("boundary","createTensor188SingleMemberBoundary"),Extractor:factory("extractor","createTensor188DriverDataExtractor"),crc32:new Function(raws.raw_codec+";return createReceiptZipCodec();")().crc32,identityRaw:raws.identity};
const model=Model(deps,fixed),clone=v=>readJSON(S.render(v)),exactPin=(raw)=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
function check(label,v,details=null){need(v,label);checks.push({ordinal:checks.length,label,status:"PASS",details});}
function reject(label,fn){let thrown=false,value;try{fn();}catch(e){thrown=true;value=e;}observed.push({case:label,kind:"NON_NATIVE_EXPECTED_REJECTION",throw_present:thrown,complete_original_throw:value});check(label,thrown);return value;}
check("SOURCE complete26 unchanged source identities",prepared.source.complete_source_reads.length===26&&prepared.source.unique_whole_objects===26);
check("SOURCE source publication explicitly null",input.source_input.source_publication===null);
check("SOURCE no saved container/ZIP or actual invocation",prepared.source.actual_saved_container_reads===0&&prepared.source.actual_ZIP_reads===0&&prepared.source.actual_stage_invocations===0&&prepared.source.ref_writes===0);
check("SOURCE no current GO generated",S.eq(prepared.expectedGO(),{status:"HOLD_REAL_RECOVERY_SOURCE_PUBLICATION",complete_GO:null,actual_started:false}));
for(const p of [input.prepare,...prepared.source.complete_source_reads]){const raw=cache.get(p.blob_sha);check("whole Git/SHA source "+p.blob_sha,raw!==undefined&&S.eq(exactPin(raw),S.pin(p)));}
const fakePublication="a".repeat(40),fakeGOPublication="b".repeat(40),fakeSTARTPublication="c".repeat(40);
const go=model.GO(input.source_input.source_manifest,fakePublication),start=model.START(go.value,go.pin,fakeGOPublication);
const actual={GO:go.pin,GO_publication:fakeGOPublication,START:start.pin,START_publication:fakeSTARTPublication,authorization:"ROOT_REVIEWED_TENSOR3908_MEMBER002_READONLY_COMPLETION_V1"};
const admitted=model.admit(actual,go.raw,start.raw,input.source_input.source_manifest,fakePublication);
check("NON_NATIVE new GO/START join all original and independent recovery fields",S.eq(admitted.GO,go.pin)&&S.eq(admitted.START,start.pin)&&admitted.go.old_B_outcome==="UNKNOWN");
reject("pending source publication refuses actual admission",()=>model.admit(actual,go.raw,start.raw,input.source_input.source_manifest,null));
reject("old authorization rejected",()=>model.admit({...actual,authorization:"ROOT_REVIEWED_TENSOR3908_SAVED188_ORIGINAL"},go.raw,start.raw,input.source_input.source_manifest,fakePublication));
let bad=clone(go.value);bad.old_B_outcome="PASS";let bo=S.output(bad);
reject("GO cannot reclassify old B",()=>model.admit({...actual,GO:bo.pin},bo.raw,start.raw,input.source_input.source_manifest,fakePublication));
bad=clone(start.value);bad.old_guard_reused=true;bo=S.output(bad);
reject("START cannot reuse old guard",()=>model.admit({...actual,START:bo.pin},go.raw,bo.raw,input.source_input.source_manifest,fakePublication));
bad=clone(start.value);bad.GO_publication="d".repeat(40);bo=S.output(bad);
reject("START wrong GO publication rejected",()=>model.admit({...actual,START:bo.pin},go.raw,bo.raw,input.source_input.source_manifest,fakePublication));
for(const k of ["existing_container","existing_index","forbidden_old_checkpoint","original_intent","original_read_START","original_publication_START"])reject("old wanted CREATE denied "+k,()=>model.forbidOldCreate(profile[k]));
const base={raw:prepared.source.complete_original_checkpoint_beforeimage.raw,pin:prepared.source.complete_original_checkpoint_beforeimage.pin,value:readJSON(prepared.source.complete_original_checkpoint_beforeimage.raw)};
check("old expected checkpoint is exact forbidden beforeimage",S.eq(base.pin,profile.forbidden_old_checkpoint));
const fakeVerification=S.output({schema:"NON_NATIVE_SYNTHETIC_VERIFICATION_ONLY",actual_execution:false}),newCP=model.newCheckpoint(base,fakeVerification.pin,admitted);
check("new checkpoint differs from old forbidden checkpoint",newCP.pin.blob_sha!==base.pin.blob_sha);
check("new checkpoint changes exactly one provenance extension",S.eq(Object.keys(newCP.value).sort(),[...Object.keys(base.value),"publication_recovery"].sort()));
for(const k of Object.keys(base.value))check("old checkpoint field retained "+k,S.eq(newCP.value[k],base.value[k]));
check("old B return and IO remain unreconstructed",newCP.value.publication_recovery.old_B_outcome==="UNKNOWN"&&newCP.value.publication_recovery.original_B_return_reconstructed===false&&newCP.value.publication_recovery.original_B_tool_history_reconstructed===false);
reject("wrong checkpoint beforeimage denied",()=>model.newCheckpoint({...base,pin:{...base.pin,bytes:base.pin.bytes+1}},fakeVerification.pin,admitted));
function syntheticParent(cp,indexRaw){
 const indexPin=exactPin(indexRaw),prefix="reports/public_tensor3908_saved188_independent_batches_actual_v1/member-002",cpRow={path:prefix+"/checkpoint.json",...cp.pin},ixRow={path:prefix+"/complete-index.json",...indexPin};
 const commit="d".repeat(40),tree="e".repeat(40),parent="f".repeat(40),parentTree="1".repeat(40),dir="2".repeat(40),api="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/";
 function official(kind,url,value,ordinal){const content=S.render(value);return{kind,event:{tool:"mcp__codex_apps__github_fetch",ordinal,return_present:true,throw_present:false,complete_request:{url},complete_response:{isError:false,structuredContent:{content,structuredContent:{content}}}}};}
 const proofValue={schema:"heptatorch.public.tensor3908.member-post-publication-path-receipt.v1",status:"PASS_FROM_COMPLETE_ORIGINAL_ROOT_PUBLICATION_RESULT",NON_NATIVE_SYNTHETIC:true,commit,tree,parent,parent_tree:parentTree,branch:"hia/continuation-20261215",original_publisher_status:"PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED",complete_original_tree_delta_status:"PASS_EXACT_REQUESTED_TREE_DELTA",original_root_head_advanced_after_full_ref_readback:true,original_all_unrelated_tree_branches_preserved:true,derived_after_publication:true,new_actual_member_invocations:0,original_tool_calls_repeated:0,original_g16_244_outcome:"UNKNOWN",checkpoint:cpRow,complete_index:ixRow,all_original_published_files:[cpRow,ixRow],complete_original_selected_official_tool_events:[
 official("complete-official-member-directory-response",api+"trees/"+dir,{sha:dir,truncated:false,tree:[{path:"checkpoint.json",mode:"100644",type:"blob",sha:cp.pin.blob_sha,size:cp.pin.bytes},{path:"complete-index.json",mode:"100644",type:"blob",sha:indexPin.blob_sha,size:indexPin.bytes}]},1),
 official("complete-official-commit-response",api+"commits/"+commit,{sha:commit,tree:{sha:tree},parents:[{sha:parent}]},2),
 official("complete-official-post-ref-response",api+"ref/heads/hia/continuation-20261215",{ref:"refs/heads/hia/continuation-20261215",object:{type:"commit",sha:commit}},3)]};
 const proof=S.output(proofValue);
 return{spec:{checkpoint:cp.pin,checkpoint_path:cpRow.path,publication:commit,tree,member_index:indexPin,member_index_path:ixRow.path,post_ref_proof:proof.pin,proof_publication:"3".repeat(40)},raws:{checkpoint:cp.raw,member_index:indexRaw,post_ref_proof:proof.raw},proof};
}
const indexRaw=raws["metadata/oldIndex"],parent=syntheticParent(newCP,indexRaw),joined=model.confirm(parent.spec,parent.raws,newCP.raw,indexRaw);
check("NON_NATIVE unchanged full bindParent3 accepts explicit recovery checkpoint",joined.member_ordinal===3&&joined.prior_checkpoint.blob_sha===newCP.pin.blob_sha&&joined.complete_parent.publication_recovery.old_B_outcome==="UNKNOWN");
reject("missing complete post-ref proof denied",()=>model.confirm(parent.spec,{...parent.raws,post_ref_proof:""},newCP.raw,indexRaw));
reject("wrong checkpoint path denied",()=>model.confirm({...parent.spec,checkpoint_path:parent.spec.checkpoint_path+"-wrong"},parent.raws,newCP.raw,indexRaw));
bad=clone(newCP.value);bad.cumulative_members=4;bo=S.output(bad);let bp=syntheticParent(bo,indexRaw);
reject("original skip-ordinal condition retained",()=>model.confirm(bp.spec,bp.raws,bo.raw,indexRaw));
bad=clone(newCP.value);bad.publication_recovery.old_B_outcome="PASS";bo=S.output(bad);bp=syntheticParent(bo,indexRaw);
reject("explicit extension cannot reclassify old B",()=>model.confirm(bp.spec,bp.raws,bo.raw,indexRaw));
bad=clone(parent.proof.value);bad.complete_original_selected_official_tool_events[2].event.complete_response.structuredContent.content=S.render({ref:"refs/heads/hia/continuation-20261215",object:{type:"commit",sha:"4".repeat(40)}});bad.complete_original_selected_official_tool_events[2].event.complete_response.structuredContent.structuredContent.content=bad.complete_original_selected_official_tool_events[2].event.complete_response.structuredContent.content;bo=S.output(bad);
reject("wrong full original post-ref commit denied",()=>model.confirm({...parent.spec,post_ref_proof:bo.pin},{...parent.raws,post_ref_proof:bo.raw},newCP.raw,indexRaw));

const invocationControls=[];
async function runEarlyFailure(name,mode,originalValue){
 const fakeCalls=[],stateValues=new Map(),stateCalls=[];
 const fakeTools={mcp__codex_apps__github_fetch_blob:async args=>{
  fakeCalls.push({kind:"GET",complete_request:args});
  if(mode==="GET_THROW")throw originalValue;
  if(args.blob_sha===go.pin.blob_sha)return{isError:false,structuredContent:{content:go.raw}};
  if(args.blob_sha===start.pin.blob_sha)return{isError:false,structuredContent:{content:start.raw}};
  if(mode==="STOP_AFTER_START")throw originalValue;
  throw Error("NON_NATIVE no actual saved body is available");
 },mcp__codex_apps__github_create_blob:async args=>{fakeCalls.push({kind:"CREATE",complete_request:args});throw Error("NON_NATIVE CREATE prohibited");}};
 const fakeState={get:key=>{stateCalls.push({kind:"get",key});return stateValues.get(key);},set:(key,value)=>{stateCalls.push({kind:"set",key,value});if(mode==="STATE_THROW")throw originalValue;stateValues.set(key,value);}};
 const r=Receiver(deps,fixed,{tools:fakeTools,state:fakeState},input.source_input.source_manifest,fakePublication);
 let threw=false,thrown;try{await r.run(actual);}catch(e){threw=true;thrown=e;}
 const local=r.getLastInvocationCapture(),event=local.complete_boundary_local.complete_tool_events.find(x=>x.throw_present&&x.complete_original_throw===originalValue);
 check(name+" stopped",threw&&r.status().stage==="STOPPED_NO_RETRY"&&local.complete_driver_local.complete_primary_throw.present===true);
 check(name+" complete exact primary retained",local.complete_driver_local.complete_primary_throw.value===thrown);
 check(name+" exact original fake tool/state throw retained",!!event);
 check(name+" no CREATE",fakeCalls.every(x=>x.kind==="GET"));
 check(name+" original payload cannot be touched",fakeCalls.every(x=>x.complete_request.blob_sha!==profile.existing_container.blob_sha&&!fixed.plan.complete_saved_ZIP_parts.some(p=>p.canonical_base64.blob_sha===x.complete_request.blob_sha)));
 const callsBefore=fakeCalls.length;let repeated=false;
 try{await r.run(actual);}catch(e){repeated=true;observed.push({case:name+"/repeat",throw_present:true,complete_original_throw:e});}
 check(name+" repeated new invocation refused without another tool",repeated&&fakeCalls.length===callsBefore);
 reject(name+" premature checkpoint confirmation refused",()=>r.confirmCommittedCheckpoint(parent.spec,parent.raws));
 let data,extractThrow,extractThrown=false;
 try{data=r.captureData();}catch(e){extractThrown=true;extractThrow=e;}
 check(name+" full primary and tool/state packet captured",!extractThrown&&typeof data.complete_capture_raw==="string"&&data.complete_capture_raw.length>0&&S.eq(exactPin(data.complete_capture_raw),data.complete_capture_identity));
 invocationControls.push({case:name,scope:"EXPLICIT_NON_NATIVE_ORIGINAL_RECEIVER_AND_REAL_IO_BOUNDARY",actual_network_calls:0,actual_CREATE_calls:0,actual_ZIP_calls:0,actual_member_calls:0,fake_tool_calls:fakeCalls.length,fake_state_calls:stateCalls.length,preserved_original_throw_kind:originalValue===null?"null":typeof originalValue,complete_data_capture_raw:data.complete_capture_raw,complete_data_capture_identity:data.complete_capture_identity});
 observed.push({case:name,throw_present:threw,complete_original_throw:thrown,complete_fake_request_history:fakeCalls,complete_original_value:originalValue,complete_extraction_throw:{present:extractThrown,value:extractThrow}});
}
await runEarlyFailure("GET throws null","GET_THROW",null);
await runEarlyFailure("GET throws undefined","GET_THROW",undefined);
await runEarlyFailure("state set throws null before GET","STATE_THROW",null);
await runEarlyFailure("after exact synthetic GO/START stop before saved A","STOP_AFTER_START","NON_NATIVE deliberate old metadata read stop");
const source=raws["program/receive"],modelSource=raws["program/model"],prepareSource=raws["program/prepare"];
for(const fragment of ["model.forbidOldCreate(p)","newBodies.get(p.blob_sha)===a.content","S.inspectPart(bodyRaw","S.inspectIndex(indexRaw","S.makeIndex(","S.makeCheckpoint(","io.audit()","model.newCheckpoint(base","local.complete_primary_return={present:true,value:result}","local.complete_primary_throw={present:true,value:e}","getLastInvocationCapture:snapshot"])check("real receiver necessary full interface "+fragment,source.includes(fragment));
for(const forbidden of ["inflateRawDeflate(","openBatch(","runRead(","runPublish(","Plan.admit(","update_ref({"])check("no old actual entry "+forbidden,!source.includes(forbidden)&&!modelSource.includes(forbidden)&&!prepareSource.includes(forbidden));
check("exact four publication rows include original index and container",source.includes('path:directory+"/complete-index.json",...profile.existing_index')&&source.includes('path:directory+"/member-containers/container-000.json",...profile.existing_container'));
const evidence=[];
for(const[k,p]of Object.entries(input.saved_readonly_observations)){
 const raw=await read(p,"readonly/"+k);check("whole readonly observation "+k,S.eq(exactPin(raw),S.pin(p)));evidence.push({role:k,pin:S.pin(p)});
 const value=readJSON(raw);if(k==="old_checkpoint_404")check("complete original old checkpoint observation explicitly NOT_FOUND404",raw.includes('"NOT_FOUND"')&&raw.includes('"404"')&&raw.includes(profile.forbidden_old_checkpoint.blob_sha));
}
const deterministic={schema:"heptatorch.public.tensor3908.member002-recovery-source-review.v1",status:"PASS_FINITE_SOURCE_AND_NON_NATIVE_ONLY",scope:"SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",complete_checked_sources:prepared.source.complete_source_reads,complete_readonly_observation_pins:evidence,checks,check_count:checks.length,synthetic_go_start_and_parent_are_not_actual_publications:true,complete_checkpoint_extension_validation:{original_fields:Object.keys(base.value),original_beforeimage:base.pin,synthetic_afterimage:newCP.pin,changed_fields:["publication_recovery"],unchanged_original_index:profile.existing_index,original_bindParent3_executed_only_with_explicit_synthetic_post_ref:true},invocation_controls:invocationControls.map(x=>({case:x.case,scope:x.scope,actual_network_calls:0,actual_CREATE_calls:0,actual_ZIP_calls:0,actual_member_calls:0,fake_tool_calls:x.fake_tool_calls,fake_state_calls:x.fake_state_calls,preserved_original_throw_kind:x.preserved_original_throw_kind})),source_read_count:sourceReads.length,source_unique_objects:cache.size,actual_recovery:false,old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN",old_wanted_CREATE:0,ref_writes:0,public_tensor_qualified:false};
const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096}),entry=cap.record("NON_NATIVE.complete.member002.recovery.source.controls",{scope:"EXPLICIT_NON_NATIVE_ONLY",observed,invocationControls});
const portable=cap.snapshot();need(!entry.capture_failed,"complete actual control throws retained with unchanged Root capture");
const capturedRaw=C.render(C.pack(portable)),projectionRaw=S.render(deterministic);
return{deterministic,projectionRaw,projectionPin:exactPin(projectionRaw),complete_control_capture:{raw:capturedRaw,pin:exactPin(capturedRaw)},raw_stacks_are_preserved_but_not_claimed_replay_byte_equal:true};
}
