function createWide840ImageReview(U,P,T,K,fixed){
"use strict";
const {need,same,has,own,pin,id}=K,C=K.C,G=K.G;
const root=Object.create(null),phaseRows=Object.create(null),phaseReports=Object.create(null),phasePins=Object.create(null),builds=Object.create(null),rawReconstruction=Object.create(null),proofs=Object.create(null);
let registry=null,closed=false;
const legacy_stat_bindings=[];
function legacyStat(legacy,current,label){
 const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"];
 T.keys(legacy,fields,"all exact original legacy stat fields "+label);
 T.keys(current,fields.concat(["st_nlink"]),"all independently recorded current physical fields "+label);
 for(const k of fields)T.integer(legacy[k],"exact original legacy stat integer "+k);
 for(const k of fields.concat(["st_nlink"]))T.integer(current[k],"exact current physical integer "+k);
 same(legacy,Object.fromEntries(fields.map(k=>[k,current[k]])),"every original legacy stat field equals independently recorded current field "+label);
 legacy_stat_bindings.push({label,complete_original_legacy_stat:legacy,complete_independently_recorded_current_physical:current,all_six_original_fields_equal:true,original_st_nlink_recorded:false,current_st_nlink:current.st_nlink,missing_original_st_nlink_inferred:false});
}
function originalJSON(raw,depth,expected=null){
 need(typeof raw==="string"&&raw[0]==="{"&&raw.endsWith("}")&&Number.isSafeInteger(depth)&&depth>=0,"complete nested original JSON object");
 const lines=raw.split("\n"),prefix=" ".repeat(depth*2);
 for(let i=1;i<lines.length;i++){need(lines[i].startsWith(prefix),"exact fixed two-space JSON nesting prefix");lines[i]=lines[i].slice(prefix.length);}
 const result=lines.join("\n")+"\n",identity=U.identity(result);if(expected)same(identity,expected,"whole original JSON reconstructed from unmodified nested token");
 return {identity,token_identity:U.identity(raw),nesting_depth:depth,only_exact_indentation_removed:true,complete_final_newline_restored:true,original_numeric_lexemes_unchanged:true};
}
function sourceProof(v){
 same(v.source,C.source,"complete proof candidate");same(v.Owner_source,C.Owner_source,"complete proof Owner");
 need(v.source_call_sites===43366&&v.predicted_external_source_call_sites===39504&&v.original_global_prediction_accepted===false&&v.actual_ELF_relocations_received===false,"original source call boundaries retained");
 const actual=v.actual_source_result,prepared=actual.complete_result;
 same(actual.identity,K.original("admission/wide-source/prepared/report.json"),"complete actual Python preparation report");
 K.status(prepared,"heptatorch.main3870-wide-adam.complete-CPython-source-preparation.v1","PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY");
 same(prepared.source,C.source,"actual preparation candidate");same(prepared.parent,G.composition_parent,"actual preparation fixed parent");same(prepared.Owner_source,C.Owner_source,"actual preparation Owner");same(prepared.RNG_source,G.RNG_source,"actual preparation RNG");
 need(prepared.functions===3870&&prepared.units_planned===63&&prepared.source_external_call_prediction===39504&&prepared.native_image===null&&prepared.qualification==="HOLD","complete source preparation population and no native qualification");
 K.flags(prepared,{complete_all63_source_bytes_read_back:true,original_Adam16_or_other_case_objects_changed:false,original_global_prediction_accepted:false,actual_object_sizes_or_stack_checked:false,compiler_executed:false,linker_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false});
 const fieldNames=["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"],fields=v.complete_partition.current.complete_original_source_check;
 T.keys(fields,fieldNames,"all eight original source-check fields");
 need(fields.functions===3870&&fields.complete_core_bodies_matched===3870&&fields.units_planned===63&&fields.global_exports===3881&&fields.source_sha256===C.source.sha256,"all actual source-check declarations");
 const original=prepared.complete_original_build_report;
 need(original.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&original.profile===G.partition_name&&original.compiler_sha256===G.source_checker_tools.compiler_sha256&&original.linker_sha256===G.source_checker_tools.linker_sha256,"unchanged check-only source producer");
 same(original.limits,G.source_partition_limits,"all original source-only limits");same(original.processes,[],"source check starts no child");same(original.units,[],"no fabricated native units in source check");
 K.flags(original,{all_inputs_unchanged:true,result_executable_executed:false,torch_executed:false});
 for(const k of fieldNames)same(original[k],fields[k],"entire independent source check "+k);
 const verification=v.complete_original_source_preflight_verification;
 same(verification.identity,K.original("admission/wide-source/result.json"),"whole original source verifier identity");
 const vr=verification.complete_result;
 need(vr.status==="PASS_COMPLETE_MAIN3870_PYTHON_SOURCE_PREFLIGHT_ONLY"&&vr.functions===3870&&vr.complete_fixed_inputs===107&&vr.qualification==="HOLD","original full actual preflight source-only conclusion");
 same(vr.source,C.source,"verified source");same(vr.Owner_source,C.Owner_source,"verified Owner");
 K.flags(vr,{all_inputs_unchanged:true,actual_six_stage_composition_executed:true,original_check_only_builder_executed:true,old_global_prediction_accepted:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false});
 need(Array.isArray(vr.units)&&vr.units.length===63,"all complete63 verified source units");
 const names=new Set();for(const row of vr.units){T.keys(row,["name","source","complete_three_way_equal"],"entire original verified source unit");need(!names.has(row.name)&&row.complete_three_way_equal===true,"unique complete three-way source equality");names.add(row.name);pin(row.source);same(row.source,K.original("cold/a/native/"+row.name+".hepta"),"same actual native unit source");}
 same(v.complete_frozen_partition_report,K.original("admission/wide-source/prepared/partition/partition.json"),"whole frozen partition");same(v.complete_independent_report,K.original("admission/wide-source/prepared/independent-check-only/build.json"),"whole independent check report");
 return {complete_value_identity:id(v),source:v.source,Owner_source:v.Owner_source,source_fields:fields,complete63_verified_units:vr.units,source_call_sites:v.source_call_sites,predicted_external_source_call_sites:v.predicted_external_source_call_sites,original_global_prediction_accepted:false,actual_source_verifier:verification.identity,actual_preparation:actual.identity,whole_HIA_source_reparsed_here:false,original_source_checks_reexecuted_here:false};
}
function sourceBinding(v){
 need(v.fixed_inputs_unchanged===true,"entire source binding stability");
 same(v.complete_literal_admission,K.original("admission/wide-source/prepared/report.json"),"source binding whole preparation");
 same(v.complete_independent_report,K.original("admission/wide-source/prepared/independent-check-only/build.json"),"source binding check-only");
 same(v.complete_source_verification,K.original("admission/wide-source/result.json"),"source binding verifier");
 return {complete_value_identity:id(v),complete_source_proof_file_census:K.inputMap(v.complete_source_proof_files),complete_literal_admission:v.complete_literal_admission,complete_frozen_partition_identity:id(v.complete_frozen_partition)};
}
function toolPair(v){
 K.status(v,"heptatorch.main3777.qualified-streamed-linker-fresh-colds.v1","PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY");
 same(v.native,G.linker,"exact historically qualified and freshly rebuilt linker");
 need(v.fresh_candidate_native_children===8&&v.independent_candidate_cold_builds===2&&v.current_original_control_builds===0&&v.current_finite_behavior_executions===0,"eight fresh tool children and no repeated historical control run");
 K.flags(v,{original_finite_behavior_evidence_reused:true,all_fixed_inputs_unchanged:true,application_executed:false,Torch_executed:false});
 T.keys(v.complete_builds,["cold-a","cold-b"],"both actual independent linker builds");
 for(const name of ["cold-a","cold-b"])same(v.complete_builds[name].native,G.linker,"entire fresh linker identity "+name);
 need(Array.isArray(v.complete_equal_files)&&v.complete_equal_files.length>0,"whole fresh equal file population");
 const names=new Set();for(const row of v.complete_equal_files){need(typeof row.path==="string"&&!names.has(row.path)&&row.complete_bytes_equal===true&&row.distinct_devices_and_inodes===true,"all fresh paired bytes and separate files");names.add(row.path);same(row.identity,K.original("streamed-linker/cold-a/"+row.path),"whole fresh a tool product");same(row.identity,K.original("streamed-linker/cold-b/"+row.path),"whole fresh b tool product");}
 return {complete_value_identity:id(v),native:v.native,fresh_candidate_native_children:8,complete_compared_file_count:v.complete_equal_files.length,complete_fixed_input_census:K.inputMap(v.complete_fixed_inputs),historical_qualification_complete_value_identity:id(v.historical_qualification),complete_builds_identity:id(v.complete_builds),historical_behavior_reexecuted_here:false,tool_binary_bytes_read_by_this_semantic_review:false};
}
function nativeBuild(side,v){
 const out=K.roots().gate+"/cold/"+side+"/native";
 need(v.status==="PASS_NATIVE_BUILD_ONLY"&&v.functions===3870&&v.complete_core_bodies_matched===3870&&v.units_planned===63&&Array.isArray(v.units)&&v.units.length===63,"entire actual native build source and unit counts");
 need(v.compiler_sha256===G.compiler.sha256&&v.linker_sha256===G.linker.sha256&&v.source_sha256===C.source.sha256&&v.link_exit===0,"actual fixed native tools and source");
 same(v.limits,G.limits,"all original native budgets");K.flags(v,{objects_reused:false,all_inputs_unchanged:true,result_executable_executed:false,runtime_qualified:false,torch_executed:false,full_pytorch_rewrite_complete:false});
 need(Number.isSafeInteger(v.stack.maximum_path_bytes)&&v.stack.maximum_path_bytes<=G.limits.stack_path_bytes,"actual reported complete native stack bound");
 const image={bytes:v.native_bytes,sha256:v.native_sha256};same(image,fixed.native_image,"both current3870 cold image bytes");same(image,K.original("cold/"+side+"/native/heptatorch"),"original archive complete image identity");
 need(v.native_bytes<=G.limits.image_bytes,"unchanged complete image byte limit");
 const names=v.units.map(x=>x.name);need(new Set(names).size===63&&Array.isArray(v.processes)&&v.processes.length===64,"all63 independent compiler units and linker");
 same(v.processes.map(x=>x.name),names.concat(["link"]),"complete original native child order");
 for(const unit of v.units){
  same({bytes:unit.object_bytes,sha256:unit.object_sha256},K.original("cold/"+side+"/native/"+unit.name+".o"),"whole actual unit object identity");
  need(unit.source_sha256===K.original("cold/"+side+"/native/"+unit.name+".hepta").sha256&&unit.compiler_exit===0&&unit.compiler_stderr_bytes===0,"complete original source and successful compiler");
  need(unit.object_bytes<=G.limits.object_bytes,"original per-object byte budget");
 }
 const ledger=v.actual_process_recording_derivation;same(ledger.current,G.recorded_builder,"complete recorded native builder");same(ledger.candidate_Owner_support_source,C.Owner_source,"current complete Owner");same(ledger.original_Owner_support_source,G.original_Owner_source,"preserved original builder Owner");
 K.flags(ledger,{complete_original_source_inverse:true,all_original_native_acceptance_predicates_preserved:true,Owner_support_source_unchanged:false,exact_Owner_support_identity_rebound:true});
 for(const child of v.processes){
  const link=child.name==="link",tool=link?"stack-linker-session":"stack-module-compiler",want=link?G.linker:G.compiler;
  need(child.started===true&&child.exit_code===0&&child.stdout_EOF===true&&child.stderr_EOF===true&&!K.truth(child.timed_out)&&child.stderr_bytes===0,"every actual compiler/linker exit and whole EOF");
  same(child.argv,[out+"/toolchain/"+tool],"whole actual native child argv");same(child.cwd,out,"actual native child cwd");same(child.environment,{PATH:""},"actual empty PATH");need(child.timeout_seconds===120,"unchanged original native timeout");same(child.tool_identity,want,"whole selected native tool identity");
  same({bytes:child.input_bytes,sha256:child.input_sha256},K.original("cold/"+side+"/native/"+(link?"link.request.bin":child.name+".hepta")),"complete actual child input");
  same({bytes:child.stdout_bytes,sha256:child.stdout_sha256},link?image:K.original("cold/"+side+"/native/"+child.name+".o"),"complete actual child output");
  same({bytes:child.stderr_bytes,sha256:child.stderr_sha256},K.EMPTY,"whole original zero stderr");
 }
 const inputCensus=K.inputMap(v.inputs,"pins");
 return {complete_value_identity:id(v),source_fields:Object.fromEntries(["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"].map(k=>[k,v[k]])),deterministic_fields_identity:id(Object.fromEntries(["units","source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","limits","native_sha256","native_bytes","stack","linker_image16_derivation","qualified_streamed_linker_derivation"].map(k=>[k,v[k]]))),units:v.units,image,stack:v.stack,input_census:inputCensus,actual_child_count:v.processes.length,recorded_builder:v.actual_process_recording_derivation.current,compiled_ELF_bytes_read_here:false,relocation_rows_recomputed_here:false};
}
function phaseReport(name,v){
 const expected=K.expected[name];need(v.status===expected[1],"original complete phase producer status "+name);
 const summary={complete_value_identity:id(v),status:v.status};
 if(name==="source"){
  same(v.source,C.source,"source stage candidate");same(v.Owner_source,C.Owner_source,"source stage Owner");need(v.functions===3870&&v.units===63&&v.all_fixed_inputs_unchanged===true&&v.frozen_mapping_emitted_and_reparsed===true,"entire original source stage population");
  summary.proof=sourceProof(v.complete_source_proof);summary.binding=sourceBinding(v.complete_source_binding);summary.fixed_inputs=K.inputMap(v.complete_fixed_inputs);
 }else if(name==="linker-bind")summary.pair=toolPair(v);
 else if(name==="cold"){
  same(v.source,C.source,"cold stage whole source");same(v.native,fixed.native_image,"cold stage current image");need(v.functions===3870&&v.units_per_cold===63&&v.independently_produced_objects===126&&v.application_compiler_linker_children===128&&v.separately_recorded_fresh_linker_children===8,"separate whole original cold process counts");
  K.flags(v,{application_executed:false,Torch_executed:false,runtime_qualified:false,original_global_source_prediction_accepted:false,actual_ELF_relocation_rows_independently_counted_here:false});
  need(v.predicted_external_source_calls===39504,"original rejected source-global threshold is retained");
  summary.pair=toolPair(v.complete_qualified_streamed_linker_pair);summary.original_build_reports=v.original_build_reports;summary.physical_build_files_identity=id(v.physical_build_files);summary.compared_files_identity=id(v.complete_compared_files);summary.partition_files_identity=id(v.complete_partition_files);summary.stack=v.stack;
  same(v.original_build_reports.a,K.original("cold/a/native/build.json"),"whole a original build report");same(v.original_build_reports.b,K.original("cold/b/native/build.json"),"whole b original build report");
 }else if(name==="toolchain")need(v.all_inputs_unchanged===true,"whole original same-workspace toolchain stability");
 return summary;
}
function select(path){
 if(path.length===0)return false;
 if(path[0]==="complete_phase_reports")return path.length===3;
 if(path[0]==="complete_build_reports")return path.length===2;
 return path.length===1;
}
function accept(token){
 const path=token.path,v=P.parse(token.raw,"complete image-admission/"+path.join("/")).value;
 if(path[0]==="complete_phase_reports"){
  need(path.length===3&&K.normal.includes(path[1])&&["identity","complete_report","complete_phase"].includes(path[2]),"exact original phase-copy shape");
  const name=path[1],kind=path[2];
  if(kind==="identity"){pin(v);same(v,K.original(K.expected[name][0]),"original phase raw identity in archive");phasePins[name]=v;}
  else if(kind==="complete_phase")phaseRows[name]=v;
  else {rawReconstruction["phase/"+name]=originalJSON(token.raw,path.length,K.original(K.expected[name][0]));phaseReports[name]=phaseReport(name,v);}
  return;
 }
 if(path[0]==="complete_build_reports"){
  const side=path[1];need(side==="a"||side==="b","two fixed complete build reports");
  rawReconstruction["build/"+side]=originalJSON(token.raw,path.length,K.original("cold/"+side+"/native/build.json"));builds[side]=nativeBuild(side,v);return;
 }
 const key=path[0];need(!own(root,key),"unique complete image root field");
 if(key==="complete_source_proof"){proofs.proof=sourceProof(v);root[key]={complete_value_identity:proofs.proof.complete_value_identity};}
 else if(key==="complete_source_binding"){proofs.binding=sourceBinding(v);root[key]={complete_value_identity:proofs.binding.complete_value_identity};}
 else if(key==="complete_qualified_streamed_linker_pair"){proofs.pair=toolPair(v);root[key]={complete_value_identity:proofs.pair.complete_value_identity};}
 else if(key==="complete_original_registry"){
  K.status(v,"heptatorch.main3870.qualified-streamed-linker.actual-native-build-run.v1","PASS_COMPLETE_MAIN3870_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY");
  same(v.source,C.source,"whole original registry source");same(v.failed_phases,[],"no omitted failed original phase");same(v.phases.map(x=>x.phase),K.normal,"all seven original pre-custody phases in order");K.checkContext(v.context);
  registry={complete_value_identity:id(v),context:v.context,status:v.status,source:v.source,phases:v.phases.map(row=>({phase:row.phase,identity:id(row)})),complete_root_keys:Object.keys(v).sort()};
  rawReconstruction.registry=originalJSON(token.raw,1);root[key]={complete_value_identity:registry.complete_value_identity};
 }
 else {root[key]=v;if(key==="complete_registry_identity"){K.setSnapshot(v);if(rawReconstruction.registry)same(rawReconstruction.registry.identity,v,"exact whole original registry snapshot reconstructed");}}
}
function finish(){
 need(!closed,"single complete image projection conclusion");closed=true;
 K.status(root,"heptatorch.wide3870.same-workspace-application-image-binding.v1","PASS_CURRENT3870_COMPLETE_SOURCE_TOOL_AND_DOUBLE_COLD_BINDING_ONLY");K.setRoots(root,root.complete_registry_identity);
 same(root.source,C.source,"whole image admission source");same(root.Owner_source,C.Owner_source,"whole image admission Owner");same(root.native_producer_contract,fixed.native_contract_identity,"full active native source contract");
 need(root.fresh_linker_children===8&&root.runtime_compiler_linker_children===128&&root.units_per_cold===63&&root.Owner_imports===21,"exact source/Owner/process populations");
 K.flags(root,{native_executed_here:false,Torch_executed_here:false,compiler_executed_here:false,actual_ELF_relocation_rows_independently_counted_here:false,current_numeric_qualification:false});
 same(root.original_native_limits,G.limits,"all complete original native limits");same(root.original_source_packing_limits,G.source_packing_limits,"all complete packing limits");same(root.original_global_source_prediction,G.original_global_source_prediction,"unmodified rejected global-source prediction");
 need(registry&&proofs.proof&&proofs.binding&&proofs.pair,"all complete original proofs projected");
 same(Object.keys(phaseRows).sort(),K.normal.slice().sort(),"all original phase rows");same(Object.keys(phaseReports).sort(),K.normal.slice().sort(),"all original phase reports");same(Object.keys(phasePins).sort(),K.normal.slice().sort(),"all original phase identities");
 const terminals=[];
 for(let i=0;i<K.normal.length;i++){
  const name=K.normal[i],row=phaseRows[name],wanted=K.expected[name];
  same(registry.phases[i].identity,id(row),"entire original registry row equals received phase copy");
  need(row.phase===name&&row.status==="PASS"&&row.report_path===wanted[0]&&row.producer_status===wanted[1]&&row.all_fixed_inputs_unchanged===true,"complete actual original phase status/path");
  same(row.complete_producer_report,phasePins[name],"entire actual phase report identity");
  const python=K.py(row.argv),argv=K.phaseArgv(name,python);same(row.argv,argv,"actual original complete stage command");need(row.cwd===K.roots().base&&row.timeout_seconds===1800,"same original stage cwd/timeout");
  terminals.push({phase:name,terminal:K.supervised(row.process_receipt,argv,1800,{stdout:K.original("processes/"+name+"/runner.stdout"),stderr:K.original("processes/"+name+"/runner.stderr")}),complete_fixed_input_census:K.inputMap(row.complete_fixed_inputs),complete_raw_report:phasePins[name]});
 }
 same(proofs.proof.complete_value_identity,phaseReports.source.proof.complete_value_identity,"whole source proof copy");
 same(proofs.binding.complete_value_identity,phaseReports.source.binding.complete_value_identity,"whole source binding copy");
 same(proofs.pair.complete_value_identity,phaseReports["linker-bind"].pair.complete_value_identity,"whole linker binding copy");
 same(proofs.pair.complete_value_identity,phaseReports.cold.pair.complete_value_identity,"whole cold linker binding copy");
 T.keys(builds,["a","b"],"both complete current cold builds");same(builds.a.deterministic_fields_identity,builds.b.deterministic_fields_identity,"all original deterministic native fields equal");
 for(const side of ["a","b"]){
  same(builds[side].source_fields,proofs.proof.source_fields,"every original source proof field equals current build "+side);
  const image=root.images[side],out=K.roots().gate+"/cold/"+side+"/native";
  need(image.path===out+"/heptatorch","exact original current image path");same(image.identity,fixed.native_image,"actual current image bytes");same(image.complete_build_report,K.original("cold/"+side+"/native/build.json"),"actual whole build identity");K.physical(image.physical,image.identity,image.path);same(image.physical,K.originalPhysical("cold/"+side+"/native/heptatorch"),"entire current image physical row");
  const p=root.complete_physical_build_files[side];has(p,["executable","objects"],"whole original native physical census");
  same({bytes:p.executable.bytes,sha256:p.executable.sha256},image.identity,"full original executable identity");legacyStat(p.executable.stat,image.physical,"executable/"+side);
  same(Object.keys(p.objects).sort(),builds[side].units.map(x=>x.name).sort(),"all63 complete actual object physical rows");
  for(const unit of builds[side].units){const f=p.objects[unit.name];same({bytes:f.bytes,sha256:f.sha256},K.original("cold/"+side+"/native/"+unit.name+".o"),"whole object physical identity");legacyStat(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"object/"+side+"/"+unit.name);}
 }
 need(!P.valueEqual([root.images.a.physical.st_dev,root.images.a.physical.st_ino],[root.images.b.physical.st_dev,root.images.b.physical.st_ino]),"different original complete cold image files");
 same(id(root.complete_physical_build_files),phaseReports.cold.physical_build_files_identity,"whole actual native physical census copy");same(id(root.complete_compared_files),phaseReports.cold.compared_files_identity,"whole actual paired product census copy");
 const names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"].concat(builds.a.units.flatMap(x=>[x.name+".hepta",x.name+".o"]));
 need(names.length===130&&root.complete_compared_files.length===130,"all130 full original paired products");same(root.complete_compared_files.map(x=>x.path),names,"all original compared product paths in order");
 for(const row of root.complete_compared_files){same(row.identity,K.original("cold/a/native/"+row.path),"whole original a paired product");same(row.identity,K.original("cold/b/native/"+row.path),"whole original b paired product");need(row.distinct_inodes===true,"original independent product inode predicate");const a=K.originalPhysical("cold/a/native/"+row.path),b=K.originalPhysical("cold/b/native/"+row.path);need(!P.valueEqual([a.st_dev,a.st_ino],[b.st_dev,b.st_ino]),"actual archived separate paired product file");}
 const appSources=K.inputMap(root.complete_application_source_inputs,"facts",Object.fromEntries(Object.entries(K.requiredApp()).filter(([p])=>!p.endsWith("/"+C.namespace+"/contract.json")).concat([[K.roots().producer+"/"+G.namespace+"/contract.json",fixed.native_contract_identity]])));
 const nativeInputs=K.inputMap(root.complete_fixed_inputs);
 K.appFact(root.outer_context_input,K.roots().output+"/outer-context.json",K.local(K.A+"/outer-context.json"));
 same(rawReconstruction.registry.identity,root.complete_registry_identity,"all original registry snapshot bytes");
 return {schema:"heptatorch.main3870.original840.complete-image-context-review.v1",status:"PASS_RECEIVED_IMAGE_CONTEXT_SOURCE_AND_PAIR_BINDINGS_ONLY",source:C.source,Owner_source:C.Owner_source,images:root.images,roots:K.roots(),context:registry.context,whole_image_admission:K.local(K.A+"/image-admission/report.json"),complete_original_registry:registry,complete_original_raw_JSON_reconstructions:rawReconstruction,original_native_limits:root.original_native_limits,source_packing_limits:root.original_source_packing_limits,original_global_source_prediction:root.original_global_source_prediction,complete_source_proof_review:proofs.proof,complete_source_binding_review:proofs.binding,complete_linker_pair_review:proofs.pair,complete_native_build_reviews:builds,complete_legacy_native_stat_bindings:legacy_stat_bindings,complete_original_phase_terminals:terminals,complete_current_source_input_census:appSources,complete_current_native_input_census:nativeInputs,complete_compared_files:root.complete_compared_files,whole_native_binary_bytes_received_here:false,actual_ELF_relocation_rows_recomputed:false,original_full_native_qualification_replaced:false,application_numeric_qualification:false};
}
return Object.freeze({select,accept,finish,originalJSON});
}
