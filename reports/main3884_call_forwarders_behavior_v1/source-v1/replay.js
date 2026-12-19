async function replayMain3908Original48BehaviorReady(ready,readBlobRaw,U){
"use strict";
const received=[],checks=[];const need=(x,m)=>{if(!x)throw Error(m);checks.push(m);};
const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
const same=(a,b)=>canon(a)===canon(b);
async function get(pin,role){
 const raw=await readBlobRaw(pin.blob);
 need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole immutable "+role);
 received.push({role,blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return raw;
}
need(ready.schema==="heptatorch.main3908.original48.behavior-source-ready.v1"
 &&ready.source.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"
 &&ready.native_publication==="70104e04014a1e7523b84389d7058629495dc709","fixed behavior source and corrected native workflow parent");
const inputRaw=await get(ready.assembly_input,"complete assembly input"),I=JSON.parse(inputRaw);
const program=await get(ready.assembly_program,"complete generator");
const output=new Function("return ("+program+");")()(I,U),outputRaw=JSON.stringify(output,null,2)+"\n";
need(outputRaw===await get(ready.assembly_result,"complete expected source result"),"entire607 source replay result byte-identical");
need(output.source_check_count===607&&output.original_stage1_check_count===55
 &&output.original16_comparator_build_lineage_rows_adapted===3,"exact final author source checks and three comparator lineage rows");
const reviewProgram=await get(ready.interface_review_program,"complete finite interface reviewer");
const review=new Function("return ("+reviewProgram+");")()(I,output,U);
need(JSON.stringify(review,null,2)+"\n"===await get(ready.interface_review_result,"complete finite interface result")
 &&review.check_count===76,"complete finite interface replay byte-identical");
const rosterRaw=await get(ready.production_roster,"complete production roster"),roster=JSON.parse(rosterRaw);
need(roster.count===54&&roster.files.length===54&&Object.keys(output.complete_files).length===54,"all54 complete production outputs");
const paths=new Set();
for(const row of roster.files){
 need(!paths.has(row.path)&&row.path===output.namespace+"/"+row.relative_path,"unique exact production destination "+row.relative_path);paths.add(row.path);
 need(row.bytes===output.complete_file_identities[row.relative_path].bytes&&row.sha256===output.complete_file_identities[row.relative_path].sha256,"whole derived output identity "+row.relative_path);
 need(await get(row,"production/"+row.relative_path)===output.complete_files[row.relative_path],"entire frozen production body "+row.relative_path);
}
const derivation=JSON.parse(I.complete_source_wrapper_derivation);
let text=derivation.complete_before;
for(const row of derivation.edits){
 need(same(U.identity(text),row.whole_before),"source wrapper whole forward input");
 const positions=[];let at=0;while((at=text.indexOf(row.before,at))!==-1){positions.push(at);at+=row.before.length;}
 need(same(positions,row.positions)&&positions.length===row.occurrences,"source wrapper exact forward coordinates");
 text=text.split(row.before).join(row.after);need(same(U.identity(text),row.whole_after),"source wrapper whole forward output");
}
need(text===I.complete_source_wrapper_template&&text===derivation.complete_after,"entire source wrapper reconstructed");
for(const row of [...derivation.edits].reverse()){
 const delta=row.after.length-row.before.length;
 for(let i=row.positions.length-1;i>=0;i--){const at=row.positions[i]+i*delta;need(text.slice(at,at+row.after.length)===row.after,"source wrapper inverse coordinate");text=text.slice(0,at)+row.before+text.slice(at+row.after.length);}
 need(same(U.identity(text),row.whole_before),"source wrapper whole inverse output");
}
need(text===I.complete_stage1_input.complete_source_gate_template,"entire original source wrapper template recovered");
for(const row of ready.complete_preserved_history){
 await get(row,"history/"+row.path);
}
const publicationRaw=await get(ready.publication_roster,"complete publication roster"),publication=JSON.parse(publicationRaw);
need(publication.files.length===ready.publication_file_count&&new Set(publication.files.map(x=>x.path)).size===publication.files.length,"complete unique publication file population");
for(const row of publication.files){
 const found=received.some(x=>x.blob===row.blob&&x.bytes===row.bytes&&x.sha256===row.sha256);
 if(!found)await get(row,"publication/"+row.path);
}
const c=JSON.parse(output.complete_files["contract.json"]);
need(c.source_preflight_actual_receipt.publication==="b2ac0930680356438c8eaa0cf238e76cf04da0da"
 &&c.current_runtime_image===null&&c.current_runtime_ELF===null&&c.current_runtime_stack===null
 &&c.runtime_qualified===false&&c.application_executed===false,"actual source-only prerequisite and pending runtime outcomes retained");
return {schema:"heptatorch.main3908.original48.behavior-source-replay.v1",
 status:"PASS_COMPLETE_FROZEN_SOURCE_REPLAY_ONLY",
 source:output.source,Owner_source:output.Owner_source,native_publication:ready.native_publication,
 complete_assembly_result:U.identity(outputRaw),complete_interface_result:U.identity(JSON.stringify(review,null,2)+"\n"),
 author_source_checks:607,finite_interface_checks:76,replay_checks:checks.length,checks,
 complete_received_inputs:received,complete_production:roster.files,complete_publication_identity:U.identity(publicationRaw),
 original_case_files_preserved:3,original_cases_per_image:48,planned_native_case_processes:96,
 planned_public_frames:75968,compiler_linker_children:130,separate_fresh_linker_children:8,
 earlier_586_source_draft_interface_failure_preserved:true,workflow_archive_pin_failure_retained_as_separate_history:true,
 new_workflow_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,
 behavior_qualified:false,performance_measured:false};
}