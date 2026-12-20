async function reviewMain3908FiniteF32Source(I,U,capture){
"use strict";
if(capture===undefined)capture=()=>{};
const G=new Function("return ("+I.complete_git_source+");")(),git=x=>G(x,U),checks=[],controls=[],id=p=>({bytes:p.bytes,sha256:p.sha256});
function need(v,m,d=null){checks.push({ordinal:checks.length,name:m,passed:!!v,detail:d});if(!v){const e=Error("finite F32 SOURCE review: "+m);e.complete_review=checks;e.detail=d;throw e;}}
function factory(raw,name){return new Function(raw+"\nreturn "+name+";")();}
const profile=JSON.parse(I.complete_profile.raw),sources=I.complete_source_documents,parse=new Function(sources.lossless.raw)(),P=factory(sources.json_types.raw,"createWide840JsonTypes")(U),eq=P.valueEqual;
for(const[name,d]of Object.entries(sources)){need(eq(U.identity(d.raw),id(d.pin)),"complete source UTF8 identity/"+name);need(git(d.raw)===d.pin.blob_sha,"complete source Git identity/"+name);need(eq(d.pin,profile.complete_sources[name]),"source-owned whole module binding/"+name);}
for(const[name,d]of Object.entries({profile:I.complete_profile,plan:I.complete_plan,contract:I.complete_contract,fixture:I.complete_fixture,loader:I.complete_loader,pending:I.complete_pending_input})){need(eq(U.identity(d.raw),id(d.pin))&&git(d.raw)===d.pin.blob_sha,"complete finite fixed input/"+name);}
const plan=parse(I.complete_plan.raw).value,C=P.parse(I.complete_contract.raw).value,F=P.parse(I.complete_fixture.raw).value,T=factory(sources.public_trace.raw,"createMain3908Original48PublicTrace")(U,P,"f32step16"),UTF8=factory(sources.utf8.raw,"createStrictUtf8")(),codec=new Function(sources.codec.raw)();
need(eq(profile.finite_plan,I.complete_plan.pin)&&eq(profile.original_application_contract,I.complete_contract.pin)&&eq(profile.original_fixture,I.complete_fixture.pin),"all exact finite profile data sources");
need(profile.execution_enabled===false&&profile.actual_START===null&&profile.actual_native_source_and_image_bound===false&&profile.global_qualification==="HOLD"&&profile.full_global_reader_complete===false,"all finite source qualification boundaries");
need(plan.complete_cases.length===32&&plan.complete_originals.length===227&&plan.complete_cases.every(c=>c.profile==="f32step16")&&plan.complete_originals.reduce((n,r)=>n+r.complete_original.complete_identity.bytes,0)===26302666,"only the authorized finite32/227 population");
need(eq(plan.expected_population,{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25456}),"unchanged finite public census");
const deriv=JSON.parse(I.complete_case_derivation.raw);need(deriv.complete_before===I.complete_parent_case.raw&&deriv.complete_after===sources.finite_case.raw,"complete parent and finite case bodies");
let current=deriv.complete_before;for(const e of deriv.complete_edits){need(current.slice(e.offset,e.offset+e.before.length)===e.before,"exact complete case edit/"+e.label);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);}
need(current===deriv.complete_after&&deriv.complete_edits.length===6,"six metadata edits reach exact finite case");
for(const e of deriv.complete_edits.slice().reverse()){need(current.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse case edit/"+e.label);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
need(current===I.complete_parent_case.raw,"all four original stages and predicates recovered byte for byte");
const controlsDeriv=JSON.parse(I.complete_controls_derivation.raw),ce=controlsDeriv.edit;
need(controlsDeriv.complete_before.slice(ce.at,ce.at+ce.before.length)===ce.before&&controlsDeriv.complete_before.slice(0,ce.at)+ce.after+controlsDeriv.complete_before.slice(ce.at+ce.before.length)===sources.original_controls.raw,"five original controls add only complete unexpected-failure capture");
need(sources.original_controls.raw.slice(0,ce.at)+ce.before+sources.original_controls.raw.slice(ce.at+ce.after.length)===controlsDeriv.complete_before,"five-control complete inverse");
const originalPython=I.complete_original_python_sources["f32step16/compare_component.py"];
need(eq(U.identity(originalPython.raw),id(originalPython.pin))&&git(originalPython.raw)===originalPython.pin.blob_sha,"entire original Python five-control provenance");
const sourcePairs=[
["bad[16]^=1",'bad[16]^=1'],
["'logical_hex']='00'*32",'logical_hex="00".repeat(32)'],
["badledger[-1]['response']['sha256']='0'*64",'response.sha256="0".repeat(64)'],
["command[5]^=1",'command[5]^=1n'],
["changed_row['cycles'][2]['state_fills'][0]['value']-=1",'event.value-=1']
];for(let i=0;i<sourcePairs.length;i++)need(originalPython.raw.includes(sourcePairs[i][0])&&sources.original_controls.raw.includes(sourcePairs[i][1]),"same original exact negative mutation/"+i);
need(sources.original_controls.raw.includes('caught.name==="Error"')&&sources.original_controls.raw.includes('startsWith("current3908 original48 saved-public semantic: ")'),"only original acceptance-predicate rejection accepted");
const bindingPython=I.complete_original_binding_sources["run_native.py"],refPython=I.complete_original_binding_sources["reference.py"];
for(const [name,d]of Object.entries({"run_native.py":bindingPython,"reference.py":refPython}))need(eq(U.identity(d.raw),id(d.pin))&&git(d.raw)===d.pin.blob_sha,"entire original aggregate producer/"+name);
for(const field of["complete_image_before_after","complete_input_physical_facts","native_case_processes_actual","expected_case_count","binding_path","all_inputs_unchanged","failed_cases"])need(bindingPython.raw.includes(field)&&sources.finite_context.raw.includes(field),"complete current aggregate field API/"+field);
for(const field of["reference_status","inputs_unchanged","rng_unchanged","original_audit","case_source"])need(refPython.raw.includes(field)&&sources.finite_context.raw.includes(field),"complete original reference field API/"+field);
for(const name of ["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"])need(sources.finite_context.raw.includes('"'+name+'"'),"all lossless physical fields/"+name);
need(sources.finite_context.raw.includes('find(x=>x.ordinal===841)')&&sources.finite_context.raw.includes('reported image binding equals original manifest identity only'),"missing841 is identity association and remains unqualified");
const fetchNames=[...sources.durable_io.raw.matchAll(/tools\.(mcp__[A-Za-z0-9_]+)/g)].map(x=>x[1]);need(fetchNames.every(n=>n==="mcp__codex_apps__github_fetch_blob"||n==="mcp__codex_apps__github_create_blob"),"durable IO has only immutable blob capabilities");
for(const term of ["receiveWindow(","inflateZlib(","readJobLog(","unzip(","exec_command("])need(!sources.executor.raw.includes(term)&&!sources.saved_files.raw.includes(term)&&!sources.durable_io.raw.includes(term),"no original transport/native path/"+term);
need(sources.executor.raw.indexOf('startPin=await publish("START"')<sources.executor.raw.indexOf('files=createFiles(')&&sources.executor.raw.indexOf('existed_before===false')<sources.executor.raw.indexOf('files=createFiles('),"new fully read-back START precedes original reader construction");
need(sources.executor.raw.includes('stage="durable-complete-case-result/"+ordinal')&&sources.executor.raw.indexOf('const pin=await publish("case-"')<sources.executor.raw.indexOf('reports.push({ordinal,side:selected.side'),"complete per-case publication before advancing");
need(sources.executor.raw.includes('complete_prior_execution')&&sources.executor.raw.includes('saved_case_prefix_reuse_only===true')&&sources.executor.raw.includes('prior_cases_reused++'),"explicit prior-terminal resume preserves completed case prefix");
const input=P.parse(I.complete_pending_input.raw).value,profilePin=I.complete_profile.pin,E={U,P,T,UTF8,plan,C,F,sourceProfile:profile,sourceProfilePin:profilePin,createFiles:factory(sources.saved_files.raw,"createMain3908FiniteSavedOriginalFiles"),createContext:factory(sources.finite_context.raw,"createMain3908FiniteF32Context"),createCase:factory(sources.finite_case.raw,"createMain3908Original48FiniteCaseReview"),originalControls:factory(sources.original_controls.raw,"reviewMain3908FiniteOriginalFiveControls"),git,parseJSON:parse,decodeBase64:codec.decodeBase64};
const execute=factory(sources.executor.raw,"executeMain3908FiniteF32"),createIO=factory(sources.durable_io.raw,"createMain3908FiniteGithubIO");
async function refusal(name,fn,part){let error=null;try{await fn();}catch(e){error=e;}capture(name,{complete_exception:error?{name:String(error.name),message:String(error.message),stack:String(error.stack),detail:error.detail===undefined?null:error.detail,complete_tool_response:error.complete_tool_response===undefined?null:error.complete_tool_response}:null});need(error!==null&&String(error.message).includes(part),"specific finite refusal/"+name);controls.push({name,kind:"NON_NATIVE_SOURCE_FIXTURE",outcome:"EXPECTED_REFUSAL",error_name:String(error.name),error_message:String(error.message)});return error;}
const pending=await execute(input,null,{},E);need(pending.actual_original_reads===0&&pending.actual_case_comparisons===0&&pending.actual_STARTs===0&&pending.global_qualification==="HOLD","real production pending performs zero original IO");
const actual={...input,execution_id:"non-native-source-fixture",execute_actual_saved_original_bytes:true},grant={status:"GO_FINITE_F32_ORIGINAL32_COMPARISON_ONLY",source_profile:id(profilePin),case_ordinals:plan.complete_cases.map(c=>c.ordinal),native_or_Torch_execution_allowed:false,original_log_or_archive_reads_allowed:false,global_qualification_allowed:false};
await refusal("missing-explicit-GO",()=>execute(actual,null,{},E),"complete explicit");
await refusal("different-case-order",()=>execute(actual,{...grant,case_ordinals:grant.case_ordinals.slice().reverse()},{},E),"complete explicit");
let forbidden=0;const noRead={read:async()=>{forbidden++;throw Error("MUST_NOT_READ");}};
const locked=E.createFiles(U,parse,codec.decodeBase64,git,plan,noRead,null);await refusal("original-read-before-START",()=>locked.readOriginal(0),"durable START");need(forbidden===0,"no callback before durable START");
const permit={execute_actual_saved_original_bytes:true,complete_durable_START:{explicitly_non_native_mock:true},complete_durable_START_readback_verified:true};
const bounded=E.createFiles(U,parse,codec.decodeBase64,git,plan,noRead,permit);await refusal("unlisted-original815minus1",()=>bounded.readOriginal(814),"one authorized original");await refusal("non-F32-case16",()=>bounded.readCase(16),"one fixed F32case");need(forbidden===0,"invalid fixed scope never reads metadata or payload");
const meta=new Map(I.complete_boundary_metadata.map(d=>[d.pin.blob_sha,d.raw]));let bodyRequests=0,decodeCalls=0;const boundary=E.createFiles(U,parse,()=>{decodeCalls++;throw Error("CODEC_MUST_NOT_RUN");},git,plan,{read:async(p,label)=>{if(meta.has(p.blob_sha))return meta.get(p.blob_sha);bodyRequests++;const e=Error("SOURCE_BOUNDARY_BEFORE_FIRST_PAYLOAD");e.stack="NON_NATIVE_SOURCE_BOUNDARY_STACK";throw e;}},permit);
await refusal("real-whole-and-part-metadata-stop-before-body",()=>boundary.readOriginal(0),"SOURCE_BOUNDARY_BEFORE_FIRST_PAYLOAD");need(boundary.read_roster().length===2&&bodyRequests===1&&decodeCalls===0&&boundary.restored_ordinals().length===0,"complete real two-metadata path stops before first payload or decode");

function state(){const m=new Map();return{m,get:k=>m.get(k),set:(k,v)=>m.set(k,v)};}
function found(raw){return{content:[{type:"text",text:"complete non-native fixture body"}],structuredContent:{content:raw},isError:false};}
function absent(){return{content:[{type:"text",text:'GitHub API error 404: {"message":"Not Found","status":"404"}'}],structuredContent:{error_code:"NOT_FOUND",error_data:{message:"Not Found",status:"404"}},isError:true};}
const fixtureRaw="NON_NATIVE_FINITE_IO_FIXTURE\n",fixturePin={blob_sha:git(fixtureRaw),...U.identity(fixtureRaw)};
{
const st=state(),response={content:[{type:"text",text:"non-native fixture missing body"}],structuredContent:{unexpected:"no content"},isError:false};
const x=createIO(U,git,{mcp__codex_apps__github_fetch_blob:async()=>response,mcp__codex_apps__github_create_blob:async()=>{throw Error("NO_CREATE");}},st,"mock/missing-body");
const e=await refusal("whole-read-missing-body-preserves-response",()=>x.read(fixturePin,"fixture"),"whole requested blob body unavailable");
need(eq(e.complete_tool_response,response)&&x.audit().complete_IO[0].status==="MISSING_COMPLETE_BODY","entire missing-body tool response and exact IO state retained");
}
{
const st=state();let gets=0,creates=0;
const x=createIO(U,git,{mcp__codex_apps__github_fetch_blob:async()=>{gets++;return gets===1?absent():found(fixtureRaw);},mcp__codex_apps__github_create_blob:async(a)=>{creates++;need(a.content===fixtureRaw&&a.encoding==="utf-8","exact non-native create body");return{structuredContent:{sha:fixturePin.blob_sha},isError:false};}},st,"mock/known-create");
const p=await x.publish("fixture",fixtureRaw,fixturePin);capture("known-create",{complete_return:p,complete_audit:x.audit(),complete_state:Array.from(st.m)});
need(creates===1&&gets===2&&p.complete_remote_readback_verified===true&&p.existed_before===false&&p.creation_status==="CREATED_AND_VERIFIED","one explicit404 create and complete readback only");
controls.push({name:"known-create-and-full-readback",kind:"NON_NATIVE_SOURCE_FIXTURE",creates,gets,complete_return:p});
}
{
const st=state();let gets=0,creates=0;const unknown={isError:true,structuredContent:{error_code:"UNKNOWN",message:"non-native unknown create outcome"},content:[{type:"text",text:"UNKNOWN"}]};
const x=createIO(U,git,{mcp__codex_apps__github_fetch_blob:async()=>{gets++;return gets===2?found(fixtureRaw):absent();},mcp__codex_apps__github_create_blob:async()=>{creates++;return unknown;}},st,"mock/unknown-create");
const e=await refusal("unknown-create-readonly-probe-and-stop",()=>x.publish("fixture",fixtureRaw,fixturePin),"unknown create retained");
need(creates===1&&gets===2&&x.audit().quarantined===true&&eq(e.complete_tool_response,unknown)&&x.audit().complete_IO[1].readonly_recovery.whole_found===true,"one readonly recovery never upgrades unknown mutation to execution");
const second=fixtureRaw+"SECOND\n",secondPin={blob_sha:git(second),...U.identity(second)};
await refusal("quarantine-forbids-another-create",()=>x.publish("second",second,secondPin),"read-only recovery required");need(creates===1&&gets===3,"quarantine performs no second create");
capture("unknown-create-complete-state",{complete_audit:x.audit(),complete_state:Array.from(st.m)});
}
{
const st=state();let creates=0;st.set("mock/prior-unknown:publication:fixture",{phase:"CREATE_DISPATCHED",expected:fixturePin});
const x=createIO(U,git,{mcp__codex_apps__github_fetch_blob:async()=>absent(),mcp__codex_apps__github_create_blob:async()=>{creates++;throw Error("NO_CREATE");}},st,"mock/prior-unknown");
await refusal("prior-dispatched-mutation-never-recreated",()=>x.publish("fixture",fixtureRaw,fixturePin),"read-only recovery");need(creates===0,"retained unknown state blocks recreate after404");
}
{
const st=state();let reads=0;const x=createIO(U,git,{mcp__codex_apps__github_fetch_blob:async()=>{reads++;return found(fixtureRaw);},mcp__codex_apps__github_create_blob:async()=>{throw Error("NO_CREATE");}},st,"mock/guard");
need(await x.claim("main3908-finite-F32:fixture")===null,"first runtime-local guard acquired");need((await x.claim("main3908-finite-F32:fixture")).status==="CLAIMED_ONCE_IN_THIS_RUNTIME"&&reads===0,"same-runtime guard refuses repeat without remote action");
}
async function mockExecute(name,preexistingStart,failBeforeOriginal){
const completeCaptured=[],pubs=[];let constructed=0;const io={claim:async()=>null,read:async()=>{throw Error("NO_PRIOR_OR_ORIGINAL_READ");},capture:(label,value)=>completeCaptured.push({label,value}),publish:async(label,raw,expected)=>{pubs.push({label,raw,expected});return{...expected,complete_remote_readback_verified:true,existed_before:label==="START"?preexistingStart:false,creation_status:label==="START"&&preexistingStart?"PREEXISTING_VERIFIED":"CREATED_AND_VERIFIED"};}};
const e={...E,createFiles:()=>{constructed++;const x=Error("NON_NATIVE_STOP_BEFORE_ANY_ORIGINAL");x.stack="NON_NATIVE_SOURCE_FIXTURE_STACK";throw x;},createContext:()=>{throw Error("NO_CONTEXT_AFTER_STOP");}};
const r=await execute({...actual,execution_id:"non-native-"+name},grant,io,e);
capture("complete-executor-fixture/"+name,{complete_return:r,complete_captures:completeCaptured,complete_publications:pubs,original_reads:0,original_compares:0,remote_mutations:0});
need(r.status==="FAIL_OR_INCOMPLETE_FINITE_EXECUTION"&&r.complete_terminal.counts.case_original_members_read===0&&r.complete_terminal.global_qualification==="HOLD"&&r.complete_terminal.actual_native_source_and_image_bound===false,"exact original-free failure terminal/"+name);
if(preexistingStart)need(constructed===0&&pubs.map(p=>p.label).join(",")==="START,complete-terminal"&&r.complete_terminal.complete_failure.message.includes("cannot reuse"),"preexisting durable START blocks reader construction");
else need(constructed===1&&pubs.map(p=>p.label).join(",")==="START,complete-actual-input,complete-terminal"&&r.complete_terminal.complete_failure.message==="NON_NATIVE_STOP_BEFORE_ANY_ORIGINAL","complete START and actual input saved before first reader");
controls.push({name,kind:"NON_NATIVE_SOURCE_FIXTURE",publication_labels:pubs.map(p=>p.label),original_payload_reads:0,original_case_comparisons:0,reader_constructions:constructed,terminal_status:r.status});
}
await mockExecute("preexisting-start",true,false);
await mockExecute("new-start-before-original",false,true);
{
const events=[],io={claim:async()=>null,read:async()=>{throw Error("NO_READ");},capture:(label,value)=>events.push({label,value}),publish:async()=>{const e=Error("NON_NATIVE_UNKNOWN_START_CREATE");e.stack="NON_NATIVE_SOURCE_FIXTURE_STACK";e.complete_tool_response={mock:true,error_code:"UNKNOWN_CREATE"};throw e;}};
const r=await execute({...actual,execution_id:"non-native-terminal-failure"},grant,io,E);capture("complete-double-storage-failure",{complete_return:r,complete_captures:events,remote_mutations:0,original_payload_reads:0});
need(r.status==="FAIL_TERMINAL_STORAGE"&&r.complete_terminal.complete_failure.message==="NON_NATIVE_UNKNOWN_START_CREATE"&&r.complete_terminal_publication_failure.message==="NON_NATIVE_UNKNOWN_START_CREATE"&&r.complete_terminal.counts.case_original_members_read===0,"primary START failure and terminal publication failure both retained");
controls.push({name:"primary-plus-terminal-storage-failure",kind:"NON_NATIVE_SOURCE_FIXTURE",status:r.status,first_error:r.complete_terminal.complete_failure.message,storage_error:r.complete_terminal_publication_failure.message,original_payload_reads:0});
}
const rawMap=new Map(Object.values(sources).map(d=>[d.pin.blob_sha,d.raw]));for(const d of[I.complete_profile,I.complete_plan,I.complete_contract,I.complete_fixture])rawMap.set(d.pin.blob_sha,d.raw);let sourceReads=0;
const loader=factory(I.complete_loader.raw,"loadMain3908FiniteF32"),loaded=await loader(I.complete_pending_input.raw,I.complete_pending_input.pin,{readSource:async(p,label)=>{need(rawMap.has(p.blob_sha),"only fixed metadata/source read/"+label);sourceReads++;return rawMap.get(p.blob_sha);},authorization:null});
const loadedRaw=JSON.stringify(loaded,null,2)+"\n";need(loadedRaw===I.complete_expected_pending.raw,"entire production pending result equals frozen complete original");need(sourceReads===17&&loaded.actual_original_part_reads===0&&loaded.actual_complete_original_files_restored===0&&loaded.complete_IO===null,"real loader17 source reads and zero actual IO");
return{schema:"heptatorch.main3908.original48.finite-F32-complete-SOURCE-review.v1",status:"PASS_COMPLETE_FINITE_SOURCE_AND_NON_NATIVE_BOUNDARIES_ONLY",checks:checks.length,complete_checks:checks,complete_non_native_controls:controls,complete_source_profile:I.complete_profile.pin,complete_loader:I.complete_loader.pin,complete_pending_result:I.complete_expected_pending.pin,complete_parent_case:I.complete_parent_case.pin,complete_case_derivation:I.complete_case_derivation.pin,original_five_negative_controls_executed_on_actual_case:false,original_payload_reads:0,actual_original_decodes:0,actual_case_comparisons:0,actual_STARTs:0,actual_remote_mutations_during_controls:0,native_or_Torch_executed:false,full_fixture_diagnostics_captured_separately:true,fixture_diagnostic_stack_frames_excluded_from_replay_equality:true,actual_native_source_and_image_bound:false,global_qualification:"HOLD",full_global_reader_complete:false};
}
