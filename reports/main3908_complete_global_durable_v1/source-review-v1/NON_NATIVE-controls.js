async function reviewMain3908GlobalDurableControls(input){
 "use strict";
 const U=new Function(input.identity)(),G=new Function(input.git+";return gitBlobSha;")(),git=raw=>G(raw,U);
 const P=new Function("return ("+input.json_types+");")()(U),parse=new Function(input.lossless_json)();
 const Capture=new Function(input.capture+";return createMain3908GlobalCaptureCodec;")()(U,parse),Base=new Function(input.durable_IO+";return createMain3908CompleteGlobalGithubIO;")();
 const Runner=new Function(input.root_runner+";return createMain3908GlobalRootRunner;")(),Execute=new Function("return ("+input.executor+");")();
 const checks=[],diagnostics=[],scenarios=[],need=(v,m)=>{if(!v)throw Error("NON_NATIVE global durable controls: "+m);checks.push(m);};
 const raw=v=>P.canonical(v)+"\n",pin=text=>({blob_sha:git(text),...U.identity(text)});
 async function rejects(fn,label){let caught=false,error;try{await fn();}catch(e){caught=true;error=e;}need(caught,label);return error;}
 function fixture(name,options={}){
  const blobs=new Map(),memory=new Map(),calls=[],seen=[],namespace="NON_NATIVE_GLOBAL_DURABLE:"+name;
  const planPin=pin("NON_NATIVE_plan"),schedulePin=pin("NON_NATIVE_schedule");
  const priorRaw='{"NON_NATIVE_PRIOR_RESULT":true}\n',priorPin=pin(priorRaw);blobs.set(priorPin.blob_sha,priorRaw);
  const sourceProfile={status:"SOURCE_READY_GLOBAL_ACTUAL_PENDING",execution_enabled:false,complete_global_plan:planPin,complete_read_schedule:schedulePin};
  const profilePin=pin(raw(sourceProfile));
  const originals=Array.from({length:1071},(_,n)=>({complete_original:{ordinal:n,complete_parts:[]},saved_part_indexes:null,saved_whole_receipt:n<828?pin("NON_NATIVE_saved_receipt_"+n):null}));
  const plan={status:"SOURCE_READY_GLOBAL_ACTUAL_PENDING",execution_enabled:false,global_qualification:"HOLD",complete_originals:originals,
   original:{run_id:1,job_id:2,head:"0000000000000000000000000000000000000000",attempt:1},
   complete_manifest:pin("NON_NATIVE_manifest"),complete_prior_finite32:{complete_case_results:[{ordinal:0,result:priorPin}]}};
  const schedule={complete_operations:Array.from({length:847},(_,n)=>({file_ordinal:n})),complete_case_order:Array.from({length:96},(_,n)=>n)};
  const bare={schema:"heptatorch.main3908.original48.complete-global-execution-input.v1",source_profile:{bytes:profilePin.bytes,sha256:profilePin.sha256},execution_id:null,
   execute_actual_saved_original_bytes:false,execution_start:null,prior_global_execution:null,complete_added_saved_whole_receipts:[]};
  const E={U,P,git,plan,planPin,readSchedule:schedule,sourceProfile,sourceProfilePin:profilePin,preparation:{NON_NATIVE:true},execute:Execute,
   createFiles:()=>({read_roster:()=>[],restored_ordinals:()=>[]}),reviewGlobal:async(_E,io)=>{
    seen.push("NON_NATIVE_REVIEW_ONLY");
    const result=await io.read(priorPin,"prior-finite32-complete-case/0");need(result===priorRaw,"fake saved prior body is complete "+name);
    const value={NON_NATIVE_DERIVED_RESULT:true,exact_ns:{exact_integer:"1797685553986579978"},fraction:{exact_decimal:"0.10000000000000001"},...(options.syntheticPadding?{NON_NATIVE_terminal_storage_padding:"x".repeat(options.syntheticPadding)}:{})},text=raw(value),expected=pin(text);
    io.capture("NON_NATIVE_before_publication",{complete_raw:text,expected});const got=await io.publish("NON_NATIVE-result",text,expected);
    return {status:"NON_NATIVE_DERIVED_REPORT_ONLY",complete_result_pin:got,complete_value:value};
   }};
  if(options.earlyRead)E.execute=async(_input,_auth,io)=>io.read(priorPin,"prior-finite32-complete-case/0");
  const manifest={schema:"heptatorch.main3908.complete-global.durable-source-manifest.v1",namespace,source_profile:profilePin,complete_global_plan:planPin,
   programs:{NON_NATIVE:true},complete_source_read_roster:pin("NON_NATIVE_source_roster"),complete_pending_input_raw:raw(bare),actual_START:null,actual_GO:null};
  const manifestPin=pin(raw(manifest));
  const tools={mcp__codex_apps__github_fetch_blob:async request=>{
   calls.push({operation:"GET",complete_request:request});
   if(blobs.has(request.blob_sha))return {isError:false,structuredContent:{sha:request.blob_sha,content:blobs.get(request.blob_sha)},content:[{type:"text",text:"NON_NATIVE complete immutable body"}]};
   return {isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404,fixture:name}},content:[{type:"text",text:"NON_NATIVE complete404"}]};
  },mcp__codex_apps__github_create_blob:async request=>{
   calls.push({operation:"CREATE",complete_request:request});const sha=git(request.content);
   if(options.unknownCreate){if(options.unknownCreate==="found")blobs.set(sha,request.content);throw null;}
   blobs.set(sha,request.content);return {isError:false,structuredContent:{sha},content:[{type:"text",text:"NON_NATIVE whole create result"}]};
  }};
  const state={get:key=>memory.get(key),set:(key,value)=>{
   if(options.captureReturnFailure&&key===namespace+":capture:complete-original-executor-return-before-wrapper-storage")throw undefined;
   if(options.failUnknownState&&key.includes(":git:publication:")&&value.phase==="UNKNOWN_CREATE_OUTCOME")throw null;
   memory.set(key,value);
  }};
  const runner=Runner(E,Base,Capture,manifest,manifestPin,tools,state,{NON_NATIVE_BOOTSTRAP:true});
  const actual={...bare,execution_id:"non-native-"+name,execute_actual_saved_original_bytes:true,
   complete_added_saved_whole_receipts:Array.from({length:243},(_,i)=>({ordinal:828+i,whole_receipt:pin("NON_NATIVE_added_receipt_"+(828+i))}))};
  function grant(changed=false){let value=runner.expectedAuthorization(actual);if(changed)value={...value,native_Python_or_Torch_execution_allowed:0};const text=raw(value),p=pin(text);blobs.set(p.blob_sha,text);return {value,pin:p};}
  function oldStart(auth){
   const start={schema:"heptatorch.main3908.original48.complete-global-durable-START.v1",status:"STARTED",execution_id:actual.execution_id,source_profile:profilePin,
    complete_actual_bare_input_identity:U.identity(raw(actual)),complete_global_plan:planPin,complete_read_schedule:schedulePin,complete_authorization:auth,
    complete_prior_finite32:plan.complete_prior_finite32,complete_known828_receipts_preserved:true,complete_missing243_receipt_additions:actual.complete_added_saved_whole_receipts,
    complete_case_order:schedule.complete_case_order,original:plan.original,complete_manifest:plan.complete_manifest,actual_original_reads_before_START:0,
    actual_saved_case_results_read_before_START:0,global_qualification:"HOLD",native_Python_or_Torch_executed:false};
   const text=raw(start),p=pin(text);blobs.set(p.blob_sha,text);return p;
  }
  return {runner,E,manifest,manifestPin,actual,bare,grant,oldStart,blobs,memory,calls,seen};
 }

 const finish=(name,f,returned)=>{scenarios.push({name,complete_snapshot:f.runner.snapshot(),complete_return:returned===undefined?null:returned,complete_tool_calls:f.calls,complete_fake_review_entries:f.seen,complete_local_fallback:f.runner.completeLocalFallback()});};
 {
  const sample={binary:[new Uint8Array(0),new Uint8Array([255]),new Uint8Array([0,255]),new Uint8Array([0,127,255])],large:1797685553986579978n,
   exact:{exact_integer:"1797685553986579978"},decimal:{exact_decimal:"0.10000000000000001"},missing:undefined,negativeZero:-0,fraction:0.1,unsafeNumber:9007199254740992,positiveInfinity:Infinity,negativeInfinity:-Infinity,nan:NaN,text:"完整 \ud83d\udcdd"};
  const envelope=Capture.pack(sample),text=Capture.render(envelope),restored=Capture.parse(text);
  need(!/[^\x00-\x7f]/.test(text),"capture persistence uses complete ASCII envelope");
  for(let i=0;i<4;i++)need(restored.binary[i] instanceof Uint8Array&&restored.binary[i].length===i&&restored.binary[i].every((v,j)=>v===sample.binary[i][j]),"complete binary length "+i+" roundtrip");
  need(restored.large===sample.large&&restored.exact.exact_integer===sample.exact.exact_integer&&restored.decimal.exact_decimal===sample.decimal.exact_decimal,"BigInt and original unsafe integer/decimal lexemes remain exact");
  need(Object.hasOwn(restored,"missing")&&restored.missing===undefined&&Object.is(restored.negativeZero,-0),"undefined own field and signed zero remain distinct");
  for(const key of ["fraction","unsafeNumber","positiveInfinity","negativeInfinity","nan"])need(Object.is(restored[key],sample[key]),"exact binary64 direct scalar roundtrip "+key);
  need(restored.text===sample.text,"Unicode text without normalization");
  const bad=JSON.parse(text);bad.binary_fields[1].base64="AB==";bad.binary_fields[1].base64_identity=U.identity("AB==");
  await rejects(()=>Capture.unpack(bad),"noncanonical base64 pad bits refused");
  const cyclic={};cyclic.self=cyclic;await rejects(()=>Capture.pack(cyclic),"cyclic capture cannot silently truncate");
  scenarios.push({name:"reversible-capture",complete_envelope:envelope,complete_rendered_text:text});
 }
 {
  const f=fixture("pending"),r=await f.runner.sourceOnly();
  need(r.status==="HOLD_MISSING243_AND_SEPARATE_ROOT_GO"&&r.complete_original_pending.pending_whole_receipt_ordinals.length===243,"unchanged original executor exact pending243");
  need(f.calls.length===0&&f.memory.size===0&&f.seen.length===0&&f.runner.snapshot().spent===false,"source-only creates no actual guard START capture or data IO");
  await rejects(()=>f.runner.execute({...f.bare,execute_actual_saved_original_bytes:true,execution_id:"non-native-missing"},null),"missing suffix stops before any actual GO/guard");
  need(f.calls.length===0&&f.memory.size===0&&f.runner.snapshot().original_executor_actual_calls===0,"missing actual input is zero IO and zero original executor");
  const invalid=[
   {...f.actual,execution_start:pin("NON_NATIVE_old_START")},
   {...f.actual,complete_added_saved_whole_receipts:[{ordinal:827,whole_receipt:pin("NON_NATIVE_replacement")}]},
   {...f.actual,complete_added_saved_whole_receipts:[{ordinal:829,whole_receipt:pin("NON_NATIVE_out_of_order")}]},
   {...f.actual,complete_added_saved_whole_receipts:[{ordinal:828,whole_receipt:{...pin("NON_NATIVE_large"),bytes:1048577}}]},
   {...f.actual,source_profile:{bytes:f.E.sourceProfilePin.bytes+1,sha256:f.E.sourceProfilePin.sha256}}
  ];
  for(let i=0;i<invalid.length;i++)await rejects(()=>f.runner.execute(invalid[i],null),"invalid pre-admission input "+i+" rejected");
  need(f.calls.length===0&&f.runner.snapshot().spent===false,"all invalid inputs stop before single-attempt guard");
  finish("pending-and-input-refusals",f,r);
 }
 {
  const f=fixture("normal",{syntheticPadding:180000}),g=f.grant(),r=await f.runner.execute(f.actual,g.pin),s=f.runner.snapshot();
  need(r.status==="COMPLETE_ORIGINAL_EXECUTOR_RETURN_CAPTURED_SCOPE_UNCHANGED"&&r.complete_original_executor_return.status==="NON_NATIVE_DERIVED_REPORT_ONLY","original unchanged executor completes synthetic future route");
  need(s.original_executor_actual_calls===1&&f.seen.length===1&&s.complete_return_captured,"one original executor and complete local return capture");
  const getIndex=sha=>f.calls.findIndex(c=>c.operation==="GET"&&c.complete_request.blob_sha===sha);
  const start=r.complete_original_START,actual=r.complete_actual_input;
  need(start.creation_status==="CREATED_AND_VERIFIED"&&actual.complete_remote_readback_verified===true,"complete fake START and actual input real-shaped readback");
  const startCreate=f.calls.findIndex(c=>c.operation==="CREATE"&&git(c.complete_request.content)===start.blob_sha);
  const inputCreate=f.calls.findIndex(c=>c.operation==="CREATE"&&git(c.complete_request.content)===actual.blob_sha);
  const prior=f.E.plan.complete_prior_finite32.complete_case_results[0].result;
  need(getIndex(g.pin.blob_sha)<startCreate&&startCreate<inputCreate&&inputCreate<getIndex(prior.blob_sha),"GO then START then actual input then only fake prior-body read");
  need(s.complete_capture_slots.some(c=>c.label==="NON_NATIVE_before_publication"&&Capture.unpack(c.complete_reversible_envelope).complete_raw===null),"verified immutable publication replaces duplicate full pending body");
  const beforeExecutor=s.original_executor_actual_calls,stored=await f.runner.persistCapturedOnly();
  need(stored.status==="PASS_COMPLETE_CAPTURED_ROOT_RETURN_STORAGE_ONLY"&&stored.original_executor_actual_calls===beforeExecutor&&f.seen.length===1,"persistence-only never calls executor or review again");
  need(stored.parts.length>=2,"multiple custody fragments exercise nonzero offsets");
  let joined="",offset=0;for(let i=0;i<stored.parts.length;i++){const p=stored.parts[i],piece=f.blobs.get(p.blob_sha);
   need(p.index===i&&p.byte_offset===offset&&p.character_offset===offset&&p.bytes<=675000&&p.complete_remote_readback_verified===true,"terminal part complete offset and cap "+i);
   need(piece!==undefined&&git(piece)===p.blob_sha&&raw(U.identity(piece))===raw({bytes:p.bytes,sha256:p.sha256}),"terminal part full immutable content "+i);joined+=piece;offset+=p.bytes;}
  need(offset===stored.whole.bytes&&git(joined)===stored.whole.blob_sha&&raw(U.identity(joined))===raw({bytes:stored.whole.bytes,sha256:stored.whole.sha256}),"whole terminal fragments exact EOF and identity");
  const decoded=Capture.parse(joined);need(decoded.complete_original_executor_return.status==="NON_NATIVE_DERIVED_REPORT_ONLY"&&decoded.global_qualification==="HOLD","complete stored terminal remains reversible and original scope unchanged");
  await rejects(()=>f.runner.execute(f.actual,g.pin),"second original executor attempt refused");
  await rejects(()=>f.runner.persistCapturedOnly(),"second terminal persistence attempt refused");
  finish("normal-future-shape-and-persist-only",f,{returned:r,stored});
 }
 {
  const f=fixture("go-scalar"),g=f.grant(true),r=await f.runner.execute(f.actual,g.pin);
  need(r.complete_outer_failure!==null&&r.original_executor_actual_calls===0,"numeric zero cannot replace false in full Root GO");
  need(f.calls.length===1&&f.calls[0].operation==="GET"&&f.seen.length===0,"invalid whole GO performs only its complete read");
  finish("strict-complete-GO-scalar-kind",f,r);
 }
 {
  const f=fixture("old-start"),g=f.grant(),old=f.oldStart(g.value),r=await f.runner.execute(f.actual,g.pin);
  need(r.complete_original_executor_return.status==="FAIL_OR_INCOMPLETE_GLOBAL_EXECUTION"&&r.complete_original_START===null,"preexisting immutable START refused");
  need(f.calls.every(c=>c.operation!=="CREATE")&&f.seen.length===0,"old START never causes CREATE or original-data review");
  need(f.calls.some(c=>c.operation==="GET"&&c.complete_request.blob_sha===old.blob_sha),"old START rejection uses complete matching original bytes");
  finish("old-START",f,r);
 }
 {
  const f=fixture("old-guard"),g=f.grant();
  f.memory.set(f.manifest.namespace+":git:GUARD:main3908-global1071:"+f.actual.execution_id,{status:"NON_NATIVE_prior_guard"});
  const r=await f.runner.execute(f.actual,g.pin);
  need(r.complete_outer_failure!==null&&f.calls.length===1&&f.seen.length===0,"preexisting local claim stops after only GO read");
  need(!f.calls.some(c=>c.operation==="CREATE"),"no replacement START for old runtime guard");
  finish("old-runtime-claim",f,r);
 }
 {
  const f=fixture("early-read",{earlyRead:true}),g=f.grant(),r=await f.runner.execute(f.actual,g.pin);
  need(r.complete_outer_failure!==null&&f.calls.length===1&&f.seen.length===0,"direct early saved-data read refused before START");
  finish("early-data-read-refusal",f,r);
 }
 for(const mode of ["found","absent"]){
  const f=fixture("unknown-"+mode,{unknownCreate:mode}),g=f.grant(),r=await f.runner.execute(f.actual,g.pin),s=f.runner.snapshot();
  const creates=f.calls.filter(c=>c.operation==="CREATE"),unknown=s.complete_base_IO.unknown_creates;
  need(creates.length===1&&unknown.length===1&&s.complete_base_IO.quarantined&&s.stopped,"unknown CREATE quarantines wrapper exactly once "+mode);
  need(unknown[0].complete_exception.complete_thrown_value.type==="null","original thrown null retained "+mode);
  const recovery=s.complete_base_IO.complete_IO.filter(x=>x.label.startsWith("readonly-unknown-create-recovery/"));
  need(recovery.length===1,"exactly one optional recovery probe when capture succeeds "+mode);
  const createRecord=s.complete_base_IO.complete_IO.find(x=>x.operation==="CREATE_GIT_BLOB");
  need(createRecord.readonly_recovery.whole_found===(mode==="found"),"complete readonly recovery existence result retained "+mode);
  need(f.calls.length===4&&f.seen.length===0,"no extra original failure publication probe after quarantine "+mode);
  await rejects(()=>f.runner.persistCapturedOnly(),"quarantined terminal persistence refused "+mode);
  await rejects(()=>f.runner.execute(f.actual,g.pin),"quarantined executor retry refused "+mode);
  finish("unknown-create-"+mode,f,r);
 }
 {
  const f=fixture("unknown-state",{unknownCreate:"found",failUnknownState:true}),g=f.grant(),r=await f.runner.execute(f.actual,g.pin),s=f.runner.snapshot();
  need(f.calls.filter(c=>c.operation==="CREATE").length===1&&s.complete_base_IO.quarantined&&s.stopped,"unknown CREATE plus state failure remains quarantined");
  need(s.complete_base_IO.complete_IO.filter(x=>x.label.startsWith("readonly-unknown-create-recovery/")).length===0,"state failure may stop before optional readonly probe");
  need(s.complete_base_IO.unknown_creates[0].complete_exception.complete_thrown_value.type==="null"&&s.complete_state_write_failures[0].complete_original_exception.complete_thrown_value.type==="null","tool and secondary state null recorded separately");
  need(s.complete_state_write_failures[0].complete_pending_value.complete_value.complete_raw!==undefined&&f.seen.length===0,"complete failed state value retained with no data review");
  await rejects(()=>f.runner.persistCapturedOnly(),"failed state blocks automatic terminal persistence");
  finish("unknown-create-and-secondary-state",f,r);
 }
 {
  const f=fixture("return-capture",{captureReturnFailure:true}),g=f.grant(),r=await f.runner.execute(f.actual,g.pin),s=f.runner.snapshot(),count=f.calls.length;
  need(s.complete_return_captured&&r.complete_original_executor_return.status==="NON_NATIVE_DERIVED_REPORT_ONLY","complete original return retained before capture throws");
  need(r.complete_outer_failure.complete_thrown_value.type==="undefined"&&s.complete_state_write_failures.length===1,"original capture undefined failure is explicit");
  need(f.runner.completeLocalFallback().some(x=>x.key.endsWith(":capture:complete-original-executor-return-before-wrapper-storage")),"complete pending return locally retained before failing external state");
  await rejects(()=>f.runner.persistCapturedOnly(),"return-capture failure blocks further remote storage");
  need(f.calls.length===count&&f.seen.length===1,"no recapture replay or remote IO after original capture failure");
  finish("complete-return-capture-undefined",f,r);
 }
 return {schema:"heptatorch.main3908.complete-global.durable-NON_NATIVE-controls.v1",status:"PASS_NON_NATIVE_GLOBAL_WRAPPER_BOUNDARIES",
  checks:checks.length,complete_checks:checks,scenario_count:scenarios.length,complete_scenarios:scenarios,complete_diagnostics:diagnostics,
  real_Git_tool_calls:0,actual_STARTs:0,original_logs_read:0,original_case_or_payload_bytes_read:0,original_codec_calls:0,native_Python_or_Torch_executed:false,refs_changed:false,
  source_only_pending_missing_receipts:243,current_original_success_fixture_created:false,global_qualification:"HOLD"};
}
