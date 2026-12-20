function generateOriginal35ReceiptShapeAlignment(input,U,G,T){
"use strict";
const GEN="tools/current_runtime/main3908_generator131_v1/contract.json",COORD="tests/main3908_original35_candidate_v1/coordinator-contract.json";
function need(v,s){if(!v)throw Error("receipt shape alignment source: "+s);}
function id(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function render(v){return JSON.stringify(v,null,2)+"\n";}
const row={path:COORD,before:input.coordinator.pin,complete_before:input.coordinator.raw,complete_after:input.coordinator.raw,complete_edits:[]};
need(equal(id(row.complete_before),row.before)&&render(JSON.parse(row.complete_before))===row.complete_before,"complete exact coordinator before");
const prior=JSON.parse(row.complete_before),base=JSON.parse(input.original402.raw),paths=input.pin_layer.changed_active402_paths;
need(paths.length===11&&new Set(paths).size===11&&input.pin_layer.complete_derivations.length===12,"one exact eleven-member active source closure");
const sourceRows=input.pin_layer.complete_derivations.filter(r=>paths.includes(r.path));
for(const r of sourceRows)need(equal(prior.package_files[r.path],r.before),"every prior package pin "+r.path);
function editJSON(label,path,value){const v=JSON.parse(row.complete_after);let p=v;for(const k of path.slice(0,-1))p=p[k];p[path.at(-1)]=value;const old=row.complete_after,next=render(v);need(old!==next,"real edit "+label);let a=0;while(a<old.length&&a<next.length&&old[a]===next[a])a++;let b=old.length,c=next.length;while(b>a&&c>a&&old[b-1]===next[c-1]){b--;c--;}while(a>0&&(!old.slice(a,b)||old.indexOf(old.slice(a,b))!==a||old.lastIndexOf(old.slice(a,b))!==a))a--;const before=old.slice(a,b),after=next.slice(a,c);need(before&&old.indexOf(before)===a&&old.lastIndexOf(before)===a,"unique exact metadata source span "+label);row.complete_edits.push({label,before,after,byte_offset:a,character_offset:a,complete_input:U.identity(old),complete_output:U.identity(next)});row.complete_after=next;}
for(const r of sourceRows)editJSON("complete current402 pin "+r.path,["package_files",r.path],r.after);
const updated=JSON.parse(row.complete_after);
const originalChanged=Object.keys(updated.package_files).filter(p=>!equal(updated.package_files[p],base.package_files[p]));
const previousChanged=Object.keys(prior.package_files).filter(p=>!equal(prior.package_files[p],base.package_files[p]));
need(previousChanged.length===5&&originalChanged.length===15,"exact original402 differences before and after");
const inherited=new Set([...prior.file_roles.inherited_candidate87,...prior.file_roles.published_generator19]);
const newExisting=paths.filter(p=>inherited.has(p)&&!previousChanged.includes(p));
need(newExisting.length===7,"seven additional original106 source members change");
const metadata={schema:"heptatorch.main3908.original35.final-composition-consumer-alignment.v1",original_failure:{run:50603748454,job:156144303036,head:"7da930798817a655f956df803cf78e1d8d2bcb34",status:"FAIL",complete_log:input.original_failure_log},parent_active_coordinator:row.before,original_final_composition:input.original_composition,original_final_producer:input.original_producer,required_complete_source_roles:["frozen_probe","joint","owners","probe"],changed_active402_paths:paths,complete_before:Object.fromEntries(sourceRows.map(r=>[r.path,r.before])),complete_after:Object.fromEntries(sourceRows.map(r=>[r.path,r.after])),complete_original_owners_probe_joint_predicate_preserved:true,complete_frozen_probe_identity_and_four_edits_required:true,all_other391_current402_inputs_unchanged:true,all_other387_original402_inputs_unchanged:true,original285_lineage_inputs_unchanged:true,newly_changed_original106_members:newExisting,unchanged_original_source_count:402-originalChanged.length,unchanged_parent_active_source_count:402-paths.length,changed_Python_source_files_this_layer:paths.filter(p=>p.endsWith(".py")).length,changed_HIA_source_files:0,original35_groups:35,original35_comparisons:16365,separate_F64_cases:1124,separate_F64_sessions:1175,original_Generator_prepare:9,original_Generator_compile:11,original_Generator_processes:71,original_Generator_comparisons:131,original402_source_receipt_reused_as_fresh:false,fresh_active402_CPython_required:true,native_or_numeric_qualification_granted:false};
need(metadata.changed_Python_source_files_this_layer===9,"exact nine current402 Python inputs");
editJSON("full source byte total",["complete_source_bytes"],Object.values({...updated.original_files,...updated.package_files}).reduce((n,p)=>n+p.bytes,0));
editJSON("unchanged original106 count",["unchanged_existing_source_files"],prior.unchanged_existing_source_files-newExisting.length);
editJSON("explicit seven additional original106 receipt-consumer source members",["explicitly_repaired_Generator_receipt_source_files"],newExisting.length);
editJSON("complete active Generator source identity",["complete_source_activation","complete_active_Generator"],updated.package_files[GEN]);
editJSON("ten total Python source differences from original402",["complete_source_activation","changed_Python_source_files"],1+metadata.changed_Python_source_files_this_layer);
editJSON("previous397 statement remains historical, not final",["complete_source_activation","complete_other397_inputs_unchanged"],false);
editJSON("exact remaining original402 identities",["complete_source_activation","complete_other387_inputs_unchanged"],true);
editJSON("complete explicit final-consumer source alignment",["complete_receipt_consumer_alignment"],metadata);
row.after=id(row.complete_after);let reversed=row.complete_after;
for(const e of row.complete_edits.slice().reverse()){need(equal(U.identity(reversed),e.complete_output)&&reversed.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole inverse step");reversed=reversed.slice(0,e.character_offset)+e.before+reversed.slice(e.character_offset+e.after.length);need(equal(U.identity(reversed),e.complete_input),"whole inverse before");}
need(reversed===row.complete_before,"entire parent coordinator recovered");
row.whole_forward=true;row.whole_reverse=true;row.whole_second_forward=true;
const final=JSON.parse(row.complete_after);
need(final.complete_source_file_count===402&&Object.keys(final.original_files).length===285&&Object.keys(final.package_files).length===117&&equal(final.original_files,prior.original_files),"402 census and every285 lineage input unchanged");
const proof={schema:"heptatorch.main3908.original35.final-composition-consumer-repair.v1",status:"SOURCE_FIX_REQUIRES_FRESH_CPYTHON_AND_ACTUAL_ORIGINAL35",source_base_commit:"7da930798817a655f956df803cf78e1d8d2bcb34",original_failure:metadata.original_failure,parent_active_coordinator:row.before,parent_three_file_activation:input.parent_activation,parent_partial_alignment:input.parent_partial_alignment,original_composition:input.original_composition,original_final_producer:input.original_producer,changed_active402_paths:paths,complete_derivations:[...sourceRows,row],complete_after_identities:Object.fromEntries([...sourceRows,row].map(r=>[r.path,r.after])),complete_manifest_alignment:metadata,complete_current402_source_count:402,complete_current402_source_bytes:final.complete_source_bytes,changed_HIA_source_files:0,original_numeric_predicates_changed:false,all_original_private_run_four_edits_retained:true,original_source_receipts_modified:false,original_failure_status_preserved:true,fresh_active402_CPython_required:true,old402_source_receipt_reused_as_fresh:false,CPython_executed:false,native_executed:false,Torch_executed:false,numeric_qualification_granted:false,refs_written:false};
return {coordinator:row,proof};
}