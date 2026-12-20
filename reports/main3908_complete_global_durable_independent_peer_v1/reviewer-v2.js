async function reviewGlobalDurableIndependent(input,raws,U,G){
"use strict";
const checks=[],findings=[];
const need=(ok,label)=>{checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok){const e=Error("Global durable independent SOURCE peer: "+label);e.complete_checks=checks;throw e;}};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),whole=s=>({blob_sha:G(s,U),...U.identity(s)});
const has=(role,text,label)=>{const offset=raws[role].indexOf(text);need(offset>=0,label);findings.push({role,label,offset,complete_fragment:text});return offset;};
const ordered=(role,fragments,label)=>{let start=-1;const rows=[];for(const text of fragments){const offset=raws[role].indexOf(text,start+1);need(offset>start,label+" "+rows.length);rows.push({offset,complete_fragment:text});start=offset;}return rows;};
need(input.schema==="heptatorch.global-durable-independent.fixed-input.v1","exact fixed narrow SOURCE input");
need(input.sources.length===24&&new Set(input.sources.map(p=>p.blob_sha)).size===24,"24 unique complete sources");
const readRoster=[];
for(const p of input.sources){need(typeof raws[p.role]==="string"&&same(whole(raws[p.role]),id(p)),"whole byte/SHA/Git source "+p.role);readRoster.push({role:p.role,...id(p)});}
const ready=JSON.parse(raws.ready),roster=JSON.parse(raws.roster),m=JSON.parse(raws.manifest),p=JSON.parse(raws.profile),f=JSON.parse(raws["fixed-source-inputs"]),sr=JSON.parse(raws["source-read-roster"]),pending=JSON.parse(raws["pending-input"]);
const R=raws.runner,B=raws.bootstrap,IO=raws["root-fixed-IO"],C=raws.capture,X=raws.original_executor;
need(ready.status==="SOURCE_READY_GLOBAL_WRAPPER_HOLD_MISSING243_AND_ROOT_GO"&&ready.publication===null,"Ready preserves unexecuted SOURCE/HOLD");
need(ready.source_and_dependency_files===8&&ready.publication_files===57,"eight sources within57 publication files");
for(const key of ["actual_START","actual_GO","actual_input"])need(ready.current_execution[key]===null&&m[key]===null,"no current execution field "+key);
for(const key of ["actual_original_executor_calls","original_job_log_API_calls","actual_case_or_saved_payload_reads"])need(ready.current_execution[key]===0,"author current actual count zero "+key);
need(m.global_qualification==="HOLD"&&p.global_qualification==="HOLD"&&p.execution_enabled===false,"manifest and original profile remain disabled");
need(p.status==="SOURCE_READY_GLOBAL_ACTUAL_PENDING"&&p.pending_whole_file_receipts===243,"original complete243 missing suffix");
need(p.original_files===1071&&p.original_bytes===231463063&&p.complete_prior_case_results===32&&p.complete_inherited_case_members===224&&p.new_case_comparisons===64&&p.new_original_reads===847,"original1071/32/224/64/847 populations unchanged");
need(same(p.complete_expected_population,{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968}),"original complete96 case population");
need(Object.keys(m.programs).sort().join(",")==="bootstrap,capture,capture_JSON,durable_IO,root_runner","exact five wrapper programs");
for(const [key,role]of [["root_runner","runner"],["bootstrap","bootstrap"],["capture","capture"],["capture_JSON","lossless-json"],["durable_IO","root-fixed-IO"]])need(same(id(m.programs[key]),whole(raws[role])),"whole manifest pin "+key);
need(m.programs.durable_IO.blob_sha==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6","exact Root null/undefined fixed IO");
for(const [key,role]of [["executor","original_executor"],["prepare_environment","original_prepare"],["savedfiles","saved_files"],["json_types","json_types"]])need(same(id(p.complete_sources[key]),whole(raws[role])),"unchanged original interface "+key);
need(same(id(m.source_profile),whole(raws.profile))&&same(id(m.fixed_source_inputs),whole(raws["fixed-source-inputs"])),"complete fixed profile/input-map bindings");
need(Object.keys(p.complete_sources).length===25&&Object.keys(f.complete_inputs).length===25,"all25 programs and25 fixed source/metadata inputs");
const expected=[
{role:"source-profile",pin:m.source_profile},{role:"fixed-source-inputs",pin:m.fixed_source_inputs},
{role:"complete-plan",pin:m.complete_global_plan},{role:"complete-read-schedule",pin:m.complete_read_schedule},{role:"pending-input",pin:m.pending_input},
...Object.entries(p.complete_sources).map(([role,pin])=>({role:"reader/"+role,pin})),
...Object.entries(f.complete_inputs).map(([role,pin])=>({role:"fixed/"+role,pin})),
...Object.entries(m.programs).map(([role,pin])=>({role:"wrapper/"+role,pin}))];
need(same(id(m.complete_source_read_roster),whole(raws["source-read-roster"]))&&sr.rows.length===60&&same(sr.rows,expected)&&sr.original_payloads_included===false,"all60 source-only rows reconstructed exactly without rereading their large bodies");
need(raws["pending-input"]===m.complete_pending_input_raw&&same(id(m.pending_input),whole(raws["pending-input"])),"whole frozen pending input");
need(pending.execution_start===null&&pending.prior_global_execution===null&&pending.execution_id===null&&pending.execute_actual_saved_original_bytes===false&&pending.complete_added_saved_whole_receipts.length===0,"pending input has no START/resume/actual grant");
const embedded=new Function(B+";return {identity:GLOBAL_ROOT_IDENTITY_SOURCE,git:GLOBAL_ROOT_GIT_SOURCE,json:GLOBAL_ROOT_JSON_SOURCE};")();
need(embedded.identity===raws.identity&&embedded.git===raws.git&&embedded.json===raws["lossless-json"],"all three embedded bootstrap helpers equal original whole sources");
const bootstrapOrder=ordered("bootstrap",[
'const manifestRaw=await full(manifestPin,"wrapper-manifest")',
'const profileRaw=await full(manifest.source_profile,"source-profile")',
'const rosterRaw=await full(manifest.complete_source_read_roster,"whole SOURCE read roster")',
'for(const row of expected)by[row.role]=await full(row.pin,row.role);',
'const E=prepare(profile,manifest.source_profile,fixed,sourceRaw,inputRaw,by["complete-plan"],by["complete-read-schedule"]);',
'put("main3908-global-durable-bootstrap:complete",receipt);','cache.clear();',
'return Runner(E,Base,Capture,manifest,manifestPin,tools,state,receipt);'
],"complete SOURCE verification precedes wrapper construction");
need(!B.includes("github_create_blob")&&!B.includes(".execute(")&&!B.includes("reviewGlobal("),"bootstrap has no CREATE/actual executor/numeric reader invocation");
const requirements={
bootstrap:[
['JSON.stringify(roster.rows)===JSON.stringify(expected)&&roster.rows.length===60&&roster.original_payloads_included===false','exact complete SOURCE whitelist'],
['U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&git(raw)===p.blob_sha','whole immutable SOURCE identity'],
['complete_original_error:error(original),complete_read_history:audit,complete_local_state:local,complete_capture_failures:captureFailures','complete source-bootstrap failure history'],
['catch(secondary){row.complete_secondary_capture_error=error(secondary);}throw e;','secondary capture does not replace original read failure']
],
runner:[
['r.ordinal===828+i&&E.plan.complete_originals[r.ordinal].saved_whole_receipt===null','exact missing suffix without known828 replacement'],
['Object.keys(r).sort().join(",")==="ordinal,whole_receipt"','exact receipt-addition shape'],
['p.bytes>0&&p.bytes<=1048576','added receipt1MiB bound'],
['input.execution_start===null&&input.prior_global_execution===null','no implicit resume or caller START'],
['need(!spent,"one explicit actual wrapper attempt; no retry or implicit resume");','single actual attempt guard'],
['complete_actual_bare_input_identity:U.identity(canon(input))','whole actual bare input identity'],
['complete_manifest:manifestPin,complete_programs:manifest.programs','Root GO binds whole wrapper source'],
['complete_source_read_roster:manifest.complete_source_read_roster,namespace:manifest.namespace','Root GO binds60 rows and namespace'],
['native_Python_or_Torch_execution_allowed:false','no native/Python/Torch grant'],
['original_job_log_or_archive_read_allowed:false','no original log/archive grant'],
['original_compressed_stream_redecode_allowed:false','no original compressed-stream re-decode'],
['prior224_case_original_rereads_allowed:false','no prior224 body rereads'],
['prior32_numeric_or_wire_reexecution_allowed:false','no prior32 result recomputation'],
['full14_or_full_rewrite_qualification_allowed:false','no unearned broader qualification'],
['finite_context_original_rereads_for_global_context:[815,713,775]','only exact three finite-context rereads'],
['E.execute(input,null,{claim:forbidden,read:forbidden,publish:forbidden,capture:forbidden},E)','pending branch disables all IO capabilities'],
['authorization!==null&&!sourceClaimed&&name==="main3908-global1071:"+input.execution_id','one source-owned claim after GO'],
['returned.existed_before===false&&returned.creation_status==="CREATED_AND_VERIFIED"&&returned.complete_remote_readback_verified===true','START must be new and whole-verified'],
['value.actual_original_reads_before_START===0','START preserves zero prior data reads'],
['equal(value.complete_actual_bare_input_identity,U.identity(canon(input)))','START binds exact bare input'],
['equal(value,{...input,execution_start:start})&&returned.complete_remote_readback_verified===true','whole actual input binds exact START'],
['start!==null&&actualInput!==null&&start.creation_status==="CREATED_AND_VERIFIED"','saved data requires both durable records'],
['!onceRead.has(label)','one saved read per label'],
['need(allowedOrdinals.has(n),"inherited224 case originals forbidden")','read schedule excludes inherited224 cases'],
['target&&equal(identity(p),identity(target))&&p.bytes<=(kind==="bytes"?900000:kind==="prior"?16777216:1048576)','complete exact saved-data pins/caps'],
['value.complete_parts.length===entry.complete_original.complete_parts.length','whole receipt has original part count'],
['got.ordinal===fixed.ordinal&&equal(got.raw_identity,fixed.raw_identity)','byte permits derive from fixed original parts'],
['pin.bytes===4*Math.ceil(fixed.raw_identity.bytes/3)&&pin.bytes<=900000','arbitrary-byte canonical base64 cap'],
['if(start===null)need(label==="START"','START is first publication'],
['U.identity(raw).bytes<=16777216','complete report16MiB bound'],
['need(!stopped&&!base.audit().quarantined,"no further publication or probe after unknown IO or failed capture")','quarantine blocks original catch publication'],
['need(!stopped&&!base.audit().quarantined,"no further original read after unknown IO or failed capture")','quarantine blocks saved reads'],
['complete_pending_value:Capture.pack(value),complete_original_exception:err(e)','complete failed state value and original exception'],
['stateFailures.push(record);stopped=true;throw e;','state error stops and rethrows original'],
['complete_original_thrown_value:original','raw tool throws retained locally'],
['completeRawToolExceptions:()=>rawExceptions.slice()','complete raw exception readout API'],
['{type:"null",value:null}:{type:"undefined"}','null/undefined distinct typed records'],
['outerTerminal.complete_outer_return_capture_failure=err(secondary);','outer capture secondary error separate'],
['local.set(manifest.namespace+":complete-outer-return",Capture.pack(outerTerminal));','complete outer fallback remains after capture failure'],
['complete_capture_slots:[...captureSlots].map','complete reversible captures in snapshot'],
['complete_state_write_failures:stateFailures','state failure history in snapshot'],
['need(base&&!base.audit().quarantined&&!stopped&&stateFailures.length===0','persistence prohibited after unknown/state failure'],
['terminalStorage===null','single persistence attempt'],
['terminalStorage={status:"DISPATCHED_ONCE"}','persistence claim before writes'],
['whole.bytes<=16777216','complete terminal16MiB bound'],
['offset+=675000','fixed675000 part increments'],
['expected.bytes<=675000','whole fragment675000 bytes bound'],
['expected.bytes<=1048576','terminal index1MiB bound'],
['parts.reduce((n,p)=>n+p.bytes,0)===whole.bytes','complete terminal EOF'],
['all_parts_full_remote_readback_verified:true','terminal parts whole readback required'],
['original_executor_called_again:false','persistence does not imply repeated executor'],
['value.complete_raw==="string"&&value.expected&&equal(identity(value.expected),identity(p))','release pending copy only for exact verified pin']
],
"root-fixed-IO":[
['let response,thrown,didThrow=false;','explicit didThrow flag'],
['catch(e){didThrow=true;thrown=e;response=null;}','nullish create errors remain throws'],
['const known=!didThrow&&!response?.isError&&response?.structuredContent?.sha===expected.blob_sha;','known CREATE requires no throw and exact SHA'],
['quarantined=true;','unknown CREATE quarantines'],
['const recovery=await get(expected.blob_sha,"readonly-unknown-create-recovery/"+label);','only fixed-SHA readonly recovery'],
['fail("unknown create retained; execution stopped after one read-only probe"','unknown CREATE always stops after probe'],
['global_guard_is_runtime_local:true','runtime-local guard limitation explicit'],
['preexisting_START_is_rejected_by_executor:true','old immutable START still rejected'],
['String(r.structuredContent?.error_data?.status)==="404"','only explicit complete404 allows creation'],
['old?.phase==="CREATE_DISPATCHED"||old?.phase==="UNKNOWN_CREATE_OUTCOME"','prior uncertain writes cannot be retried'],
['records.push(row);put(key,{phase:"CREATE_DISPATCHED",expected,complete_raw:raw});','complete mutation intent before dispatch'],
['complete_tool_response=response','complete tool response in record'],
['complete_state_failure:record,all_IO:records.slice(),unknown_creates:unknown.slice(),quarantined','complete primary/secondary failure context']
],
original_executor:[
['io.capture(label,{complete_raw:raw,expected});','original capture shape agrees with wrapper release'],
['io.capture("complete-executor-return",{complete_raw:canon(complete),expected:','whole final original return capture shape'],
['io.capture("complete-executor-failure-storage-error",{complete_failure_raw:canon(failure),complete_error:storageFailure});','original failure bytes survive storage refusal']
],
saved_files:[
['"whole-receipt/"+n','whole-file receipt label API'],
['"part-index/"+r.complete_parts[j].ordinal','part-index label API'],
['"original-byte-part/"+p.ordinal','arbitrary-byte label API'],
['whole_file_buffer_allocated===false','original no-whole-buffer fact'],
['original16MiB_global_predicate_passed===false','historical original refusal is retained'],
['native_or_application_qualified===false','byte custody never grants application qualification'],
['p.raw_identity.bytes<=675000','original raw675000 byte cap'],
['b.bytes<=900000','original canonical base64 cap'],
['original_compressed_streams_redecoded:false','saved reader never re-decodes compressed transport'],
['whole1071_buffer_allocated:false','no full1071 aggregate buffer'],
['oversized_whole_file_buffer_allocated:false','fixed oversize members remain streamed']
]};
for(const [role,rows]of Object.entries(requirements))for(const [text,label]of rows)has(role,text,label);
for(const text of ['/^whole-receipt\\/([0-9]+)$/','/^part-index\\/([0-9]+)$/','/^original-byte-part\\/([0-9]+)$/','/^prior-finite32-complete-case\\/([0-9]+)$/'])has("runner",text,"exact allowed label grammar");
ordered("runner",['const pending=pendingFor(input);','need(pending.missing_whole_receipts===0,"missing243 receipt suffix blocks execution before any guard, GO read or START");','spent=true;phase="ROOT_GO_READBACK";'],"all243 precedes spent/GO");
const actualOrder=ordered("runner",[
'const goRaw=await base.read(authorizationPin,"complete-source-bound-root-GO");',
'need(canon(authorization)===canon(expectedGrant)',
'capture("complete-source-bound-GO-readback"',
'phase="SINGLE_ORIGINAL_EXECUTOR";executorCalls++;',
'completeReturn=await E.execute(input,authorization,io,E);',
'completeReturnRaw=canon(completeReturn);',
'capture("complete-original-executor-return-before-wrapper-storage"',
'phase="EXECUTOR_RETURN_CAPTURED";'
],"complete GO then original execution then synchronous complete return capture");
ordered("runner",['local.set(key,value);','const returned=state.set(key,value);'],"local value before external state");
ordered("runner",['need(equal(U.identity(value.complete_raw),{bytes:p.bytes,sha256:p.sha256})&&git(value.complete_raw)===p.blob_sha','complete_raw_immutable_reference:identity(p),complete_remote_readback_verified:true'],"complete identity before duplicate-body release");
ordered("bootstrap",['row.complete_response=response;put("main3908-global-durable-bootstrap:response:"+row.ordinal,row);','row.complete_response_JSON_identity=U.identity(JSON.stringify(response));row.complete_response=null;'],"full SOURCE tool response before immutable backpointer release");
ordered("original_executor",['if(input.execute_actual_saved_original_bytes!==true)','need(missing.length===0','const existed=await io.claim("main3908-global1071:"+input.execution_id)','startPin=await publish("START",start);','actualInputPin=await publish("complete-actual-input",{...input,execution_start:startPin});','opened=E.createFiles(','body=await E.reviewGlobal('],"unchanged original gate precedes data");
need((R.match(/await E\.execute\(input,authorization,io,E\)/g)||[]).length===1,"one original actual executor call site");
need((IO.match(/readonly-unknown-create-recovery\//g)||[]).length===1&&(IO.match(/tools\.mcp__codex_apps__github_create_blob\(/g)||[]).length===1,"one unknown probe and one CREATE site; no retry loop");
const persist=R.slice(R.indexOf(" async function persistCapturedOnly()"),R.indexOf(" return Object.freeze({sourceOnly"));
need(persist.length===2588&&!persist.includes("E.execute")&&!persist.includes("E.reviewGlobal")&&!persist.includes("io.read("),"persistence-only body cannot reexecute/read original data");
for(const text of ["execute:instantiate(sourceRaw.executor)","reviewGlobal:instantiate(sourceRaw.review_global)","createFiles:instantiate(sourceRaw.savedfiles)","decodeBase64:codec.decodeBase64"])has("original_prepare",text,"original environment actual interface");
need(!R.includes("inflate")&&!B.includes("inflate")&&!R.includes("archive_url"),"wrapper introduces no compressed-stream/archive interface");
const history=JSON.parse(raws.runner_history),ch=JSON.parse(raws.capture_derivation),saved=JSON.parse(raws.source_bootstrap_result);
need(history.complete_final_source===R&&history.actual_executor_calls===0&&history.all_changes_SOURCE_only===true,"complete original runner construction retained");
need(ch.after===C&&ch.actual===false,"complete capture derivation final body/source-only scope");
need(saved.status==="HOLD_MISSING243_AND_SEPARATE_ROOT_GO"&&saved.original_executor_actual_calls===0&&saved.actual_STARTs===0&&saved.original_or_prior_case_result_reads===0,"saved real SOURCE bootstrap report makes no actual claim");
need(same(saved.complete_original_pending.pending_whole_receipt_ordinals,Array.from({length:243},(_,i)=>828+i)),"saved exact pending243 suffix");
need(saved.complete_bootstrap.whole_source_row_count===60&&saved.complete_bootstrap.unique_whole_source_reads===62,"saved60rows/62whole SOURCE observations");
need(ready.NON_NATIVE_controls.scenarios===11&&ready.NON_NATIVE_controls.checks===74&&raws["author-controls"].includes("current_original_success_fixture_created:false"),"author74 controls remain fake and are not rerun");
return {input,raws,U,G,checks,need,findings,readRoster,ready,manifest:m,pending,bootstrapOrder,actualOrder};
}

async function reviewGlobalDurableRunnerIndependent(input,raws,U,G){
 const q=await reviewGlobalDurableIndependent(input,raws,U,G);
 const {checks,need,findings,readRoster,manifest,pending,bootstrapOrder,actualOrder}=q;
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),whole=s=>({blob_sha:G(s,U),...U.identity(s)});
 const derivations=[];
 function inverse(before,after,edits,label){
  let f=before;
  for(let i=0;i<edits.length;i++){const e=edits[i];need(Number.isSafeInteger(e.offset)&&f.slice(e.offset,e.offset+e.before.length)===e.before,label+" forward coordinate "+i);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  need(f===after,label+" complete forward");
  let r=after;for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(r.slice(e.offset,e.offset+e.after.length)===e.after,label+" reverse coordinate "+i);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
  need(r===before,label+" entire inverse");
  derivations.push({label,before:whole(before),after:whole(after),complete_edits:edits,whole_forward_equal:true,whole_inverse_equal:true});
 }
 const capHistory=JSON.parse(raws.capture_derivation),runHistory=JSON.parse(raws.runner_history);
 inverse(capHistory.before,capHistory.after,capHistory.edits,"capture original six source edits");
 let old=runHistory.complete_initial_source;
 for(let i=0;i<runHistory.stages.length;i++){
  const s=runHistory.stages[i];need(s.before===old&&s.actual_executed!==true,"runner construction continuous complete before "+i);
  inverse(s.before,s.after,s.edits,"runner construction "+i);old=s.after;
 }
 need(old===raws.runner,"full runner construction closes at actual candidate");
 const parse=new Function(raws["lossless-json"])(),P=new Function("return ("+raws.json_types+");")()(U);
 const Capture=new Function(raws.capture+";return createMain3908GlobalCaptureCodec;")()(U,parse);
 const Runner=new Function(raws.runner+";return createMain3908GlobalRootRunner;")();
 const samples=[
 {name:"null-versus-own-undefined",value:{a:null,b:undefined},verify:r=>r.a===null&&Object.hasOwn(r,"b")&&r.b===undefined},
 {name:"lexical-marker-versus-signed-zero",value:{integer:{exact_integer:"1797685553986579978"},decimal:{exact_decimal:"0.10000000000000001"},string:"-0.0",number:-0},verify:r=>r.integer.exact_integer==="1797685553986579978"&&r.decimal.exact_decimal==="0.10000000000000001"&&r.string==="-0.0"&&Object.is(r.number,-0)},
 {name:"arbitrary-and-empty-binary",value:{a:new Uint8Array([0,255,192,128]),b:new Uint8Array(0)},verify:r=>r.a instanceof Uint8Array&&r.a.length===4&&r.a.every((v,i)=>v===[0,255,192,128][i])&&r.b instanceof Uint8Array&&r.b.length===0}
 ];
 const controls=[];
 for(const s of samples){
  const envelope=Capture.pack(s.value),raw=Capture.render(envelope),out=Capture.parse(raw);
  need(s.verify(out)&&!/[^\x00-\x7f]/.test(raw),"NON_NATIVE bounded capture interface "+s.name);
  controls.push({name:s.name,complete_envelope:envelope,complete_rendered_ASCII:raw,pass:true,actual_data:false});
 }
 const toolCalls=[],stateCalls=[],stubCalls=[];
 const tools={
  mcp__codex_apps__github_fetch_blob:a=>{toolCalls.push(a);throw Error("NON_NATIVE_TOOL_MUST_NOT_RUN");},
  mcp__codex_apps__github_create_blob:a=>{toolCalls.push(a);throw Error("NON_NATIVE_CREATE_MUST_NOT_RUN");}
 };
 const state={get:key=>{stateCalls.push({op:"get",key});return undefined;},set:(key,value)=>{stateCalls.push({op:"set",key});throw Error("NON_NATIVE_STATE_MUST_NOT_RUN");}};
 const E={U,P,git:s=>G(s,U),sourceProfilePin:manifest.source_profile,planPin:manifest.complete_global_plan,preparation:{NON_NATIVE:true},
  plan:{complete_originals:Array.from({length:1071},(_,i)=>({saved_whole_receipt:i<828?{NON_NATIVE:true}:null}))},
  execute:async(...args)=>{stubCalls.push(args.length);return{status:"HOLD_MISSING_COMPLETE_ORIGINAL_RECEIPTS",actual_STARTs:0,actual_original_reads:0,actual_case_comparisons:0};}};
 const noBase=()=>{throw Error("NON_NATIVE_BASE_FACTORY_MUST_NOT_RUN");};
 const fake=Runner(E,noBase,Capture,{...manifest,namespace:"NON_NATIVE_INDEPENDENT_GLOBAL_PREFLIGHT"},whole(raws.manifest),tools,state,{NON_NATIVE:true});
 const sourceResult=await fake.sourceOnly();
 need(sourceResult.status==="HOLD_MISSING243_AND_SEPARATE_ROOT_GO"&&stubCalls.length===1&&toolCalls.length===0&&stateCalls.length===0,"NON_NATIVE sourceOnly calls only inert pending stub, no tool/state");
 controls.push({name:"inert SOURCE-only preflight",complete_result:sourceResult,stub_calls:1,tool_calls:0,state_calls:0,actual_START:false});
 const invalid=[
 {...pending,execute_actual_saved_original_bytes:true,execution_id:"non-native-missing"},
 {...pending,execute_actual_saved_original_bytes:true,execution_id:"non-native-reordered",complete_added_saved_whole_receipts:[{ordinal:829,whole_receipt:{blob_sha:"a".repeat(40),bytes:1,sha256:"b".repeat(64)}}]},
 {...pending,execution_start:{NON_NATIVE_OLD_START:true}}
 ];
 for(let i=0;i<invalid.length;i++){
  let rejected=false;try{await fake.execute(invalid[i],null);}catch{rejected=true;}
  need(rejected&&toolCalls.length===0&&stateCalls.length===0&&fake.snapshot().spent===false,"NON_NATIVE input "+i+" refused before any GO/claim/START/state");
  controls.push({name:"blocked preflight "+i,complete_input:invalid[i],rejected:true,tool_calls:0,state_calls:0,actual_START:false});
 }
 const ready=JSON.parse(raws.ready),roster=JSON.parse(raws.roster);
 for(const p of ready.complete_current_source_files){
  const r=roster.files.find(x=>x.path===p.path);
  need(r&&same(r,p),"exact author current-source publication row "+p.path);
 }
 return {
  schema:"heptatorch.global-durable-independent.complete-source-review.v1",
  status:"PASS_SOURCE_BOUND_GLOBAL_RUNNER_AND_FINITE_PREFLIGHT_ONLY",
  complete_source_read_roster:readRoster,
  complete_author_Ready:input.sources.find(x=>x.role==="ready"),
  complete_manifest:whole(raws.manifest),complete_programs:manifest.programs,
  complete_60_SOURCE_rows:JSON.parse(raws["source-read-roster"]).rows,
  complete_interface_findings:findings,
  complete_bootstrap_order:bootstrapOrder,complete_GO_and_capture_order:actualOrder,
  complete_author_source_derivations:derivations,
  complete_finite_NON_NATIVE_controls:controls,
  exact_pending_scope:{missing_ordinals:Array.from({length:243},(_,i)=>828+i),new_original_reads:847,original_case_members_not_reread:224,prior32_results_reused_without_numeric_reexecution:32,global_qualification:"HOLD"},
  complete_initial_locator_error_history:input.complete_initial_locator_error_history,
  complete_checks:checks,checks:checks.length,
  scope:{SOURCE_only:true,production_modified:false,original25MB_SOURCE_preparation_reexecuted:false,author74_controls_reexecuted:false,
   actual_original_executor_calls:0,actual_global_numeric_reader_calls:0,actual_original_payload_reads:0,actual_job_log_or_archive_reads:0,
   actual_decoder_calls:0,actual_STARTs:0,actual_GO:false,native_Python_or_Torch_executed:false,refs_written:false,
   all1071_original_bytes_buffered:false,actual_heap_peak_measured:false,global_qualification:"HOLD"},
  conclusion:"The whole fixed wrapper retains pending243, exact full Root GO, new START/input ordering, immutable-only saved-data permissions and original caps. Unknown CREATE quarantines further IO, including the unchanged executor's failure-publication path. Complete local capture and explicit persistence-only APIs remain distinct. This peer does not reexecute full source preparation or grant actual/global qualification."
 };
}
