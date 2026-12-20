async function reviewMain3908Fixed1071CollectionSource(input,U,UTF8,Git,parseJSON){
"use strict";
const checks=[],controls=[],complete=[];
const need=(v,s)=>{if(!v)throw Error("collection SOURCE review: "+s);checks.push(s);};
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const source=new Map();
for(const row of input.complete_sources){
 need(!source.has(row.role),"unique complete input role "+row.role);
 const raw=row.complete_raw,id=U.identity(raw);
 need(typeof raw==="string"&&id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&Git.gitBlob(UTF8.encode(raw))===row.pin.blob_sha,"complete whole input identity "+row.role);
 source.set(row.role,raw);complete.push({role:row.role,pin:bare(row.pin)});
}
const raw=role=>{need(source.has(role),"whole input present "+role);return source.get(role);};
const data=role=>{const x=parseJSON(raw(role));need(x.stats.complete_parse&&x.stats.duplicate_keys_rejected&&x.stats.all_unsafe_numeric_lexemes_preserved,"lossless full metadata "+role);return x.value;};
const seed=data("fixed-inputs"),profile=data("profile"),sourceInput=data("source-input");
const Plan=new Function(raw("original/plan_admission")+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal;
const originalJoin=new Function(raw("original/collection_join")+";return createMain3908Fixed1071CollectionJoin;")();
const P=new Function(raw("provenance")+";return createMain3908Fixed1071PreservedExecutionProvenance;")()(U,Git,UTF8,eq);
const create=new Function(raw("join")+";return createMain3908Fixed1071CollectionConvergence;")();
const prepare=new Function(raw("prepare")+";return prepareMain3908Fixed1071PreservedCollection;")();
need(seed.original_sources.collection_join.blob_sha==="b82ced78b5193990e2da7adbb62155def6b3adfe"&&seed.original_sources.plan_admission.blob_sha==="2b1ce2780ec33afa9461383268c72f617d3d3ccf"&&seed.original_sources.window.blob_sha==="40c74ffcc79090a28d88455c73cb85b886363715","three original implementations are fixed unchanged");
for(const k of ["programs","utilities","original_sources","complete_plan_inputs","complete_terminal_pins","histories"])need(eq(profile[k],seed[k]),"entire profile binding "+k);
need(profile.actual_collection_execution_enabled===false&&profile.actual_root_authorization===null&&sourceInput.source_publication===null&&sourceInput.actual_invocation===null&&sourceInput.execution_start===null&&sourceInput.original_logs===null&&sourceInput.payloads===null,"published SOURCE has no actual authorization, payload or START");
for(const marker of [
"original_window0_failure_reclassified:false","original_window10_execution_status:\"UNKNOWN\"","original_window13_execution_status:\"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED\"",
"historical_W10_readonly_stream_calls:30","current_stream_or_archive_decodes:0","current_original_window_calls:0","current_Git_CREATES:0",
"const result=await original.join(token,profile.complete_terminal_pins);",
"completeReturnRaw=JSON.stringify(out)+\"\\n\"",
"pendingRaw=raw;","throw e;","events.length<4096","p.bytes<=16777216",
"if(n===10&&part.ordinal>=1019)","binding.ordinal>=913&&binding.ordinal<=933"
])need(raw("join").includes(marker),"complete SOURCE preserves required boundary "+marker);
need(!/\.\s*(?:receiveWindow|finalizeFile|inflate|decodeChunks|member|create_blob|fetch_blob)\s*\(/.test(raw("join")),"new join has no archive, window or Git mutation API calls");
need(raw("join").includes('new Set(["c9524ed3a622ea546ef6f0f1388fa8bdac17e171"])')&&raw("join").includes("denied.add(o.log.blob_sha)")&&raw("join").includes("denied.add(r.complete_canonical_base64_blob.blob_sha)"),"explicit original UNKNOWN, log and canonical-payload exclusion");
need(raw("join").includes('for(const[name,p]of Object.entries(profile.complete_plan_inputs))')&&raw("join").includes("const token=Plan.admit(admission);planCalls++"),"actual path requires complete original Plan admission");
need(raw("prepare").includes('profile.actual_collection_execution_enabled===false')&&!raw("prepare").includes("Plan.admit(")&&!raw("prepare").includes("original.join("),"SOURCE preparation only constructs original factories");
const plan=data("plan"),terminals=[],windows=[],histories={};
let countParts=0,countFiles=0;
const allOrdinals=new Set(),allFiles=new Set();
const names=["Set up job","Checkout exact complete fixed1071 streaming receiver","Admit all complete source files and exact CPython before any original bytes","Check the same complete fixed source and original selection","Download exactly the prepared artifact ID from this run","Validate all handoff bytes and emit this full bounded original window","Retain complete failure metadata without repeating successful original windows","Always preserve complete delivery and failure evidence","Post Checkout exact complete fixed1071 streaming receiver","Complete job"];
const ids=[155998393412,155998393432,155998393565,155998393466,155998393560,155998393434,155998393410,155998393384,155998393470,155998393490,155998393416,155998393446,155998394797,155998395309,155998394994,155998394974];
const metaPin=role=>input.complete_sources.find(x=>x.role===role).pin;
for(let n=0;n<16;n++){
 const t=data("terminal/"+n),w=data("window/"+n),start=data("start/"+n);terminals.push(t);windows.push(w);
 need(P.samePin(metaPin("terminal/"+n),profile.complete_terminal_pins[n])&&P.samePin(metaPin("window/"+n),t.complete_window_result)&&P.samePin(metaPin("start/"+n),t.complete_start),"complete actual saved terminal/window/START source association "+n);
 need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===n&&w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===n,"actual byte-completion metadata interface "+n);
 need(eq(t.complete_part_indexes.map(p=>p.ordinal),plan.complete_windows[n].complete_part_ordinals)&&eq(w.complete_parts.map(p=>p.ordinal),plan.complete_windows[n].complete_part_ordinals),"fixed part population and all saved index references "+n);
 need(eq(t.complete_finished_files.map(p=>p.ordinal),plan.complete_windows[n].file_ordinals.filter(o=>Math.max(...plan.complete_files[o].complete_parts.map(p=>p.window))===n)),"all expected whole-file finishes "+n);
 need(w.complete_encoded_characters<=4194304&&w.complete_raw_bytes_including_index_and_proof<=67108864,"original window caps retained "+n);
 need(eq(start.complete_input_identity,t.complete_input_identity),"each own START/input identity "+n);
 if(n!==10&&n!==13)need(start.schema==="heptatorch.main3908.fixed1071.actual-window-START.v1"&&start.window===n&&start.actual_run===50555634386,"original per-window START shape "+n);
 const o=t.complete_official_originals,run=data("official/"+o.run.blob_sha),jobs=data("official/"+o.jobs.blob_sha),arts=data("official/"+o.artifacts.blob_sha);
 for(const role of ["run","jobs","artifacts"])need(P.samePin(metaPin("official/"+o[role].blob_sha),o[role]),"complete own snapshot pin "+n+" "+role);
 need(run.id===50555634386&&run.run_attempt===1&&run.head_sha==="a7453c6b8938297a9565c2a8e888c967635c18e2"&&run.workflow_id===460868530&&run.path===".github/workflows/hia-main3908-original48-streaming-receive.yml"&&run.event==="push","original producer tuple "+n);
 const matches=jobs.jobs.filter(j=>j.id===ids[n]);need(jobs.total_count===jobs.jobs.length&&jobs.jobs.length===17&&matches.length===1,"complete own17 jobs and exact window job "+n);const job=matches[0];
 need(job.name==="deliver ("+n+")"&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success"&&eq(job.steps.map(x=>x.name),names)&&job.steps.every((x,i)=>x.status==="completed"&&x.conclusion===(i===6?"skipped":"success")),"all actual10 producer steps "+n);
 const artifacts=arts.artifacts.filter(a=>a.id===17337107491);need(arts.total_count===arts.artifacts.length&&artifacts.length===1,"complete original own artifact list "+n);const a=artifacts[0];
 need(a.name==="hia-main3908-original48-streaming-handoff-50555634386-1"&&a.size_in_bytes===65963053&&a.digest==="sha256:1dc5839833c3fee702d9cc6373f7bf1c3faa74d0a707fc559cfd34e81c6c7bb7"&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"same exact original handoff "+n);
 need(w.actual_job===job.id&&eq(w.complete_official_input_identities,Object.fromEntries(Object.entries(o).map(([k,p])=>[k,{bytes:p.bytes,sha256:p.sha256}]))),"each own window official/log identity association "+n);
 for(const p of w.complete_parts){need(!allOrdinals.has(p.ordinal),"no metadata interval duplication "+p.ordinal);allOrdinals.add(p.ordinal);}
 for(const p of t.complete_finished_files){need(!allFiles.has(p.ordinal),"no metadata whole-file duplication "+p.ordinal);allFiles.add(p.ordinal);}
 countParts+=w.complete_parts.length;countFiles+=t.complete_finished_files.length;
}
need(countParts===1333&&allOrdinals.size===1333&&countFiles===1086&&allFiles.size===1086,"complete planned collection populations, not whole receipt verification");
for(const name of ["w0","w10","w13"]){const h={pins:profile.histories[name]};for(const role of Object.keys(h.pins)){h[role]=data("history/"+name+"/"+role);need(P.samePin(metaPin("history/"+name+"/"+role),h.pins[role]),"whole preserved history pin "+name+"/"+role);}histories[name]=h;}
const positive=[];
positive.push(P.validate0(terminals[0],histories.w0,need));
positive.push(P.validate10(terminals[10],windows[10],histories.w10,need));
positive.push(P.validate13(terminals[13],histories.w13,need));
const file913=data("control/W13_new913"),logical=P.validate13File(file913,terminals[13],need);
need(logical.blob_sha==="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"&&logical.bytes===2379&&logical.sha256==="9254c67715f6053a415bd605e241be6eb44ab3d4e8e3d3000611f25be046768d","positive complete original logical913 binding without original GET/CREATE");
const clone=v=>JSON.parse(JSON.stringify(v));
function refuse(name,mutate,call){
 const c={t0:clone(terminals[0]),t10:clone(terminals[10]),t13:clone(terminals[13]),w10:clone(windows[10]),h0:clone(histories.w0),h10:clone(histories.w10),h13:clone(histories.w13),f913:clone(file913)};
 mutate(c);let rejected=false,value;
 try{call(c,(ok,label)=>{if(!ok)throw label;});}catch(e){rejected=true;value=e;}
 need(rejected&&typeof value==="string","NON_NATIVE exact refusal "+name);
 controls.push({name,scope:"NON_NATIVE_SAVED_METADATA_COPY",rejected,complete_thrown_string:value,original_data_modified:false});
}
refuse("W0 original failure relabelled PASS",x=>x.h0.failure.status="PASS",(x,n)=>P.validate0(x.t0,x.h0,n));
refuse("W0 prior43 old receipt mutated",x=>x.t0.complete_finished_files[0].ordinal=1,(x,n)=>P.validate0(x.t0,x.h0,n));
refuse("W10 original UNKNOWN relabelled completed",x=>x.t10.complete_independent_continuation.original_execution_status="PASS",(x,n)=>P.validate10(x.t10,x.w10,x.h10,n));
refuse("W10 historical30 decode calls erased",x=>x.h10.readonly.counts.compressed_stream_decodes=0,(x,n)=>P.validate10(x.t10,x.w10,x.h10,n));
refuse("W10 original old START substituted",x=>x.t10.complete_independent_continuation.complete_old_START=x.h10.pins.start,(x,n)=>P.validate10(x.t10,x.w10,x.h10,n));
refuse("W10 prior27 complete original part altered",x=>x.h10.readonly.complete_recovered_part_indexes[0].complete_observed_part_record.complete_part.end_exclusive++,(x,n)=>P.validate10(x.t10,x.w10,x.h10,n));
refuse("W13 original failure relabelled success",x=>x.h13.failure.status="PASS",(x,n)=>P.validate13(x.t13,x.h13,n));
refuse("W13 old UNKNOWN CREATE retried",x=>x.h13.start.old_unknown_CREATE_retried=true,(x,n)=>P.validate13(x.t13,x.h13,n));
refuse("W13 old70 complete receipt altered",x=>x.t13.complete_finished_files[0].ordinal=0,(x,n)=>P.validate13(x.t13,x.h13,n));
refuse("W13 explicit404 probe relabelled success",x=>x.h13.probe.complete_value.complete_response.isError=false,(x,n)=>P.validate13(x.t13,x.h13,n));
refuse("W13 missing logical original913 identity",x=>x.f913.complete_independent_continuation.original_complete_receipt_logical_identity=null,(x,n)=>P.validate13File(x.f913,x.t13,n));
refuse("W13 new receipt native qualification forged",x=>x.f913.complete_independent_continuation.native_or_application_qualified=true,(x,n)=>P.validate13File(x.f913,x.t13,n));
refuse("W13 base physical value altered",x=>{const k=Object.keys(x.f913.original_physical)[0];x.f913.original_physical[k]="NON_NATIVE_CHANGED";},(x,n)=>P.validate13File(x.f913,x.t13,n));
refuse("W13 logical913 original was created claim",x=>x.f913.complete_independent_continuation.original_complete_receipt_created_by_this_continuation=true,(x,n)=>P.validate13File(x.f913,x.t13,n));
let sourceReads=0;
const bySHA=new Map(input.complete_sources.map(x=>[x.pin.blob_sha,x]));
const prepared=await prepare(sourceInput,async(p,role)=>{sourceReads++;const r=bySHA.get(p.blob_sha);need(r&&P.samePin(r.pin,p),"pending preparation fixed SOURCE only "+role);return r.complete_raw;});
need(prepared.source_receipt.original_Plan_admit_calls===0&&prepared.source_receipt.original_CollectionJoin_calls===0&&prepared.pending().actual_join_calls===0&&prepared.snapshot().claimed===false,"SOURCE prepare never admits actual Plan or calls original Join");
let unauthorizedReads=0,refusedPending=false;
try{await prepared.runActual("ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1",async()=>{unauthorizedReads++;throw "NON_NATIVE: must not read";});}catch(e){refusedPending=String(e?.message||e).includes("real published SOURCE");}
need(refusedPending&&unauthorizedReads===0&&prepared.snapshot().claimed===false,"pending null publication rejects before any metadata read/claim");
controls.push({name:"pending null publication",scope:"NON_NATIVE",refused:true,metadata_reads:0,actual_claim:false});
const runtimeProfile=Object.assign({},profile,{self_pin:sourceInput.complete_profile});
for(const [name,value]of [["null",null],["undefined",undefined],["object",{scope:"NON_NATIVE_ORIGINAL_THROW",nested:{unchanged:true}}]]){
 let reads=0,planCalls=0,joinCalls=0;
 const fakePlan={equal:eq,admit(){planCalls++;throw "NON_NATIVE: Plan admission forbidden";},data(){throw "NON_NATIVE: Plan data forbidden";}};
 const fakeJoin=()=>({join(){joinCalls++;throw "NON_NATIVE: Join forbidden";}});
 const c=create(U,UTF8,Git,parseJSON,fakePlan,fakeJoin,P,runtimeProfile);
 let caught=false,caughtValue;
 try{await c.review({schema:"heptatorch.main3908.fixed1071.collection-convergence-invocation.v1",authorization:"ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1",mode:"join-saved-metadata-only",source_publication:"0000000000000000000000000000000000000000",complete_profile:sourceInput.complete_profile},async()=>{reads++;throw value;});}catch(e){caught=true;caughtValue=e;}
 const snapshot=c.snapshot(),own=c.getOriginalThrow();
 need(caught&&caughtValue===value&&own.threw===true&&own.value===value&&snapshot.original_throw_present===true&&snapshot.original_throw===value&&reads===1&&planCalls===0&&joinCalls===0&&snapshot.complete_metadata_events.length===1&&snapshot.complete_metadata_events[0].status==="CALLBACK_THROW","NON_NATIVE original "+name+" thrown value preserved");
 controls.push({name:"typed "+name+" callback throw",scope:"NON_NATIVE",first_metadata_callback_calls:reads,complete_thrown_value:{type:name,value:name==="undefined"?null:value},original_value_reference_preserved:true,Plan_admission_calls:0,original_Join_calls:0});
}
return{schema:"heptatorch.main3908.fixed1071.collection-convergence-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACES_AND_NON_NATIVE_CONTROLS_ONLY",checks:checks.length,complete_checks:checks,complete_source_inputs:complete,complete_preserved_provenance_observations:positive,complete_positive_logical913_identity:logical,complete_NON_NATIVE_controls:controls,NON_NATIVE_controls:controls.length,complete_pending_SOURCE_receipt:prepared.source_receipt,actual_original_Plan_admit_calls:0,actual_original_CollectionJoin_calls:0,actual_payload_reads:0,original_job_log_API_calls:0,archive_or_stream_decodes:0,Git_CREATES:0,refs_written:false,metadata_population_only:{parts:countParts,whole_receipt_references:countFiles,actual_whole_receipts_reviewed:1,individual_part_index_bodies_reviewed:0},full_collection_result:null,native_or_Torch_executed:false,numerical_qualification:false,whole_project_status:"HOLD"};
}
