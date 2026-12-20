async function replayTensor188SingleMemberDriverSource(input,readWhole,onCompleteNON_NATIVECase){
"use strict";
const need=(v,m)=>{if(!v)throw Error("single-member source replay: "+m);};
need(input&&input.schema==="heptatorch.public.tensor3908.single-member-source-replay-input.v1"&&input.mode==="SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY","explicit SOURCE mode");
need(typeof readWhole==="function"&&typeof onCompleteNON_NATIVECase==="function","whole SOURCE reader and complete per-case capture sink");
const rows=input.complete_source_rows,allowed=new Map(rows.map(p=>[p.blob_sha,p])),texts=new Map(),reads=[];
for(const p of rows)need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete fixed source identity");
need(allowed.size===rows.length,"unique closed source roster");
const rawIdentity=await readWhole(input.identity,"identity"),U=new Function(rawIdentity)();
need(U.identity(rawIdentity).bytes===input.identity.bytes&&U.identity(rawIdentity).sha256===input.identity.sha256,"complete identity implementation");
let Git=null,UTF8=null;
async function read(p,role){
 const fixed=allowed.get(p?.blob_sha);need(fixed&&fixed.bytes===p.bytes&&fixed.sha256===p.sha256,"closed exact SOURCE identity "+role);
 if(!texts.has(p.blob_sha)){const raw=p.blob_sha===input.identity.blob_sha?rawIdentity:await readWhole(p,role);need(typeof raw==="string","whole SOURCE text");const a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256,"entire SOURCE bytes "+role);if(Git)need(Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"entire SOURCE Git identity "+role);texts.set(p.blob_sha,raw);reads.push({role,...p});}
 return texts.get(p.blob_sha);
}
await read(input.identity,"identity");UTF8=new Function(await read(input.utf8,"utf8")+";return createStrictUtf8();")();Git=new Function(await read(input.git_identity,"git")+";return createReceiptGitBlobIdentity;")()(UTF8);
for(const[sha,raw]of texts)need(Git.gitBlob(UTF8.encode(raw))===sha,"whole initial Git identity");
const id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)}),json=raw=>JSON.parse(raw),string=v=>JSON.stringify(v,null,2)+"\n";
need(await read(input.replay_program,"replay")===replayTensor188SingleMemberDriverSource.toString()+"\n","whole executed replayer");
const ledger=json(await read(input.complete_derivations,"complete derivations")),inverse=[];
for(const g of ledger.groups){
 need(JSON.stringify(id(g.complete_before))===JSON.stringify(g.before_identity)&&JSON.stringify(id(g.complete_after))===JSON.stringify(g.after_identity),"whole before and after "+g.name);
 let raw=g.complete_before;
 for(const e of g.edits){need(JSON.stringify(id(raw))===JSON.stringify(e.complete_input)&&raw.slice(e.character_offset,e.character_offset+e.old.length)===e.old,"exact forward input "+g.name);raw=raw.slice(0,e.character_offset)+e.replacement+raw.slice(e.character_offset+e.old.length);need(JSON.stringify(id(raw))===JSON.stringify(e.complete_output),"exact forward output "+g.name);}
 need(raw===g.complete_after,"full forward equality "+g.name);
 for(const e of [...g.edits].reverse()){need(raw.slice(e.character_offset,e.character_offset+e.replacement.length)===e.replacement,"exact inverse span "+g.name);raw=raw.slice(0,e.character_offset)+e.old+raw.slice(e.character_offset+e.replacement.length);}
 need(raw===g.complete_before,"full inverse equality "+g.name);inverse.push({name:g.name,edits:g.edits.length,before:g.before_identity,after:g.after_identity,whole_forward_and_reverse_equal:true});
}
const sourceInput=json(await read(input.source_input,"SOURCE input"));
need(sourceInput.driver_publication===null,"no invented driver publication");
const prepareSource=await read(input.prepare,"prepare"),prepare=new Function(prepareSource+";return prepareTensor188SingleMemberDriver;")();
const prepared=await prepare(sourceInput,read);
const constructor=new Function(await read(input.source_construction_control,"source construction control")+";return inspectTensor188SingleMemberPrepared;")();
const sourceResult=constructor(prepared),sourceRaw=string(sourceResult);
need(sourceRaw===await read(input.expected_source_construction,"expected source construction"),"complete real SOURCE prepare and same-cell construction exact");
const sources={};for(const[key,p]of Object.entries(input.complete_control_sources))sources[key]=await read(p,"control/"+key);
const control=new Function(await read(input.control_program,"NON_NATIVE controls")+";return controlTensor188SingleMemberDriver;")();
const completeCases=[];
const result=await control(sources,async data=>{
 need(data&&data.unexpected_failure!==true&&typeof data.raw==="string"&&JSON.stringify(id(data.raw))===JSON.stringify(data.pin),"complete NON_NATIVE case before caller persistence");
 await onCompleteNON_NATIVECase(data);
 completeCases.push({case:data.case,complete_current_capture:data.pin});
});
const projection={...result,cases:result.cases.map(({complete_case_result,...rest})=>rest)},projectionRaw=string(projection);
need(projectionRaw===await read(input.expected_control_projection,"expected controls"),"entire deterministic controls exact; stack text is separately preserved");
need(completeCases.length===12&&result.checks_count===202&&sourceResult.checks_count===12,"the fixed necessary suites, no actual operation");
return{schema:"heptatorch.public.tensor3908.single-member-source-fresh-replay.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_CONTROLS_ONLY",complete_source_reads:reads,unique_complete_source_objects:texts.size,complete_source_bytes:[...texts.values()].reduce((n,s)=>n+U.identity(s).bytes,0),complete_inverse_review:inverse,complete_source_construction:sourceResult,complete_control_result:result,complete_deterministic_control_projection:projection,complete_current_control_captures:completeCases,complete_source_construction_identity:id(sourceRaw),complete_control_projection_identity:id(projectionRaw),full_original_stack_captures_equal_to_author_not_claimed:true,real_wrapper_runner_and_phase_used_with_synthetic_operations:true,actual_tools:0,actual_payload_reads:0,actual_member_decodes:0,actual_GO_START_or_refs:0,old_execution_status:"UNKNOWN",single_member_scope_only:true,outer_member_scheduler_not_implemented_or_reviewed:true};
}
