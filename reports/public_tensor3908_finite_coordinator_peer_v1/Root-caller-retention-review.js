async function reviewTensorFiniteRootCallerRepair(input,readWhole){
"use strict";
const U=new Function(input.identity_source)(),git=new Function("return ("+input.git_source+");")(),G=raw=>git(raw,U),checks=[],reads=[];
const need=(v,label)=>{if(!v)throw Error("finite Root caller peer: "+label);checks.push({ordinal:checks.length,label,status:"PASS"});};
const s={};
for(const [role,p] of Object.entries(input.sources)){const raw=await readWhole(p,role),id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw)===p.blob_sha,"complete original SOURCE "+role);s[role]=raw;reads.push({role,pin:p});}
const before=s.before,after=s.after;
const A=before.match(/[^\n]*\n|[^\n]+$/g)||[],B=after.match(/[^\n]*\n|[^\n]+$/g)||[];
const dp=Array.from({length:A.length+1},()=>new Uint16Array(B.length+1));
for(let i=A.length-1;i>=0;i--)for(let j=B.length-1;j>=0;j--)dp[i][j]=A[i]===B[j]?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
let i=0,j=0,offset=0,pending=null;const edits=[];
const flush=()=>{if(pending){edits.push(pending);pending=null;}};
while(i<A.length||j<B.length){
 if(i<A.length&&j<B.length&&A[i]===B[j]){flush();offset+=A[i].length;i++;j++;continue;}
 if(!pending)pending={ordinal:edits.length,character_start:offset,before:"",after:""};
 if(j<B.length&&(i===A.length||dp[i][j+1]>dp[i+1][j]))pending.after+=B[j++];
 else{pending.before+=A[i];offset+=A[i++].length;}
}
flush();
let f=before;
for(const e of edits.slice().reverse()){need(f.slice(e.character_start,e.character_start+e.before.length)===e.before,"exact forward source edit "+e.ordinal);f=f.slice(0,e.character_start)+e.after+f.slice(e.character_start+e.before.length);}
need(f===after,"whole corrected caller source exact");
let reverse=after,delta=0;
for(const e of edits){e.after_character_start=e.character_start+delta;delta+=e.after.length-e.before.length;}
for(const e of edits.slice().reverse()){need(reverse.slice(e.after_character_start,e.after_character_start+e.after.length)===e.after,"exact inverse source edit "+e.ordinal);reverse=reverse.slice(0,e.after_character_start)+e.before+reverse.slice(e.after_character_start+e.after.length);}
need(reverse===before,"whole original failed caller reconstructed");
for(const anchor of [
 'orderedRequest.ordered_members.length===185&&orderedRequest.ordered_members.every((n,i)=>n===i+3)',
 'prepared.source.actual_tools===0&&prepared.source.actual_member_decodes===0&&prepared.source.actual_payload_reads===0&&prepared.source.ref_writes===0',
 'for(const key of ["checkpoint","member_index","post_ref_proof"])parentRaw[key]=await readSource(orderedRequest.starting_parent[key]);',
 'template.complete_starting_parent.next_member===3&&template.complete_GO!==null',
 'JSON.stringify(full(go.raw))===JSON.stringify(go.pin)&&JSON.stringify(J(go.raw).value)===JSON.stringify(go.value)',
 'const start=prepared.START(go.value,go.pin,goPub.commit);',
 'JSON.stringify(full(start.raw))===JSON.stringify(start.pin)',
 'authorization:"ROOT_REVIEWED_TENSOR188_FINITE_ORDERED_COORDINATOR_V1"',
 'GO:go.pin,GO_publication:goPub.commit,START:start.pin,START_publication:startPub.commit',
 'expected_head:state.get("dev_head"),expected_tree:state.get("dev_tree")',
 'require_all_paths_new:true',
 'await handle.run(actual)',
 'complete_data_packet:a?.complete_data_packet??null,complete_portable:a?.complete_portable??null,complete_raw:a?.complete_raw??null,complete_identity:a?.complete_identity??null',
 'JSON.stringify(full(frontier.raw))===JSON.stringify(frontier.pin)',
 'save(frontier.raw,prefix+"/complete-final-control-frontier.capture.json")',
 'result.complete_completed_members.length===185&&status.complete_member_ordinals.length===185&&local.capture_primary.return_present&&frontier!==null',
 'public_tensor_qualified:false,numerical_qualification:false,full_rewrite_qualified:false',
 'final_capture_remote_persistence_claimed_only_after_this_publication:true'
])need(before.includes(anchor)&&after.includes(anchor),"unchanged full interface predicate "+anchor);
need((after.match(/await handle\.run\(actual\)/g)||[]).length===1,"single finite handle invocation");
need(after.indexOf("retained.complete_local=local;")<after.indexOf("io=makeIO("),"caller-owned local retention before fallible IO construction");
need(after.includes('Object.getPrototypeOf(retained)===null&&Object.isExtensible(retained)&&Object.keys(retained).length===0'),"fresh empty caller-owned retention precondition");
need(after.includes('retained.complete_original_Root_throw={present:true,value:e};\n try{state.set('),"exact original Root throw retained before external state");
need(after.includes('}catch(captureError){\n  secondary("Root-failure-capture",captureError);'),"capture exception remains separate");
need(after.includes('try{retained.complete_final_IO=io.audit();}catch(e){secondary("finally-IO-audit",e);}'),"finally audit cannot mask primary");
need(after.includes('try{state.set(ns+":LastStage",local.stage);}catch(e){secondary("finally-stage-state",e);}'),"finally state cannot mask primary");
need(after.includes('retained.complete_original_handle=handle;'),"same-handle callable retained independently");
need(after.includes('retained.complete_original_capture_failure_getter=completeGetterAfterCaptureFailure;'),"same-handle capture failure getter retained");
need(after.indexOf("local.primary.complete_original_return=await handle.run(actual)")<after.indexOf("const primaryCapture=cap(local.primary)"),"original return retained before capture");
need(after.indexOf("local.primary.complete_original_throw=e;")<after.indexOf("const primaryCapture=cap(local.primary)"),"original throw retained before capture");
const rc=JSON.parse(s.root_controls),r=rc.complete_value.complete_events[0].complete_value.complete_value.complete_value;
need(r.schema==="heptatorch.Root.tensor188.Root-caller-retention-regression.v1"&&r.status==="PASS_SOURCE_ONLY","complete saved Root control status");
need(r.checks.length===53&&r.checks.every(x=>x.passed===true)&&r.cases.length===13,"all thirteen complete saved Root cases and53 assertions");
need(rc.complete_value.complete_Root_intrinsic_stack_reads.length===61,"all61 original Root Error stack observations retained");
const run=new Function(after+";return executeTensor188FiniteRoot44;")(),cases=[];
const encode=v=>{if(v===undefined)return{value_type:"undefined"};if(v===null)return null;if(typeof v==="number"&&Object.is(v,-0))return{value_type:"number",exact_decimal:"-0"};if(Array.isArray(v))return v.map(encode);if(v&&typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,encode(x)]));return v;};
const specs=[{name:"object",primary:{NON_NATIVE:"original"}},{name:"null",primary:null},{name:"undefined",primary:undefined},{name:"false",primary:false},{name:"negative-zero",primary:-0},{name:"combined-secondary",primary:{NON_NATIVE:"combined"},combined:true},{name:"IO-construction",primary:false,setup:true},{name:"entered-state",primary:null,entered:true}];
for(const spec of specs){
 const map=new Map(),events=[],retained=Object.create(null),captureThrow=spec.combined?undefined:{NON_NATIVE:"capture",case:spec.name};let mockedSourceReads=0,externalCalls=0,thrown=false,caught;
 const D={U,T:{},G,J:JSON.parse,C:{pack:v=>v,render:JSON.stringify},CF:()=>({required(){throw captureThrow;},snapshot(){return{};}}),tools:{},retained,
 state:{get:k=>map.get(k),set:(k,v)=>{events.push({kind:"state-set",key:k,value:v});if(spec.entered&&k==="TensorFiniteActual44:Entered")throw spec.primary;if(spec.combined&&["TensorFiniteActual44:CompleteOriginalRootThrow","TensorFiniteActual44:LastStage","TensorFiniteActual44:CompleteRootSecondary"].includes(k))throw null;map.set(k,v);}},
 freeze:async()=>{externalCalls++;throw{NON_NATIVE:"forbidden-freeze"};},publish:async()=>{externalCalls++;throw{NON_NATIVE:"forbidden-publish"};},
 makeIO:()=>{if(spec.setup)throw spec.primary;return{audit:()=>{events.push({kind:"audit"});if(spec.combined)throw-0;return{NON_NATIVE:true,actual_IO:0};}};},
 progress:v=>{events.push({kind:"progress",value:v});if(spec.combined)throw false;},
 readSource:async()=>{mockedSourceReads++;throw spec.primary;},
 prepareSource:"async function prepareTensor188FiniteCoordinator(input,readWhole){return readWhole(input);}",
 sourceInput:{source_publications:{single_member:"7842f6d47fdead0dc8f6e68013882df32895a703"}},
 orderedRequest:{coordinator_scope:"EXPLICIT_NON_NATIVE_ROOT_CALLER_REPAIR_"+spec.name,ordered_members:Array.from({length:185},(_,n)=>n+3)},
 sourcePublication:"1234567890123456789012345678901234567890",callerPin:input.sources.after};
 try{await run(D);}catch(e){thrown=true;caught=e;}
 need(thrown&&Object.is(caught,spec.primary),spec.name+": exact original value rethrown");
 need(retained.complete_original_Root_throw.present===true&&Object.is(retained.complete_original_Root_throw.value,spec.primary),spec.name+": exact strong original retention");
 need(retained.complete_local.primary.return_present===false&&retained.complete_local.primary.throw_present===false,spec.name+": no finite member invocation");
 need(retained.complete_local.secondary.some(x=>x.stage==="Root-failure-capture"&&Object.is(x.complete_original_throw,captureThrow)),spec.name+": capture failure separately retained");
 need(mockedSourceReads===(spec.setup||spec.entered?0:1)&&externalCalls===0,spec.name+": no external GO START member or ref call");
 if(spec.combined){
  for(const [stage,value] of [["original-Root-throw-state",null],["Root-failure-capture",undefined],["progress-notification",false],["finally-IO-audit",-0],["finally-stage-state",null],["finally-secondary-state",null]])
   need(retained.complete_local.secondary.some(x=>x.stage===stage&&x.original_throw_present===true&&Object.is(x.complete_original_throw,value)),"combined exact secondary "+stage);
 }
 cases.push({name:spec.name,scope:"EXPLICIT_NON_NATIVE_FAKE_SOURCE_FAILURE_NO_NETWORK",complete_original_value:encode(spec.primary),complete_caught_value:encode(caught),didThrow:thrown,complete_caller_owned_retention:encode(retained),complete_state_and_progress_events:encode(events),mocked_source_reads:mockedSourceReads,external_calls:externalCalls});
}
return{schema:"heptatorch.tensor188.Root-caller-independent-retention-peer.v1",status:"PASS_EXACT_SOURCE_DELTA_AND_EIGHT_EXPLICIT_NON_NATIVE_CASES",checks:checks.length,complete_checks:checks,complete_reads:reads,whole_before:input.sources.before,whole_after:input.sources.after,complete_source_edits:edits,complete_before_raw:before,complete_after_raw:after,complete_original_saved_Root_controls:input.sources.root_controls,Root_controls_reexecuted:false,Root_saved_controls:{cases:13,assertions:53,complete_Error_stack_observations:61},complete_independent_cases:cases,original_finding_preserved:input.sources.original_finding,actual_GO_START_member_or_ref_calls:0,original_log_or_payload_reads:0,core_ten_sources_changed:false,full185_models_reexecuted:false};
}
