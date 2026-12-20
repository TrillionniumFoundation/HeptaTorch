function inspectTensor188SingleMemberPrepared(prepared){
"use strict";
const checks=[],refusals=[],calls={tools:0,state_get:0,state_set:0},need=(v,m)=>{if(!v)throw Error("single-member pure construction: "+m);checks.push({label:m,pass:true});};
const tools=Object.create(null);
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob","mcp__codex_apps__github_fetch","mcp__codex_apps__github_create_tree","mcp__codex_apps__github_create_commit","mcp__codex_apps__github_update_ref"])tools[name]=()=>{calls.tools++;throw Error("NON_NATIVE forbidden actual tool");};
const state={get(){calls.state_get++;throw Error("NON_NATIVE forbidden state read");},set(){calls.state_set++;throw Error("NON_NATIVE forbidden state write");}},env={tools,state};
need(typeof prepared.open==="function"&&typeof prepared.status==="function","same-cell executable SOURCE preparation retained");
const input=prepared.first_member_input,parent=prepared.first_parent_raw,go=prepared.root_GO_raw;
need(prepared.source.status==="HOLD_DRIVER_PUBLICATION_AND_ROOT_AUTHORIZATION"&&prepared.source.driver_publication===null,"pending actual driver publication");
need(input.member_ordinal===2&&input.complete_parent.publication==="ebcc35ac21d3659d73fae1b5d2d36515e492eca3"&&input.complete_parent.proof_publication==="90cad3702d9a719155137e87017ef20da2ccec6c","real member1 committed checkpoint and original post-ref proof");
function reject(label,fn){let e,threw=false;try{fn();}catch(x){threw=true;e=x;}need(threw,label);refusals.push({label,name:e.name,message:e.message});}
reject("skip ordinal3 with only member1 parent refused",()=>prepared.open({...input,member_ordinal:3,driver_scope:"source-refuse-skip"},parent,go,env,null));
reject("uncommitted parent proof refused",()=>prepared.open({...input,complete_parent:{...input.complete_parent,proof_publication:null},driver_scope:"source-refuse-uncommitted"},parent,go,env,null));
const item=prepared.open(input,parent,go,env,null);
need(item.source_pending.actual_started===false&&item.source_pending.member_ordinal===2&&item.status().issued===false,"real original wrapper is only constructed");
need(item.source_pending.intent===null&&item.source_pending.publication_START===null&&item.source_pending.checkpoint===null,"no manufactured future phase result");
need(item.source_pending.old_execution_status==="UNKNOWN"&&prepared.status().old_execution_status==="UNKNOWN","old g16:244 remains UNKNOWN");
need(item.retainedMember()===item.retainedMember(),"one retained original member object");
reject("same prepared ordinal cannot be reopened",()=>prepared.open(input,parent,go,env,null));
need(calls.tools===0&&calls.state_get===0&&calls.state_set===0,"zero actual/fake tool invocations or state IO during construction");
need(prepared.status().opened_ordinals.length===1&&prepared.status().opened_ordinals[0]===2&&prepared.status().automatic_member_loop===false&&prepared.status().automatic_retry===false,"one manual member only; no retry or next member");
return{schema:"heptatorch.public.tensor3908.single-member-source-construction-controls.v1",status:"PASS_SOURCE_PREPARE_AND_PURE_REAL_WRAPPER_CONSTRUCTION_ONLY",checks,checks_count:checks.length,refusals,calls,complete_source_preparation:prepared.source,first_input:input,complete_source_pending_template:item.source_pending,actual_run_called:false,actual_payload_reads:0,actual_decoder_calls:0,actual_GO_START_created:false,ref_writes:0,old_execution_status:"UNKNOWN"};
}
