function reviewCombined3439Receipt(input,identity){
"use strict";let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("3439 root receipt: "+m);};
const pin=x=>({bytes:x.bytes,sha256:x.sha256}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const P=input.packet,R=input.roster,read=input.received;
need(R.file_count===16&&R.files.length===16&&new Set(R.files.map(r=>r.path)).size===16,"complete unique roster");
need(R.total_bytes===R.files.reduce((s,r)=>s+r.bytes,0),"roster byte total");
for(const row of input.received_rows)need(typeof read[row.path]==="string"&&eq(identity(read[row.path]),pin(row)),"complete remote file "+row.path);
for(const[path,raw]of Object.entries(P.complete_small_files))need(raw===read[path],"entire small package file "+path);
const ns=P.namespace,base="reports/retained_bool_ordinary57_3439_v1/source-v1/";
const report=JSON.parse(read[base+"composition-review.json"]),index=JSON.parse(read[base+"source-index.json"]);
need(eq(index,P.source_index)&&eq(index.source,R.source)&&eq(report.source,index.source),"exact report/index/package subject");
need(report.function_count===3439&&report.check_count===11992&&report.complete_checks.length===11992,"whole author result");
need(report.status==="PASS_COMPLETE_3439_SOURCE_COMPOSITION_ONLY","author source-only pass");
for(let j=0;j<4;j++){
 const part=index.parts[j],row=R.files.find(r=>r.path===part.path);need(row&&part.part===j&&part.offset===j*3000000&&eq(pin(part),pin(row))&&part.blob===row.blob,"part binding "+j);
 if(j<3){const prior=input.root_received_parent_parts[j];need(part.blob===prior.blob&&eq(pin(part),pin(prior)),"same immutable first nine MB already fully received by root "+j);}
}
const old=read["original3435-parent-last-part"],current=read[base+"aggregate.part-3.hepta"],helpers=read[ns+"retained-helpers.hepta"],owner=read[ns+"Owner.hepta"];
need(current===old+helpers,"every changed tail byte is the exact retained suffix append");
need(current.slice(0,old.length)===old&&current.slice(old.length)===helpers,"complete append intervals");
need(current.split(helpers).length===2&&current.replace(helpers,"")===old,"global tail inverse");
need(current.slice(0,current.length-helpers.length)===old,"coordinate tail inverse");
need(eq(identity(helpers),report.retained_helpers)&&eq(identity(owner),input.previously_executed_Owner)&&eq(identity(owner),report.unchanged_candidate_Owner),"exact prior literal Owner and helpers");
const originals=input.root_original_parent_provenance;need(originals.length===3435&&eq(input.root_original_parent_identity,index.parent_Bool_ordinary57),"independently received original parent");
const names=originals.map(r=>r.name),seen=new Set(names);need(seen.size===3435,"unique original names");
for(const row of originals){const now=report.all_complete_body_pins[row.name];need(now&&eq(pin(now),row.before),"complete original body hash "+row.name);}
const positions=[...helpers.matchAll(/^fn (\w+)\(/gm)],helperNames=positions.map(x=>x[1]);need(positions.length===4&&positions[0].index===0,"four complete helper bodies");
for(let j=0;j<4;j++){const m=positions[j],body=helpers.slice(m.index,j+1<4?positions[j+1].index:helpers.length);need(!seen.has(m[1])&&eq(identity(body),pin(report.all_complete_body_pins[m[1]])),"full added helper "+m[1]);}
need(eq(report.combined_function_order,[...names,...helperNames]),"complete function order");
need(Object.keys(report.all_complete_body_pins).length===3439,"whole function pin census");
need(report.retained_parent_unchanged_complete_body_count===3436&&eq(report.retained_parent_changed_complete_bodies.slice().sort(),["backward_command","rankn_i64_unary_tensor"]),"exact approved older parent changes");
need(report.retained_internal_helper_dependency_count===532&&Object.keys(report.complete_retained_helper_dependency_closure).length===532,"complete retained dependency census");
for(const[name,row]of Object.entries(report.complete_retained_helper_dependency_closure))need(eq(pin(row),pin(report.all_complete_body_pins[name])),"complete retained dependency binding "+name);
need(eq(Object.keys(report.complete_retained_external_helper_interfaces).sort(),["round_bf16","round_f16"]),"two existing external numeric interfaces");
const declarations=[...owner.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) external\(\)$/gm)];
need(declarations.length===20&&report.complete_unchanged_Owner_import_bindings.length===20,"all actual Owner imports");
for(const d of declarations){const row=report.complete_unchanged_Owner_import_bindings.find(r=>r.name===d[1]),target=report.all_complete_body_pins[d[1]];need(row&&row.complete_declaration===d[0]&&eq(row.target,pin(target))&&eq(row.signature,target.signature),"entire literal Owner import "+d[1]);}
const correction=JSON.parse(read[base+"checker-existing-externals-correction.json"]);let corrected=correction.original_program;
need(correction.complete_edits.length===3,"three original source-reviewer corrections");
for(const e of correction.complete_edits){need(eq(identity(corrected),e.original)&&corrected.slice(e.at,e.at+e.before.length)===e.before,"reviewer old whole interval "+e.label);corrected=corrected.slice(0,e.at)+e.after+corrected.slice(e.at+e.before.length);need(eq(identity(corrected),e.derived),"reviewer forward "+e.label);}
need(corrected===correction.corrected_program&&corrected+"\n"===P.complete_composer,"complete corrected composer plus exactly one final file newline");
let global=corrected,coordinate=corrected;for(const e of correction.complete_edits.slice().reverse()){need(global.split(e.after).length===2,"unique reviewer inverse");global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);need(global===coordinate&&eq(identity(global),e.original),"both whole reviewer inverses");}
need(global===correction.original_program,"original failed reviewer preserved");
need(report.complete_parent_global_inverses&&report.complete_parent_coordinate_inverses&&report.both_composition_paths_byte_equal,"author exact whole-parent inverse results");
need(report.qualification.public_qualification==="HOLD"&&!report.qualification.HIA_VM_executed&&!report.qualification.native_executed&&!report.qualification.Torch_executed&&!report.qualification.Python_executed&&!report.qualification.repartitioned,"finite source-only scope");
return{schema:"heptatorch.retained-Bool-ordinary57.root-complete-receipt.v1",status:"PASS_ROOT_SOURCE_RECEIPT_AND_EXACT_SUFFIX_REVIEW",source:R.source,functions:3439,primitive_assertions:checks,complete_remote_files:input.received_rows.length,complete_remote_bytes:input.received_rows.reduce((s,r)=>s+r.bytes,0),first_three_parts_reused_from_prior_complete_root_receipt:index.parts.slice(0,3).map(r=>({blob:r.blob,...pin(r)})),exact_tail_append_and_both_inverses:true,original_parent_body_identities_checked:3435,added_helpers:helperNames,retained_dependency_bodies:532,complete_Owner_imports:20,literal_Owner:identity(owner),author_complete_report:P.complete_composition_report,author_complete_source_checks:11992,author_full_composition_rerun:false,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD",actual_Bool_status:"The Bool25 CI application failed in the reference program at its first Bool input capture assertion. The terminal diagnostic reports native_executed=false. Actual raw tensor fields are being received separately.",scope:"Root independently received every new tail, the complete 2.53MB author report and all small inputs; the first three unchanged immutable chunks were already fully received during the published Int64 review. The root checked exact source suffix construction and both inverses, every parent body pin, all four helper bodies and every Owner import. No VM or native qualification is transferred."};
}