async function replayAdam16FinalApplicationInterfacePeer(ready,readBlobRaw,U){
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw Error("Adam16 final interface peer replay: "+label);checks.push({label,pass:true});}
function pin(raw){return U.identity(raw);}
function equal(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
need(ready.schema==="heptatorch.adam16-final-application-interface-peer-ready.v1","exact ready schema");
const names=["program","input","expected_result","initial_program","initial_failure","reader_correction","authoring_notes"];
for(const name of names){const p=ready.members[name];need(p&&typeof p.blob_sha==="string","complete locator "+name);}
const responses=await Promise.allSettled(names.map(name=>readBlobRaw(ready.members[name].blob_sha)));
const received=[];for(let i=0;i<names.length;i++){const name=names[i],response=responses[i];need(response.status==="fulfilled","complete blob response "+name);const raw=response.value;need(typeof raw==="string"&&equal(pin(raw),ready.members[name]),"whole received raw "+name);received.push([name,raw]);}
const raw=Object.fromEntries(received),change=JSON.parse(raw.reader_correction),failure=JSON.parse(raw.initial_failure),notes=JSON.parse(raw.authoring_notes);
need(change.complete_before===raw.initial_program&&change.complete_after===raw.program,"complete initial/final reviewer bytes preserved");
const edit=change.edit;
need(raw.initial_program.indexOf(edit.before)===edit.position&&raw.initial_program.split(edit.before).length===2,"unique actual reviewer edit position");
need(raw.initial_program.replace(edit.before,edit.after)===raw.program,"whole forward reviewer correction");
need(raw.program.split(edit.after).join(edit.before)===raw.initial_program,"whole global inverse reviewer correction");
need(raw.program.slice(0,edit.position)+edit.before+raw.program.slice(edit.position+edit.after.length)===raw.initial_program,"whole coordinate inverse reviewer correction");
need(failure.status==="REVIEWER_FAILED"&&failure.error==="Error: Adam16 application interface peer: failed side is saved before continuing the other side"&&failure.program.blob_sha===ready.members.initial_program.blob_sha&&failure.input.blob_sha===ready.members.input.blob_sha,"actual original reviewer failure remains bound and unaltered");
need(failure.production_modified===false&&change.production_modified===false&&notes.production_modified===false,"reviewer-only corrections do not change production");
let part=notes.complete_part1_before;for(const e of notes.pre_execution_draft_edits){need(part.split(e.before).length===2,"unique pre-execution drafting change");part=part.replace(e.before,e.after);}
need(part===notes.complete_part1_after&&raw.initial_program.startsWith(part),"complete pre-execution draft source retained");
const fn=new Function(raw.program+"\nreturn reviewAdam16FinalApplicationInterfaces;")();
const actual=fn(JSON.parse(raw.input),U),actualRaw=JSON.stringify(actual,null,2)+"\n";
need(actualRaw===raw.expected_result,"entire source-interface result byte-for-byte equal");
need(actual.status==="PASS_LIMITED_COMPLETE_SOURCE_INTERFACES_ONLY"&&actual.checks===669&&actual.actual_new_runtime_image===null&&actual.actual_new_Adam16_result===null&&actual.execution_enabled===false,"exact finite source result without runtime promotion");
return {schema:"heptatorch.adam16-final-application-interface-peer-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",source_checks:actual.checks,replay_checks:checks.length,complete_replay_checks:checks,complete_source_result:actual,complete_result_identity:pin(actualRaw),complete_input_identity:pin(raw.input),complete_program_identity:pin(raw.program),initial_reviewer_failure_preserved:true,production_modified:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
}