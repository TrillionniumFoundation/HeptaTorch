function verify_original32_current_draft(A,B){
"use strict";
function need(v,m){if(!v)throw Error(m)}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b)}
function p(s){return B.pin(s)}
function region(s,start,end){const a=s.indexOf(start),b=s.indexOf(end,a);need(a>=0&&b>a,"complete code region");return s.slice(a,b+1)}
function replay(raw,old,after,count){
 const v=JSON.parse(raw);need(v.before.whole_utf8===old&&v.after.whole_utf8===after&&v.edits.length===count,"entire draft inverse endpoints");
 let s=old;
 for(const e of v.edits){need(eq(p(s),e.whole_before)&&s.slice(e.offset,e.offset+e.before.length)===e.before,"whole draft forward");s=s.slice(0,e.offset)+e.after+s.slice(e.offset+e.before.length);need(eq(p(s),e.whole_after),"whole draft next identity")}
 need(s===after,"complete draft after");
 for(const e of v.edits.slice().reverse()){need(s.slice(e.offset,e.offset+e.after.length)===e.after,"complete reverse fragment");s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);need(eq(p(s),e.whole_before),"complete reverse identity")}
 need(s===old&&v.ready===false&&v.machine_binding_pending===true,"original draft fully restored and remains unbound");
 return {before:p(old),after:p(after),ordered_edits:v.edits.map(e=>({label:e.label,offset:e.offset,whole_before:e.whole_before,whole_after:e.whole_after})),forward_inverse_complete:true}
}
const x=replay(A.executor_inverse,A.original_executor,A.executor,6),c=replay(A.caller_inverse,A.original_caller,A.caller,4);
const oldStages=region(A.original_executor,"STAGES={","\ndef prepare_case"),newStages=region(A.executor,"STAGES={","\ndef prepare_case");
need(oldStages===newStages,"entire original STAGES retained verbatim");
const oldNoEffects=region(A.original_executor,"class NoEffects:","\ndef directory_state"),newNoEffects=region(A.executor,"class NoEffects:","\ndef directory_state");
need(oldNoEffects===newNoEffects,"entire original no-effects guard");
const oldFrame=region(A.original_executor,"def frame_chain():","\ndef error_record"),newFrame=region(A.executor,"def frame_chain():","\ndef error_record");
need(oldFrame===newFrame,"original full-machine phase detector pending current interface");
const oldGraph=region(A.original_executor,"class Graph:","\nclass Context:"),newGraph=region(A.executor,"class Graph:","\nclass Context:");
need(oldGraph===newGraph,"all whole-byte dependency rebinding and mutation-inverse algorithms");
const oldReader=region(A.original_caller,"def stable_read","\ndef alarm_handler"),newReader=region(A.caller,"def stable_read","\ndef alarm_handler");
need(oldReader===newReader&&p(oldReader).bytes===1377,"entire original nine-field stable reader");
const plan=JSON.parse(A.plan);need(p(A.plan).bytes===9232&&p(A.plan).sha256==="996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"&&plan.controls.length===32&&plan.controls.every((r,i)=>r.id===i+1),"whole original32 fixed plan");
function cases(s){const out={},a=s.indexOf("def prepare_case("),end=s.indexOf("\ndef refusal_matches",a),text=s.slice(a,end),m=[...text.matchAll(/^ (?:if|elif) number==(\d+):/gm)];for(let i=0;i<m.length;i++){const last=text.indexOf('\n else:raise PreparationError("only the original32 controls")',m[i].index);out[Number(m[i][1])]=text.slice(m[i].index,i+1<m.length?m[i+1].index:last)}return out}
const beforeCases=cases(A.original_executor),afterCases=cases(A.executor);need(Object.keys(beforeCases).length===32&&Object.keys(afterCases).length===32,"all executable32 cases");
const unchanged=[];for(let n=1;n<=32;n++){if(n===14)need(beforeCases[n]!==afterCases[n],"only necessary canonical-copy data change");else{need(beforeCases[n]===afterCases[n],"entire original case "+n);unchanged.push(n)}}
const map=JSON.parse(A.map),raw=A.canonical,row=map.original_source_index;
need(eq(map.original_index_bytes,row)&&eq(p(raw),{bytes:row.bytes,sha256:row.sha256}),"actual same-row selector and complete canonical bytes");
const injected={path:row.path+".original32-canonical-copy",bytes:row.bytes,sha256:row.sha256};
need(injected.path!==row.path&&eq(p(raw),{bytes:injected.bytes,sha256:injected.sha256}),"same whole bytes at a distinct injected location");
for(const exact of ['need(copy_path not in g.rows,"isolated injected canonical copy locator")','v.replace(canonical,g.original(canonical),newpath=copy_path)','replacement=v.rows[copy_path]','need(ident(replacement)==ident(canonical)','v.edit(sc,lambda x:set_value(x["current_endpoint"],"source_index",replacement))'])need(afterCases[14].includes(exact),"complete current copy relation");
const required={};for(const m of oldStages.matchAll(/^ (\d+):\(\((.*?)\),\((.*?)\)\),?$/gm)){required[Number(m[1])]={functions:[...m[2].matchAll(/"([^"]*)"/g)].map(x=>x[1]),messages:[...m[3].matchAll(/"([^"]*)"/g)].map(x=>x[1])}}
need(Object.keys(required).length===32,"all exact original stage entries");
const aliases={16:["all complete current static populations"],27:["complete actual current4470 construction and130plus14 original-baseline relation"]};
need(A.executor.includes(' if messages and not any(s in rec["message"]for s in messages):\n  if rec["message"]not in CURRENT_EXACT_MESSAGES.get(number,()):return False'),"current aliases require complete message equality");
need(A.executor.includes('need(ident(self.SC["source_outer_runner"])==CURRENT_RUNNER'),"complete actual runner identity required");
const runnerPin=p(A.runner);need(A.executor.includes("CURRENT_RUNNER="+JSON.stringify(runnerPin))&&runnerPin.bytes===82004&&runnerPin.sha256==="e653ba5e24de565104fa25fb1484915aa4e3ff14796d73ae0b1037b835b2e436","exact actual runner binding");
const functionBody=region(A.runner,"def verify_current_construction","\ndef verify_extra_reads");
for(const [id,values]of Object.entries(aliases))for(const msg of values){need(functionBody.includes('"'+msg+'"')&&A.executor.includes('"'+msg+'"'),"unique current predicate message");need(functionBody.indexOf('"'+msg+'"')===functionBody.lastIndexOf('"'+msg+'"'),"one actual complete predicate")}
function matchProjection(n,type,functions,message){
 if(!["ValueError","AssertionError","FileNotFoundError"].includes(type))return false;
 const r=required[n];if(!r.functions.every(x=>functions.includes(x)))return false;
 if(r.messages.length&&!r.messages.some(s=>message.includes(s))&&!(aliases[n]||[]).includes(message))return false;
 return true;
}
const data=[];
for(const n of [16,27]){
 const f=required[n].functions,m=aliases[n][0],old=required[n].messages[0];
 const fixtures=[
 ["original literal","ValueError",f,old,true],
 ["original permitted fragment","AssertionError",f,"prefix "+old+" suffix",true],
 ["current exact literal","AssertionError",f,m,true],
 ["current extra prefix","AssertionError",f,"prefix "+m,false],
 ["current extra suffix","AssertionError",f,m+" suffix",false],
 ["wrong function","AssertionError",["unrelated"],m,false],
 ["wrong error type","KeyError",f,m,false],
 ["other case message","AssertionError",f,aliases[n===16?27:16][0],false],
 ["unrelated error","AssertionError",f,"unrelated",false]
 ];
 for(const [label,type,functions,message,expected]of fixtures){const actual=matchProjection(n,type,functions,message);need(actual===expected,"exact alias data control "+n+" "+label);data.push({id:n,label,type,functions,message,expected,actual})}
}
for(const token of ["BUDGET=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648)","resource.setrlimit(resource.RLIMIT_CPU,(900,900))","signal.alarm(1200)"]){
 need(A.original_caller.includes(token)&&A.caller.includes(token),"complete original resource predicate")
}
need(A.executor.includes('"original_stage_predicates_verbatim":True,"current_rejection_message_source":{"runner":CURRENT_RUNNER,"exact_messages":CURRENT_EXACT_MESSAGES}'),"all original/current matching rules reported separately");
return {schema:"r54.c8fd.original32-draft-static-data-control.v1",status:"PASS_WHOLE_INVERSES_AND_EXACT_ALIAS_DATA_CONTROLS_MACHINE_UNBOUND",executor_inverse:x,caller_inverse:c,whole_original32_plan:p(A.plan),whole_original_STAGES:p(oldStages),whole_original_NoEffects:p(oldNoEffects),whole_original_mutation_graph:p(oldGraph),whole_original_stable_reader:p(oldReader),whole_original_frame_chain:p(oldFrame),unchanged_case_ids:unchanged,case14:{before:row,injected_copy:injected,complete_original_bytes:p(raw),no_file_written:true},exact_current_message_aliases:aliases,data_control_count:data.length,data_controls:data,current_machine_cases29and30_unexecuted:true,Python_AST_or_execution:false,original32_execution:false,SOURCE_execution:false,H_process_started:false,ready:false};
}