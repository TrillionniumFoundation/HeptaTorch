async function checkMain3908F64GuardWithNonNativeState(beforeRaw,afterRaw,U,git){
"use strict";
const checks=[],cases=[];
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("NON_NATIVE F64 guard control: "+label);}
function setup(raw,label){
 const stateMap=new Map(),calls=[];let toolCalls=0;
 const state={get:key=>{calls.push({operation:"GET_NON_NATIVE_STATE",key});return stateMap.get(key);},set:(key,value)=>{calls.push({operation:"SET_NON_NATIVE_STATE",key,value});stateMap.set(key,value);}};
 const noTool=async()=>{toolCalls++;throw Error("forbidden real or fake Git tool dispatch in claim-only control");};
 const tools={mcp__codex_apps__github_fetch_blob:noTool,mcp__codex_apps__github_create_blob:noTool};
 const factory=new Function(raw+"\nreturn createMain3908FiniteGithubIO;")();
 const io=factory(U,git,tools,state,"NON_NATIVE_F64_GUARD_"+label);
 return{io,calls,stateMap,toolCalls:()=>toolCalls};
}
function completeError(e){return{name:e?.name||null,message:String(e?.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null};}
async function rejected(ctx,name,label){
 const before=ctx.calls.length;let error=null;
 try{await ctx.io.claim(name);}catch(e){error=completeError(e);}
 need(error&&error.name==="Error"&&error.message==="main3908 finite durable IO: one specific execution guard","exact original guard rejection "+label);
 need(ctx.calls.length===before&&ctx.toolCalls()===0,"rejected guard performs no state or tool IO "+label);
 cases.push({label,name,status:"EXPECTED_SOURCE_GUARD_REJECTION",complete_error:error,new_state_calls:ctx.calls.slice(before),tool_calls:ctx.toolCalls()});
}
const legacy=setup(beforeRaw,"ORIGINAL"),fixed=setup(afterRaw,"DERIVED");
await rejected(legacy,"main3908-finite-F64:non-native-control","original_rejects_actual_F64_prefix");
const name="main3908-finite-F64:non-native-control",first=await fixed.io.claim(name);
need(first===null&&fixed.calls.length===2&&fixed.stateMap.size===1,"fixed first claim is accepted once in explicit NON_NATIVE state");
const entry=Array.from(fixed.stateMap.values())[0];
need(entry.status==="CLAIMED_ONCE_IN_THIS_RUNTIME"&&entry.name===name,"original complete claim record unchanged");
cases.push({label:"derived_accepts_F64_once",name,status:"EXPECTED_SOURCE_GUARD_ACCEPTANCE",result:first,complete_state_calls:fixed.calls.slice(),complete_state_value:entry});
const repeated=await fixed.io.claim(name);
need(repeated===entry&&fixed.calls.length===3&&fixed.stateMap.size===1,"repeat returns same existing guard without second write");
cases.push({label:"derived_repeated_F64_guard",name,status:"EXPECTED_ORIGINAL_GUARD_REUSE_RESULT",result:repeated,complete_state_calls:fixed.calls.slice()});
await rejected(fixed,"main3908-finite-F32:non-native-control","derived_rejects_old_F32_prefix");
await rejected(fixed,"main3908-finite-F64:"+"x".repeat(129),"original_complete_length_cap_preserved");
const oldName="main3908-finite-F32:non-native-control",oldAccepted=await legacy.io.claim(oldName);
need(oldAccepted===null&&legacy.stateMap.size===1,"original unchanged F32 acceptance remains valid");
cases.push({label:"unchanged_original_accepts_F32",name:oldName,status:"EXPECTED_ORIGINAL_F32_ACCEPTANCE",complete_state_calls:legacy.calls.slice()});
need(legacy.toolCalls()===0&&fixed.toolCalls()===0,"zero Git API calls");
need([...legacy.stateMap.values(),...fixed.stateMap.values()].every(v=>v.status!=="START"&&v.status!=="STARTED"),"no actual START constructed");
return{schema:"heptatorch.main3908.finite-F64.guard-fix.NON_NATIVE-controls.v1",status:"PASS_EXACT_GUARD_ONLY_NON_NATIVE_CONTROLS",complete_before:{blob_sha:git(beforeRaw),...U.identity(beforeRaw)},complete_after:{blob_sha:git(afterRaw),...U.identity(afterRaw)},checks:checks.length,complete_checks:checks,complete_cases:cases,complete_original_fake_state_calls:legacy.calls,complete_derived_fake_state_calls:fixed.calls,real_tool_calls:0,actual_payload_reads:0,actual_STARTs:0,actual_decoder_or_numeric_calls:0,native_or_Torch_calls:0,scope:"Only the original and one-literal-derived claim method is invoked with explicit nonnative in-memory state and non-dispatching Git stubs."};
}