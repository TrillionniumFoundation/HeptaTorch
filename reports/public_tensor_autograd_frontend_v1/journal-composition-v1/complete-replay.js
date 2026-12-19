async function replayJournalAutogradSourceCombination(packet,readBlob){
"use strict";
if(packet.schema!=="heptatorch.public.tensor-autograd-journal.replay-inputs.v1"||typeof readBlob!=="function")throw Error("complete fixed replay input and whole reader");
const cache=new Map(),audit=new Map(),counts={complete_identities:0,production_byte_equalities:0};
const identityRaw=await readBlob(packet.identity.blob_sha),U=new Function(identityRaw)();
const need=(ok,label)=>{if(!ok)throw Error("journal/autograd replay: "+label);};
function pin(raw,p){need(typeof raw==="string","whole UTF8 input");const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256,"whole identity "+p.blob_sha);counts.complete_identities++;}
pin(identityRaw,packet.identity);cache.set(packet.identity.blob_sha,Promise.resolve(identityRaw));audit.set(packet.identity.blob_sha,packet.identity);
async function get(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha),"immutable blob");if(!cache.has(p.blob_sha))cache.set(p.blob_sha,Promise.resolve(readBlob(p.blob_sha)));const raw=await cache.get(p.blob_sha);pin(raw,p);const row={blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};if(audit.has(p.blob_sha)){const old=audit.get(p.blob_sha);need(old.bytes===p.bytes&&old.sha256===p.sha256,"same blob identity");}audit.set(p.blob_sha,row);return raw;}
const coreRaw=await get(packet.complete_core_capsule),core=JSON.parse(coreRaw);
need(core.complete_identity_source===identityRaw,"one exact identity implementation");
const coreResult=new Function("return ("+core.complete_program+");")()(core.complete_input,U);
need(JSON.stringify(coreResult)===JSON.stringify(core.complete_result),"entire494-check core report reproduced");
const inputRaw=await get(packet.complete_assembly_input),input=JSON.parse(inputRaw),program=await get(packet.complete_assembly_program);
need(JSON.stringify(input.complete_core_result)===JSON.stringify(coreResult),"assembly consumes entire fresh core result");
const actual=new Function("return ("+program+");")()(input,U),actualRaw=JSON.stringify(actual,null,2)+"\n";
const index=JSON.parse(await get(packet.complete_assembly_result_index));
let whole="",at=0;
for(let i=0;i<index.parts.length;i++){const row=index.parts[i];need(row.ordinal===i&&row.start===at&&row.end-row.start===row.bytes,"contiguous full derivation result range");const raw=await get(row);whole+=raw;at=row.end;}
need(U.identity(whole).bytes===index.whole.bytes&&U.identity(whole).sha256===index.whole.sha256&&actualRaw===whole,"entire535-check assembly report reproduced byte for byte");
need(packet.production.length===32&&new Set(packet.production.map(x=>x.path)).size===32,"whole32 current source files");
for(let i=0;i<packet.production.length;i+=4){
 const batch=packet.production.slice(i,i+4),results=await Promise.allSettled(batch.map(get));
 for(let j=0;j<results.length;j++){need(results[j].status==="fulfilled","whole production read "+batch[j].path+": "+String(results[j].reason||""));need(results[j].value===actual.complete_files[batch[j].path],"every complete generated and stored production byte "+batch[j].path);counts.production_byte_equalities++;}
}
const originalFailures=JSON.parse(await get(packet.complete_reader_history));
need(originalFailures.original_core_failure.blob_sha===core.first_reviewer_failure.blob_sha&&originalFailures.production_changed_during_corrections===false,"complete reader-only failures preserved");
const first=JSON.parse(await get(originalFailures.original_core_failure));
let corrected=first.complete_program;
for(const edit of core.complete_reviewer_corrections){need(corrected.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact reviewer label correction");corrected=corrected.slice(0,edit.offset)+edit.after+corrected.slice(edit.offset+edit.before.length);}
need(corrected===core.complete_program,"only two wrong reader labels corrected");
return {schema:"heptatorch.public.tensor-autograd-journal.complete-replay.v1",status:"PASS_COMPLETE_BOTH_ORDER_COMPOSITION_AND_ALL32_SOURCE_BYTES_ONLY",
 counts,unique_complete_blobs:audit.size,complete_readback_identities:[...audit.values()].sort((a,b)=>a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0),
 core_checks:coreResult.checks,assembly_checks:actual.checks,complete_core_report_identity:U.identity(JSON.stringify(coreResult,null,2)+"\n"),
 complete_assembly_report_identity:U.identity(actualRaw),complete_current_sources:actual.complete_file_identities,
 original_autograd_files_recovered:actual.all31_original_files_recovered,unchanged_original_sources:actual.complete_unchanged_original_files,
 complete_runtime:coreResult.runtime_identity,complete_profile:coreResult.profile_identity,complete_journal_module:coreResult.journal_module_identity,
 workflow_steps:actual.workflow_steps,changed_workflow_steps:actual.changed_workflow_steps,
 original_8_baseline_and16_autograd_case_objects_unchanged:actual.all_original_case_objects_unchanged,
 original_Session_and_Owner_unchanged:actual.complete_original_Session_and_Owner_unchanged,
 both_pure_readers_replay_complete_original_journal:true,source_only:true,
 Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
 old_image_qualification_transferred:false,refs_modified:false};
}