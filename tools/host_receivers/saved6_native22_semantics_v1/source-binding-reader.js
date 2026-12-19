function createSaved6FixedBindingReview(D,UTF8,fixed){
"use strict";
const{need,eq,identity,safe,bigint}=D,C=fixed.contract,N=fixed.native_contract,plan=fixed.plan,IMAGE=fixed.accepted_native_summary.reported_native_image;
function idText(s){return identity(UTF8.encode(s));}
function expectedABI(){
 const raw=fixed.observer_source,begin=raw.indexOf("SOURCE_ABI = "),end=raw.indexOf("\n\n\ndef validate_source",begin);
 need(begin>=0&&end>begin,"whole original69 literal map");const text=raw.slice(begin+13,end).trim(),map=JSON.parse(text);
 need(Object.keys(map).length===69,"exact original69 bodies");eq(idText(D.canonical(map)),C.original69_ABI,"complete canonical original ABI map");
 const complete_functions={};for(const [name,body]of Object.entries(map)){need(body.startsWith("fn "+name+"(")&&body.endsWith("end\n"),"whole original ABI body");complete_functions[name]=idText(body);}
 return{source:C.source,complete_functions,actual_native_executed:false};
}
function ownerProof(){
 const binding=fixed.source_binding;let text=binding.complete_original_Owner;const original={bytes:binding.original_Owner.bytes,sha256:binding.original_Owner.sha256};eq(idText(text),original,"whole original Owner");
 need(binding.complete_Owner_source_edits.length===3,"three exact Owner edits");
 for(const row of binding.complete_Owner_source_edits){
  eq(idText(text),row.whole_before,"whole Owner edit parent");need(text.indexOf(row.before)===row.offset&&text.lastIndexOf(row.before)===row.offset,"unique exact Owner edit");
  const current=text.slice(0,row.offset)+row.after+text.slice(row.offset+row.before.length);eq(idText(current),row.whole_after,"whole Owner edit output");need(current.indexOf(row.after)===row.offset&&current.lastIndexOf(row.after)===row.offset&&current.replace(row.after,row.before)===text&&current.slice(0,row.offset)+row.before+current.slice(row.offset+row.after.length)===text,"both full Owner inverses");text=current;
 }
 need(text===binding.complete_current_Owner,"complete Owner final bytes");eq(idText(text),C.required_Owner,"current exact26483 Owner");
 return{original,current:C.required_Owner,complete_three_source_edits:binding.complete_Owner_source_edits,whole_forward_and_two_inverses:true,actual_image_Owner_validation_required:true,actual_image_Owner_verified_here:false};
}
function ownerImports(){
 const imports={};for(const m of fixed.source_binding.complete_current_Owner.matchAll(/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) external\(\)$/gm)){
  need(!Object.hasOwn(imports,m[1]),"unique Owner import");imports[m[1]]=[m[2]?m[2].split(",").map(v=>{const a=v.split(":");need(a.length===2,"full Owner parameter");return a[1];}):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
 }
 need(Object.keys(imports).length===21,"all21 current Owner imports");eq(imports,plan.unit_roster.find(r=>r.name==="owners").imports,"entire Owner ABI map equals frozen plan");return imports;
}
function physical(fact,expected){
 eq({bytes:fact.bytes,sha256:fact.sha256},expected,"whole original physical file identity");
 const s=fact.stat;eq(Object.keys(s).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"].sort(),"all original native physical fields");
 need(safe(s.st_size,"physical size")===expected.bytes&&(safe(s.st_mode,"physical mode")&0xf000)===0x8000&&fact.mode===(safe(s.st_mode,"physical mode")&0xfff)&&bigint(s.st_ino)>0n&&bigint(s.st_dev)>=0n,"original complete regular-file metadata");
 return s;
}
function bind(binding,native){
 const anchor=fixed.accepted_native_summary,root=fixed.accepted_native_replay;
 need(anchor.status==="PASS_ACTUAL_NATIVE_SOURCE_AND_DOUBLE_COLD_REPORTS"&&anchor.run===50448104649&&anchor.head==="9032108337b80ec7e4123495d5a5622302b643a2"&&root.status==="PASS_COMPLETE_FROZEN_ACTUAL_RECEIPT_REPLAY"&&root.reported_native_children===128&&root.reported_physical_comparisons===130,"independently published original3445 native receipt");
 eq(anchor.source,C.source,"accepted source");eq(anchor.Owner,C.required_Owner,"accepted Owner");eq(root.source,C.source,"root source");eq(root.Owner,C.required_Owner,"root Owner");eq(root.native_image_reported,IMAGE,"root accepted image");
 need(binding.schema==="heptatorch.rankn-f32-dag22-saved6-native3445.actual-cold-binding.v1"&&binding.status==="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"&&binding.native_application_qualified===false&&binding.qualification==="HOLD"&&binding.source_only_reader===true&&binding.compiler_executed_by_reader===false&&binding.native_executed_by_reader===false&&binding.Torch_executed_by_reader===false,"original complete actual cold binding");
 eq(binding.source,C.source,"actual application source");eq(binding.Owner_source,C.required_Owner,"actual application Owner");
 eq(Object.keys(binding.complete_actual_Owner_files).sort(),C.native_gate.complete_actual_Owner_paths.slice().sort(),"all five original Owner paths");for(const pin of Object.values(binding.complete_actual_Owner_files))eq(pin,C.required_Owner,"every actual Owner file pin");
 const abi=expectedABI(),imports=ownerImports(),op=ownerProof();eq(binding.complete_owner_source_abi,abi,"all69 exact decoder ABI body pins");
 const proof=binding.complete_source_admission.complete_source_proof,strict=proof.complete_strict_source_result;
 eq(proof.source,C.source,"source proof core");eq(proof.Owner_source,C.required_Owner,"source proof Owner");eq(strict.source,C.source,"strict core");eq(strict.Owner_source,C.required_Owner,"strict Owner");
 need(strict.status==="PASS_COMPLETE_SAVED6_SOURCE_ORIGINAL_STRUCTURE_CALL_DAG_AND_SSA_ONLY"&&strict.functions===3445&&strict.original_unchanged_functions===3439&&strict.original_ssa_limit===2047&&strict.original_block_checker_executed===true&&strict.original_call_DAG_and_arity_checked===true&&strict.original_ssa_slot_checker_executed===true&&strict.all_original_function_bodies_and_ABIs_preserved===true&&strict.whole_published_candidate_parts_equal===true&&strict.all_original_Owner_definition_ABIs_preserved===true,"complete original source acceptance");
 eq(strict.complete_Owner_import_ABIs,imports,"entire21 import ABI rows");eq(proof.complete_frozen_plan,fixed.plan_identity,"complete frozen63 plan");
 const want={functions:3445,blocks:plan.manifest.runtime.blocks,instructions:plan.manifest.runtime.instructions,units_planned:63,complete_core_bodies_matched:3445,global_exports:plan.global_exports,module_dependencies:plan.module_dependencies,source_sha256:C.source.sha256};
 eq(proof.complete_partition.current.complete_original_source_check,want,"all complete partition source metrics and DAG");
 const sb=binding.complete_current_source_binding,bs=fixed.source_binding;
 need(sb.schema==="heptatorch.saved6-prefix3445.actual-native22-source-binding.v1"&&sb.status==="PASS_WHOLE_CURRENT_SOURCE_AND_EXACT_HISTORICAL_PARENT_BINDING"&&sb.original_function_count===3435&&sb.current_function_count===3445&&sb.all_other3434_bodies_unchanged===true&&sb.all_original_ABI_unchanged===true&&sb.original_source_rules_replayed_without_changes===true&&sb.historical_HIA_executed===false&&sb.reconstructed_parent_executed===false,"current/historical source distinction");
 eq(sb.source,C.source,"source bridge current");eq(sb.required_actual_Owner,C.required_Owner,"source bridge Owner");eq(sb.binding_input,C.local_inputs["source-binding.json"],"entire binding input");eq(sb.complete_actual_Owner_source_contract,op,"whole three-edit Owner derivation");
 eq(sb.complete_published_source_parts,bs.source_index.parts.map((p,i)=>({part:i,offset:p.offset,identity:{bytes:p.bytes,sha256:p.sha256}})),"all four exact source parts");
 eq(sb.changed_original_functions,[bs.complete_stages[1].target],"only approved Int64 old-body replacement");eq(sb.added_functions,bs.complete_stages[0].added_names.concat(bs.complete_stages[2].added_names),"all ten named additions");
 for(const side of["a","b"]){const im=binding.images[side];eq(im.source,C.source,"each actual image source");eq(im.native,IMAGE,"each actual image equals accepted3445 image");need(im.source_path.endsWith("/cold/"+side+"/native/runtime.hepta")&&im.runtime_path===im.source_path.slice(0,-13)+"heptatorch","actual side-specific image paths");eq(native.complete_owner_source_abi[side],abi,"native69 ABI "+side);eq(native.complete_current_source_binding[side],sb,"whole actual source bridge "+side);eq(native.complete_legacy_inline_contract_source[side],binding.complete_legacy_inline_contract_source,"whole35 source receipt "+side);eq(native.complete_original147_created_leaf_contract_source[side],binding.complete_original147_created_leaf_contract_source,"whole127 source receipt "+side);}
 need(binding.images.a.runtime_path!==binding.images.b.runtime_path,"independent cold paths");eq(native.complete_actual_code.cases,binding.complete_case_code,"entire actual cases CodeType evidence");eq(native.complete_actual_code.observer,binding.complete_observer_code,"entire actual observer CodeType evidence");eq(native.complete_actual_code.source_binding,binding.complete_current_source_binding_code,"entire source bridge CodeType evidence");
 const cold=binding.complete_cold_admission;need(cold.status==="PASS_EXACT_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY"&&cold.functions===3445&&cold.units_per_cold===63&&cold.independently_produced_objects===126&&cold.application_compiler_linker_children===128&&cold.native_tools_executed===true&&cold.application_executed===false&&cold.Torch_executed===false&&cold.runtime_qualified===false&&cold.full_pytorch_rewrite_complete===false,"complete same-job double-cold report");
 eq(cold.native,IMAGE,"actual same-job cold image");eq(cold.source,C.source,"actual same-job source");need(cold.stack.maximum_path_bytes<=N.limits.stack_path_bytes&&cold.stack.required_stack_bytes===cold.stack.maximum_path_bytes+N.limits.stack_reserve_bytes&&cold.stack.required_stack_bytes<=N.limits.stack_bytes,"unchanged exact stack predicates");
 const names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"];for(const r of plan.unit_roster)names.push(r.name+".hepta",r.name+".o");eq(cold.complete_compared_files.map(r=>r.path),names,"all130 complete paired physical product roles");
 const paired=Object.fromEntries(cold.complete_compared_files.map(r=>{need(r.distinct_inodes===true&&r.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(r.identity.sha256),"actual paired product receipt");return[r.path,r.identity];}));
 eq(paired.heptatorch,IMAGE,"whole paired image");eq(paired["runtime.hepta"],C.source,"whole paired core");eq(paired["manifest.json"],plan.manifest_identity,"whole paired manifest");need(paired["link.request.bin"].bytes<=N.limits.link_bytes,"original link payload bound");
 for(const r of plan.unit_roster){eq(paired[r.name+".hepta"],r.source,"entire unit source "+r.name);need(paired[r.name+".o"].bytes>0&&paired[r.name+".o"].bytes<=N.limits.object_bytes,"original object bound "+r.name);}
 for(const side of["a","b"]){const p=cold.physical_build_files[side];eq(Object.keys(p.objects).sort(),plan.unit_roster.map(r=>r.name).sort(),"all63 object physical rows");physical(p.executable,IMAGE);for(const r of plan.unit_roster)physical(p.objects[r.name],paired[r.name+".o"]);}
 const a=cold.physical_build_files.a,b=cold.physical_build_files.b;for(const name of["executable",...plan.unit_roster.map(r=>r.name)]){const x=name==="executable"?a.executable:a.objects[name],y=name==="executable"?b.executable:b.objects[name];need(!(D.same(x.stat.st_dev,y.stat.st_dev)&&D.same(x.stat.st_ino,y.stat.st_ino)),"actual independent cold inode "+name);}
 need(cold.supervised_processes.length===4,"four original cold supervisors");eq(cold.supervised_processes.map(r=>[r.side,r.phase]),[["a","partition"],["a","native"],["b","partition"],["b","native"]],"original cold phase order");
 for(const row of cold.supervised_processes){const r=row.receipt;need(r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true&&r.stderr_bytes===0&&r.forced_cleanup===false&&!r.timed_out&&!r.execution_error&&!r.cleanup_errors.length&&!r.running_descendants_after_cleanup.length&&!r.terminated_process_groups.length&&r.timeout_seconds===1800,"entire original cold process acceptance");}
 return{source:C.source,Owner:C.required_Owner,native:IMAGE,complete69_ABI:abi,complete21_Owner_import_ABIs:imports,complete5_Owner_paths:binding.complete_actual_Owner_files,whole3_Owner_edits:op,complete130_cold_product_receipts:cold.complete_compared_files,reported_same_job_compiler_linker_children:128,independent_accepted_native_publication:fixed.native_publication,whole_HIA_or_ELF_bytes_reopened_here:false,metadata_and_full_source_bodies_bound:true,full_runtime_qualification_transferred:false};
}
return Object.freeze({expectedABI,ownerProof,ownerImports,bind});
}return createSaved6FixedBindingReview;
