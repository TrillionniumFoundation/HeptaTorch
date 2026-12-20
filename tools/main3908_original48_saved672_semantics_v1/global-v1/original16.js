function createMain3908Original48Original16GlobalReview(U,P,T,K,fixed){
"use strict";
const {need,same}=K,C=K.C,S=fixed.original16_contract,PREFIX=K.A+"/original-adam16";
const wireKeys=["frames","snapshots","literal_factories","group_inventories","state_inventories","state_publications","gradient_queries","dtype_queries","dtype_updates","held_gradient_identities","held_state_identities"];
const replayKeys=wireKeys.concat(["complete_opcode_census","all_commands_consumed","every_snapshot_bound_to_actual_handle","complete_literal_requests_exact","all_native_observer_assertions_replayed"]);
function coldBinding(v,side,image){
 K.status(v,"heptatorch.main3884-original-adam16.same-workspace-cold-binding.v1","PASS_EXACT_SUCCESSOR_TWO_COLD_BINDING_ONLY");
 need(image.native_source_and_image_report_binding_complete===true&&image.global_qualification==="HOLD","independently completed original image/source/ELF report review");
 same(v.source,C.source,"entire original16 current source");same(v.Owner_source,C.Owner_source,"entire original16 unchanged Owner source");same(v.native,image.images[side].identity,"same actual current image");need(v.side===side,"same original cold side");
 same(v.actual_workflow_context,image.context,"same complete original outer build context");
 same(v.current_run,image.complete_original_raw_JSON_reconstructions.registry.identity,"same original seven-phase run snapshot, not the later custody archive run");
 same(v.current_cold,K.local("cold/result.json"),"whole actual current cold report");
 same(v.source_phase,K.local("admission/result.json"),"whole actual current source binding report");
 same(v.fresh_linker_pair,K.local("linker-bind/result.json"),"whole fresh actual linker pair");
 same([v.runtime_compiler_linker_children,v.separate_fresh_linker_native_children,v.actual_ELF_relocation_rows_bound_per_cold,v.strict_global_relocation_limit],[130,8,32732,32768],"all original compiler/linker and strict relocation bounds");
 K.flags(v,{complete_prior_ELF_and_stack_audits_revalidated:true,current_build_native_executed:true,application_executed_here:false,Torch_executed_here:false,historical_baseline_image_inherited:false,whole_PyTorch_rewrite_complete:false});
 need(v.qualification==="HOLD","original16 build binding alone cannot grant application qualification");
 same(v.compared_files,image.complete_compared_files,"all132 original paired products and ordering");
 T.keys(v.images,["a","b"],"both original16 current images");
 for(const side2 of ["a","b"]){
  const actual=v.images[side2],current=image.images[side2],physical=actual.physical;
  same(actual.path,current.path,"same entire current image path");same(actual.identity,current.identity,"same complete current image bytes");
  T.keys(physical,["bytes","sha256","stat"],"complete original native executable physical wrapper");
  same({bytes:physical.bytes,sha256:physical.sha256},current.identity,"legacy complete executable identity");
  const keys=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"];T.keys(physical.stat,keys,"complete original six-field native stat without invented nlink");
  for(const key of keys){T.integer(physical.stat[key],"lossless original native stat");same(physical.stat[key],current.physical[key],"entire independently recorded current common physical field");}
  same(v.complete_actual_ELF_and_stack_audits[side2],image.complete_actual_ELF_and_stack_report_reviews[side2].complete_original_summary,"entire original16 ELF/stack summary equals all independently reviewed rows");
 }
 same(v.inputs,Object.fromEntries(Object.entries(v.complete_fixed_inputs).map(([p,r])=>[p,{bytes:r.bytes,sha256:r.sha256}])),"all logical original16 inputs exactly project the complete native physical map");
 return {status:"PASS_COMPLETE_ORIGINAL16_CURRENT_COLD_REPORT_ASSOCIATION_ONLY",side,whole_cold_binding:K.local(PREFIX+"/"+side+"/initial-binding.json"),native:v.native,complete_input_census:K.inputMap(v.complete_fixed_inputs),all_original_six_field_stats_bound:true,missing_legacy_nlink_inferred:false,actual_ELF_binary_read:false,global_qualification:"HOLD"};
}
function staged(side,config,manifest,nativeManifest,initial,saved,image){
 const source=PREFIX+"/"+side+"/source",abs=K.roots().gate+"/"+source;
 same(initial,saved,"entire original16 saved initial and observed production admissions");
 coldBinding(initial,side,image);
 const wanted={source:C.source,native:image.images[side].identity,native_binding_pending:false,image_side:side,gate_root:K.roots().gate,baseline_root:K.roots().base,upstream_root:K.roots().upstream,producer_root:K.roots().producer,production_root:K.roots().producer,runtime_image_inherited:false,native_contract:C.native_producer.contract,outer_workflow_context:image.context,production:{resource_report:initial.current_run,paired_report:initial.current_cold}};
 same(config,wanted,"every complete actual original16 generated runtime configuration field");
 const expected={};for(const [path,name]of Object.entries(S.staged_source_map)){same(K.local(source+"/"+path),S.files[name],"whole unchanged original16 staged source copy");expected[path]=S.files[name];}
 expected["native/production-binding.json"]=K.local(source+"/native/production-binding.json");
 const nf=Object.fromEntries(Object.entries(expected).filter(([p])=>p.startsWith("native/")).map(([p,x])=>[p.slice(7),x]));
 same(nativeManifest,{schema:"heptatorch.main3777-adam-order.native-source-manifest.v1",source:C.source,native:image.images[side].identity,image_side:side,files:nf},"entire original staged native source manifest");
 expected["native/native-source-manifest.json"]=K.local(source+"/native/native-source-manifest.json");
 same(manifest,{schema:"heptatorch.main3777-adam-order.strict-source-manifest.v1",source:C.source,native:image.images[side].identity,image_side:side,files:expected,paired_build_report:initial.current_cold,resource_build_report:initial.current_run,original_reference_reexecuted:false,original_reference_private_environment_reopened:false},"entire original staged application source manifest");
 const actual=fixed.files.filter(f=>f.path.startsWith(source+"/")&&f.path!==source+"/source-manifest.json").map(f=>f.path.slice(source.length+1)).sort();
 same(actual,Object.keys(expected).sort(),"all original staged source bodies received with no omissions or additions");
 return {status:"PASS_COMPLETE_ORIGINAL16_STAGED_SOURCE_AND_CONFIG_ONLY",side,complete_source:K.local(source+"/source-manifest.json"),complete_native_source:K.local(source+"/native/native-source-manifest.json"),complete_binding:K.local(source+"/native/production-binding.json"),complete_stage_files:expected,original16_source_execution_here:false,global_qualification:"HOLD"};
}
function nativeMeta(side,m,rowCount,image,config,initial){
 K.status(m,"heptatorch.main3884-original-adam16.public16-native-observation.v1","PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS");
 same([m.cases,m.cycles,m.snapshots,m.frames,rowCount],[16,128,3104,12512,16],"all complete original16 native observations");
 same(m.source,C.source,"whole original16 current source");same(m.native,image.images[side].identity,"same current original16 image");same(m.cases_file,S.fixed_case_source,"entire original16 frozen case file");
 same(m.paired_build_report,initial.current_cold,"whole original16 paired report");same(m.resource_build_report,initial.current_run,"whole original16 current seven-phase report");
 same(m.production_admission,K.local(PREFIX+"/"+side+"/observed/native/production-admission.json"),"entire original16 actual production admission");
 need(m.current_cold_side===side&&m.build_report_kind==="current3908_run_and_complete64_cold_and_actual_ELF","exact current original16 source/binary report generation");
 K.flags(m,{complete_new_production_admission:true,original_observe_body_unchanged:true,historical_runtime_image_inherited:false,only_public_protocol_used:true,process_memory_accessed:false,host_expected_numeric_values_computed:false,HIA_native_executed:true,Torch_executed:false,independent_reference_join:false,whole_PyTorch_rewrite_complete:false});
 same(m.failed_cases,[],"all original16 native cases completed");same(config.native,m.native,"actual configured original16 native identity");
 return {status:"PASS_COMPLETE_ORIGINAL16_NATIVE_AGGREGATE_CONTEXT_ONLY",side,whole_original_aggregate:K.local(PREFIX+"/"+side+"/observed/native/report.json"),complete_population:{cases:16,cycles:128,snapshots:3104,frames:12512},complete_input_census:K.inputMap(m.inputs,"pins"),actual_case_rows:rowCount,global_qualification:"HOLD"};
}
function qualification(side,q,independent,reference){
 K.status(q,"heptatorch.main3777-adam-order.public16-complete-join.v1","PASS_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC");
 same([q.cases,q.cycles,q.difference_count],[16,128,0],"all original16 complete successful comparisons");same(q.differences,[],"no original16 numeric differences");
 same(q.policy,S.comparison,"unchanged exact original16 finite word and signed-zero policy");same(q.source,C.source,"whole original16 qualified source");same(q.native,independent.native,"same independently replayed current image");
 same(q.cases_file,S.fixed_case_source,"complete original16 cases");same(q.fixed_reference,S.fixed_reference,"complete original16 historical math");
 same(q.fixed_reference_outer,S.reference_observed_files["report.json"],"complete original16 outer reference");
 same(q.native_observation,K.local(PREFIX+"/"+side+"/observed/native/report.json"),"entire original16 native aggregate");
 same(q.complete_new_production_admission,K.local(PREFIX+"/"+side+"/observed/native/production-admission.json"),"whole original16 saved production admission");
 same(q.paired_build_report,K.local("cold/result.json"),"whole original16 paired build");same([q.paired_units,q.paired_products,q.compiler_link_processes,q.separate_fresh_linker_processes],[64,132,130,8],"all original unchanged64/132/130+8 build predicates");need(q.current_cold_side===side,"same exact original16 cold side");
 same(q.historical_fixed_reference_scope,reference.complete_historical_scope,"every original historical reference scope field");
 same(q.audit,{process_attempts:0,Torch_import_attempts:0},"entire original16 pure audit");
 K.flags(q,{complete_original_source_gates_retained:true,complete_current_source_reproduction_verified:true,original_public_matrix_arithmetic_unchanged:true,native_executed_here:false,Torch_executed_here:false,process_memory_accessed:false,legacy_14_field_Owner_gate_completed:false,previous_RMSprop_or_Adam_matrices_replaced:false,whole_PyTorch_rewrite_complete:false});
 need(q.reference_original_fields_archived===14&&q.public_fields_compared===12,"original public12 and archived14 scope");
 need(independent.cases===16&&independent.cycles===128&&independent.frames===12512&&independent.snapshots===3104&&independent.fields===37248&&independent.difference_count===0&&independent.failed_cases.length===0,"all independently replayed original16 case populations and comparisons");
 const words=independent.words,counts={snapshots:3104,field_comparisons:37248,float32_words:words["0"]||0,exact_float32_words:words["0"]||0,float64_words:words["4"]||0,exact_float64_words:words["4"]||0,replayed_frames:12512,replayed_snapshots:3104};
 same(q.counters,counts,"all independent actual original16 floating-word and saved-frame counters");
 same(q.wire_cases,independent.original_wire_cases,"all complete original16 per-case wire and lifecycle rows");
 const totals=Object.fromEntries(wireKeys.map(k=>[k,q.wire_cases.reduce((n,r)=>{need(Number.isSafeInteger(r[k])&&r[k]>=0,"bounded original16 wire total item");return n+r[k];},0)]));
 same(q.wire_totals,totals,"every independently recomputed original16 wire total");
 need(q.wire_cases.length===16&&q.wire_totals.frames===12512,"complete original16 wire population");
 return {status:"PASS_COMPLETE_ORIGINAL16_NUMERIC_OWNER_TRAFFIC_AND_QUALIFICATION_JOIN_ONLY",side,whole_qualification:K.local(PREFIX+"/"+side+"/qualification/report.json"),complete_counters:counts,complete_wire_cases:q.wire_cases,complete_wire_totals:totals,complete_historical_reference_scope:q.historical_fixed_reference_scope,complete_input_census:K.inputMap(q.inputs,"pins"),legacy_14_field_Owner_gate_completed:false,global_qualification:"HOLD"};
}
function sideResult(side,v,q,binding){
 need(v.status==="PASS_ORIGINAL_ADAM16_CURRENT_IMAGE"&&v.image_side===side&&v.qualification==="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY","entire original16 successful side result");
 K.flags(v,{native_executed:true,comparison_attempted:true,comparison_executed:true});same(v.complete_initial_cold_binding,binding,"every original initial cold binding field retained");
 same(v.complete_native_resource_report,K.local(PREFIX+"/"+side+"/observed/report.json"),"whole original16 resource report");same(v.complete_qualification,K.local(PREFIX+"/"+side+"/qualification/report.json"),"whole original16 qualification report");
 same(v.counters,q.counters,"entire original16 counters saved to side");same(v.wire_totals,q.wire_totals,"entire original16 wire totals saved to side");
 same([v.cases,v.cycles,v.snapshots,v.frames],[16,128,3104,12512],"entire original16 side population");
 need(!K.own(v,"error"),"no original16 hidden per-side failure");return v;
}
function master(v,image,sides,phaseRecords,extension,archive){
 K.status(v,"heptatorch.main3884-original-adam16.actual-double-cold-public16.v1","PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES");
 same(v.source,C.source,"complete original16 master source");same(v.actual_native,image.images.a.identity,"complete original16 actual image");same(v.original_fixed_reference,S.fixed_reference,"whole original16 fixed reference");
 K.flags(v,{historical_reference_reexecuted:false,runtime_image_inherited:false,application_attempted:true,all_original_numeric_fields_and_tolerances_preserved:true,whole_PyTorch_rewrite_complete:false,all_complete_source_inputs_unchanged:true});
 need(v.qualification==="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"&&!K.own(v,"failure"),"original16 public-only scope and no hidden failure");
 same([v.native_case_processes_actual,v.cycles_actual,v.snapshots_actual,v.frames_actual],[32,256,6208,25024],"complete original16 both-image population");
 same(v.per_image,{cases:16,cycles:128,snapshots:3104,frames:12512,public_fields:12,reference_fields:14},"all original16 per-image fields");
 T.keys(v.sides,["a","b"],"both entire original16 sides");for(const side of ["a","b"])same(v.sides[side],sides[side],"entire original16 side result equals separately read body");
 same(sides.a.counters,sides.b.counters,"all original16 same original cold counters");same(sides.a.wire_totals,sides.b.wire_totals,"all original16 same original cold traffic counts");
 const order=["a/native16","a/pure16","b/native16","b/pure16"];same(v.processes.map(r=>r.label),order,"all four unchanged original16 phase order");
 const processes=[];
 for(const row of v.processes){
  const [side,label]=row.label.split("/"),dir=PREFIX+"/processes/"+side+"/"+(label==="native16"?"native":"pure"),full=K.roots().gate+"/"+PREFIX+"/"+side,python=K.py(row.argv);
  const argv=label==="native16"?[python,"-I","-S","-B",full+"/source/native/run_native.py","--build-output",K.roots().gate,"--supervisor",full+"/source/native/basis-supervisor.py","--repository",K.roots().producer,"--output",full+"/observed","--manifest-sha256",K.local(PREFIX+"/"+side+"/source/native/native-source-manifest.json").sha256]:[python,"-I","-S","-B",full+"/source/compare.py","--source",full+"/source","--native",full+"/observed","--reference",K.roots().gate+"/"+PREFIX+"/historical-reference","--output",full+"/qualification","--manifest-sha256",K.local(PREFIX+"/"+side+"/source/source-manifest.json").sha256];
  need(row.status==="PASS"&&row.cwd===K.roots().producer&&row.timeout_seconds===1800&&!K.own(row,"error"),"unchanged original16 full phase status and limits");same(row.argv,argv,"entire original16 actual command");
  const r=phaseRecords[row.label];need(r,"complete separately received original16 phase runner");same(r.runner,row.receipt,"complete original16 phase runner equals controller embedding");
  processes.push({label:row.label,complete_terminal:K.supervised(r.runner,argv,1800,{stdout:r.stdout.identity,stderr:r.stderr.identity}),whole_runner:K.local(dir+"/runner.json")});
 }
 need(extension.status==="PASS_ORIGINAL_ADAM16_CURRENT_PAIR"&&extension.controller_returncode===0&&extension.reported_original_status===v.status,"entire original16 outer in-process controller result");
 same(extension.complete_run,K.local(PREFIX+"/run.json"),"whole original16 master in outer extension");
 same(extension.actual_counts,C.original_adam16_replay.expected_both_images,"all original16 outer extension counts");
 K.flags(extension,{actual_Torch_reexecuted:false,original_failure_conclusions_changed:false});
 same(extension.complete_archive,K.local(K.A+"/original-adam16-archive/complete-archive.json"),"whole original16 transport-only archive report");
 need(archive.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&extension.archive_status===archive.status&&archive.qualification==="TRANSPORT_ONLY","complete original16 original archive scope");
 K.flags(archive,{independent_every_payload_readback:true,all_original_payloads_unchanged:true,earlier_failure_conclusions_changed:false,actual_Torch_reexecuted:false});
 return {status:"PASS_COMPLETE_ORIGINAL16_BOTH_IMAGE_CONTROLLER_AND_OWNER_REPORTS_ONLY",whole_master:K.local(PREFIX+"/run.json"),complete_original_phase_processes:processes,complete_original_input_census:K.inputMap(v.complete_source_inputs),complete_actual_population:extension.actual_counts,complete_original_archive:extension.complete_archive,earlier_failure_conclusions_changed:false,current_original_private_snapshot_received:false,original_private_environment_reopened:false,global_qualification:"HOLD"};
}
return Object.freeze({coldBinding,staged,nativeMeta,qualification,sideResult,master,wireKeys:wireKeys.slice(),replayKeys:replayKeys.slice()});
}
