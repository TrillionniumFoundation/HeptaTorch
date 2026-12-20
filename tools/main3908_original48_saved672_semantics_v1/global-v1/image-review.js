function createMain3908Original48ImageReview(U,P,T,K,fixed,createSourceProofReview,createELFReportReview){
"use strict";
const {need,same,has,own,pin,id}=K,C=K.C,G=K.G;
const root=Object.create(null),phaseRows=Object.create(null),phaseReports=Object.create(null),phasePins=Object.create(null),builds=Object.create(null),rawReconstruction=Object.create(null),proofs=Object.create(null);
const S=createSourceProofReview(U,P,T,K,fixed),E=createELFReportReview(U,P,T,K,fixed),elfAudits=Object.create(null),sourceDocuments=Object.create(null),sourceDocValues=Object.create(null);
let registry=null,closed=false,sourceBindingOriginal=null;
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
function sourceProof(v){return S.review(v);}
function sourceBinding(v){sourceBindingOriginal=v;return S.binding(v);}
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
 need(v.status==="PASS_NATIVE_BUILD_ONLY"&&v.functions===3908&&v.complete_core_bodies_matched===3908&&v.units_planned===64&&Array.isArray(v.units)&&v.units.length===64,"entire actual native build source and unit counts");
 need(v.compiler_sha256===G.compiler.sha256&&v.linker_sha256===G.linker.sha256&&v.source_sha256===C.source.sha256&&v.link_exit===0,"actual fixed native tools and source");
 same(v.limits,G.limits,"all original native budgets");K.flags(v,{objects_reused:false,all_inputs_unchanged:true,result_executable_executed:false,runtime_qualified:false,torch_executed:false,full_pytorch_rewrite_complete:false});
 need(Number.isSafeInteger(v.stack.maximum_path_bytes)&&v.stack.maximum_path_bytes<=G.limits.stack_path_bytes,"actual reported complete native stack bound");
 const image={bytes:v.native_bytes,sha256:v.native_sha256};same(image,fixed.native_image,"both current3908 cold image bytes");same(image,K.original("cold/"+side+"/native/heptatorch"),"original archive complete image identity");
 need(v.native_bytes<=G.limits.image_bytes,"unchanged complete image byte limit");
 const names=v.units.map(x=>x.name);need(new Set(names).size===64&&Array.isArray(v.processes)&&v.processes.length===65,"all64 independent compiler units and linker");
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
function coldProcesses(v){
 need(Array.isArray(v.supervised_processes)&&v.supervised_processes.length===4,"all four original supervised cold preparation/build calls");
 const roots=K.roots(),rows=[];let at=0;
 for(const side of ["a","b"])for(const phase of ["partition","native"]){
  const r=v.supervised_processes[at++];need(r.side===side&&r.phase===phase,"entire original cold outer-process order");const python=K.py(r.receipt.argv),source=roots.gate+"/cold/"+side+"/source",native=roots.gate+"/cold/"+side+"/native";
  const argv=phase==="partition"?[python,"-I","-S","-B",roots.producer+"/"+G.partitioner_path,"--runtime",roots.gate+"/admission/complete-source/composed.hepta","--rng",roots.producer+"/"+G.rng_path,"--owners",roots.producer+"/"+G.owners_path,"--name",G.partition_name,"--prefix",G.partition_prefix,"--output",source]:[python,"-I","-S","-B",roots.producer+"/"+G.namespace+"/native_build.py","--base",roots.base,"--upstream",roots.upstream,"--manifest",source+"/manifest.json","--source-root",source,"--compiler",roots.gate+"/streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler","--linker",roots.gate+"/streamed-linker/cold-"+side+"/generator-session-linker-object-stream","--output",native];
  rows.push({side,phase,terminal:K.supervised(r.receipt,argv,1800,{stdout:K.original("cold/processes/"+side+"-"+phase+"/runner.stdout"),stderr:K.original("cold/processes/"+side+"-"+phase+"/runner.stderr")})});
 }
 for(const side of ["a","b"]){const part=v.complete_partition_files[side];same(part.manifest,fixed.source_plan.manifest_identity,"entire actual cold partition manifest");same(part.partition,K.original("cold/"+side+"/source/partition.json"),"whole original actual cold partition report");K.inputMap(part.complete_files);}
 return rows;
}
function phaseReport(name,v){
 const expected=K.expected[name];need(v.status===expected[1],"original complete phase producer status "+name);
 const summary={complete_value_identity:id(v),status:v.status};
 if(name==="source"){
  same(v.source,C.source,"source stage candidate");same(v.Owner_source,C.Owner_source,"source stage Owner");
  need(v.functions===3908&&v.units===64&&v.all_fixed_inputs_unchanged===true&&v.frozen_mapping_emitted_and_reparsed===true&&v.original_global_prediction_accepted===true&&v.parent_original_global_prediction_accepted===false&&v.qualification==="HOLD","entire original source stage population and preserved parent refusal");
  K.flags(v,{original_Python_executed:true,compiler_executed:false,linker_executed:false,application_executed:false,Torch_executed:false,runtime_qualified:false,full_pytorch_rewrite_complete:false});
  summary.proof=sourceProof(v.complete_source_proof);summary.binding=sourceBinding(v.complete_source_binding);summary.fixed_inputs=K.inputMap(v.complete_fixed_inputs);
  need(Array.isArray(v.supervised_processes)&&v.supervised_processes.length===1&&v.supervised_processes[0].phase==="wide-source-prepare","one exact original supervised source-preparation process");
  const receipt=v.supervised_processes[0].receipt,python=K.py(receipt.argv),r=K.roots();
  const argv=[python,"-I","-S","-B",r.producer+"/"+G.namespace+"/compose.py","--base",r.base,"--output",r.gate+"/admission/wide-source"];
  summary.source_preparation_terminal=K.supervised(receipt,argv,1800,{stdout:K.original("admission/processes/wide-source-prepare/runner.stdout"),stderr:K.original("admission/processes/wide-source-prepare/runner.stderr")});
  summary.complete_source_process_array_identity=id(v.supervised_processes);summary.complete_source_process_receipt_identity=id(receipt);
 }else if(name==="linker-bind")summary.pair=toolPair(v);
 else if(name==="cold"){
  same(v.source,C.source,"cold stage whole source");same(v.native,fixed.native_image,"cold stage current image");
  need(v.functions===3908&&v.units_per_cold===64&&v.independently_produced_objects===128&&v.application_compiler_linker_children===130&&v.separately_recorded_fresh_linker_children===8,"separate complete original cold process counts");
  K.flags(v,{application_executed:false,Torch_executed:false,runtime_qualified:false,original_global_source_prediction_accepted:true,actual_ELF_relocation_rows_independently_counted_here:true,actual_numeric_or_performance_qualification_pending:true,parent_original_global_source_prediction_accepted:false,native_tools_executed:true,full_pytorch_rewrite_complete:false});
  need(v.predicted_external_source_calls===32732&&v.actual_ELF_relocation_rows_per_cold===32732&&v.unchanged_strict_global_relocation_limit===32768,"unchanged strict original source-global threshold");
  summary.pair=toolPair(v.complete_qualified_streamed_linker_pair);summary.original_build_reports=v.original_build_reports;summary.physical_build_files_identity=id(v.physical_build_files);summary.compared_files_identity=id(v.complete_compared_files);summary.partition_files_identity=id(v.complete_partition_files);summary.stack=v.stack;summary.complete_actual_ELF_and_stack_audits=v.complete_actual_ELF_and_stack_audits;summary.complete_cold_outer_processes=coldProcesses(v);summary.complete_fixed_input_census=K.inputMap(v.complete_fixed_inputs);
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
  K.status(v,"heptatorch.main3908.call-forwarders.actual-native-build-run.v1","PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY");
  same(v.source,C.source,"whole original registry source");same(v.failed_phases,[],"no omitted failed original phase");same(v.phases.map(x=>x.phase),K.normal,"all seven original pre-custody phases in order");K.checkContext(v.context);
  registry={complete_value_identity:id(v),context:v.context,status:v.status,source:v.source,phases:v.phases.map(row=>({phase:row.phase,identity:id(row)})),complete_root_keys:Object.keys(v).sort()};
  rawReconstruction.registry=originalJSON(token.raw,1);root[key]={complete_value_identity:registry.complete_value_identity};
 }
 else {root[key]=v;if(key==="complete_registry_identity"){K.setSnapshot(v);if(rawReconstruction.registry)same(rawReconstruction.registry.identity,v,"exact whole original registry snapshot reconstructed");}}
}
const REQUIRED_SOURCE_DOCUMENTS=[
"admission/processes/wide-source-prepare/runner.json","admission/source-processes.json",
"admission/wide-source/historical-source-qualification.json","admission/wide-source/input-custody-before.json","admission/wide-source/input-custody-after.json",
"admission/wide-source/prepared/independent-check-only/build.json","admission/wide-source/prepared/parent-preparation/report.json",
"admission/wide-source/prepared/partition/manifest.json","admission/wide-source/prepared/partition/partition.json",
"admission/wide-source/prepared/report.json","admission/wide-source/prepared/source/composition.json",
"admission/wide-source/prepared/source/source-admission.json","admission/wide-source/result.json"];
function acceptSourceDocument(path,raw){
 need(!closed&&REQUIRED_SOURCE_DOCUMENTS.includes(path)&&!own(sourceDocuments,path),"one complete original required source document");
 same(U.identity(raw),K.local(path),"complete original source document bytes");same(K.local(path),K.original(path),"received whole source document matches original archive");
 const value=P.parse(raw,"current3908 original source/"+path).value;
 sourceDocuments[path]={path,identity:K.local(path),complete_original_value_identity:id(value)};
 if(path.endsWith("/input-custody-before.json"))sourceDocValues.before=value;
 else if(path.endsWith("/input-custody-after.json"))sourceDocValues.after=value;
 else if(path==="admission/wide-source/prepared/source/composition.json")sourceDocValues.composition=S.compositionDocument(value);
 else if(path==="admission/wide-source/prepared/partition/manifest.json")same(value,fixed.source_plan.manifest,"entire separately received frozen manifest");
 return sourceDocuments[path];
}
function acceptELFAudit(side,raw){
 need(!closed&&(side==="a"||side==="b")&&!own(elfAudits,side)&&builds[side],"single original full ELF report after its complete build report");
 const path="cold/"+side+"/native/relocation-audit.json";same(U.identity(raw),K.local(path),"whole original actual ELF and stack report");same(K.local(path),K.original(path),"original entire archive audit identity");
 const value=P.parse(raw,"complete original ELF/stack/"+side).value;elfAudits[side]=E.review(side,value,builds[side]);return elfAudits[side];
}
function completeSourceJoin(){
 same(Object.keys(sourceDocuments).sort(),REQUIRED_SOURCE_DOCUMENTS.slice().sort(),"all separately received whole original source documents");
 for(const row of proofs.proof.complete_original_value_bindings)same(sourceDocuments[row.path],row,"entire original source value agrees with nested source proof");
 same(sourceDocValues.composition,sourceDocuments["admission/wide-source/prepared/source/composition.json"],"whole separately received composition document");
 same(sourceDocuments["admission/source-processes.json"].complete_original_value_identity,phaseReports.source.complete_source_process_array_identity,"entire source process list agrees");
 same(sourceDocuments["admission/processes/wide-source-prepare/runner.json"].complete_original_value_identity,phaseReports.source.complete_source_process_receipt_identity,"entire original source process Owner receipt agrees");
 need(sourceDocValues.before&&sourceDocValues.after&&sourceBindingOriginal,"all original source-custody documents and full input facts are present");
 const result=S.custody(sourceDocValues.before,sourceDocValues.after,proofs.proof,sourceBindingOriginal);
 return {complete_source_document_receipts:REQUIRED_SOURCE_DOCUMENTS.map(path=>sourceDocuments[path]),complete_original207_and118_custody:result,all_original_full_source_document_joins:true};
}

function finish(){
 need(!closed,"single complete image projection conclusion");closed=true;
 K.status(root,"heptatorch.main3908.same-workspace-application-image-binding.v1","PASS_CURRENT3908_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY");K.setRoots(root,root.complete_registry_identity);
 same(root.source,C.source,"whole image admission source");same(root.Owner_source,C.Owner_source,"whole image admission Owner");same(root.native_producer_contract,fixed.native_contract_identity,"full active native source contract");
 need(root.fresh_linker_children===8&&root.runtime_compiler_linker_children===130&&root.units_per_cold===64&&root.Owner_imports===21,"exact source/Owner/process populations");
 K.flags(root,{native_executed_here:false,Torch_executed_here:false,compiler_executed_here:false,actual_ELF_relocation_rows_independently_counted_here:false,current_numeric_qualification:false,complete_prior_ELF_and_stack_audits_revalidated:true});
 need(root.actual_ELF_relocation_rows_bound_per_cold===32732,"original actual complete relocation population");
 same(root.original_native_limits,G.limits,"all complete original native limits");same(root.original_source_packing_limits,G.source_packing_limits,"all complete packing limits");same(root.original_global_source_prediction,G.original_global_source_prediction,"unmodified accepted current global-source prediction");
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
  same(Object.keys(p.objects).sort(),builds[side].units.map(x=>x.name).sort(),"all64 complete actual object physical rows");
  for(const unit of builds[side].units){const f=p.objects[unit.name];same({bytes:f.bytes,sha256:f.sha256},K.original("cold/"+side+"/native/"+unit.name+".o"),"whole object physical identity");legacyStat(f.stat,K.originalPhysical("cold/"+side+"/native/"+unit.name+".o"),"object/"+side+"/"+unit.name);}
 }
 need(!P.valueEqual([root.images.a.physical.st_dev,root.images.a.physical.st_ino],[root.images.b.physical.st_dev,root.images.b.physical.st_ino]),"different original complete cold image files");
 same(id(root.complete_physical_build_files),phaseReports.cold.physical_build_files_identity,"whole actual native physical census copy");same(id(root.complete_compared_files),phaseReports.cold.compared_files_identity,"whole actual paired product census copy");
 const names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"].concat(builds.a.units.flatMap(x=>[x.name+".hepta",x.name+".o"]));
 need(names.length===132&&root.complete_compared_files.length===132,"all132 full original paired products");same(root.complete_compared_files.map(x=>x.path),names,"all original compared product paths in order");
 for(const row of root.complete_compared_files){same(row.identity,K.original("cold/a/native/"+row.path),"whole original a paired product");same(row.identity,K.original("cold/b/native/"+row.path),"whole original b paired product");need(row.distinct_inodes===true,"original independent product inode predicate");const a=K.originalPhysical("cold/a/native/"+row.path),b=K.originalPhysical("cold/b/native/"+row.path);need(!P.valueEqual([a.st_dev,a.st_ino],[b.st_dev,b.st_ino]),"actual archived separate paired product file");}
 const appSources=K.inputMap(root.complete_application_source_inputs,"facts",Object.fromEntries(Object.entries(K.requiredApp()).filter(([p])=>!p.endsWith("/"+C.namespace+"/contract.json")).concat([[K.roots().producer+"/"+G.namespace+"/contract.json",fixed.native_contract_identity]])));
 const nativeInputs=K.inputMap(root.complete_fixed_inputs);
 K.appFact(root.outer_context_input,K.roots().output+"/outer-context.json",K.local(K.A+"/outer-context.json"));
 same(rawReconstruction.registry.identity,root.complete_registry_identity,"all original registry snapshot bytes");
 const completeSource=completeSourceJoin();
 T.keys(elfAudits,["a","b"],"both full actual original ELF and stack reports received and reviewed");
 for(const side of ["a","b"]){
  const summary=elfAudits[side].complete_original_summary;
  same(summary,root.complete_actual_ELF_and_stack_audits[side],"entire original application ELF/stack summary equals all full rows");
  same(summary,phaseReports.cold.complete_actual_ELF_and_stack_audits[side],"entire cold ELF/stack summary equals all full rows");
 }
 same(elfAudits.a.complete_original_summary.original_machine_stack,elfAudits.b.complete_original_summary.original_machine_stack,"all original complete cold machine-stack paths equal");
 same(elfAudits.a.complete_original_summary.complete_forwarder_frame_records,elfAudits.b.complete_original_summary.complete_forwarder_frame_records,"all24 complete actual forwarder frame records equal");

 return {schema:"heptatorch.main3908.original48.complete-image-context-review.v1",status:"PASS_COMPLETE_ORIGINAL3908_IMAGE_SOURCE_ELF_STACK_REPORT_BINDINGS_ONLY",source:C.source,Owner_source:C.Owner_source,images:root.images,roots:K.roots(),context:registry.context,whole_image_admission:K.local(K.A+"/image-admission/report.json"),complete_original_registry:registry,complete_original_raw_JSON_reconstructions:rawReconstruction,original_native_limits:root.original_native_limits,source_packing_limits:root.original_source_packing_limits,original_global_source_prediction:root.original_global_source_prediction,complete_source_proof_review:proofs.proof,complete_source_binding_review:proofs.binding,complete_linker_pair_review:proofs.pair,complete_native_build_reviews:builds,complete_legacy_native_stat_bindings:legacy_stat_bindings,complete_original_phase_terminals:terminals,complete_current_source_input_census:appSources,complete_current_native_input_census:nativeInputs,complete_compared_files:root.complete_compared_files,whole_native_binary_bytes_received_here:false,actual_ELF_relocation_rows_recomputed:false,original_full_native_qualification_replaced:false,complete_current_source_document_review:completeSource,complete_actual_ELF_and_stack_report_reviews:elfAudits,complete_cold_outer_process_terminals:phaseReports.cold.complete_cold_outer_processes,native_source_and_image_report_binding_complete:true,actual_ELF_binary_bytes_received:false,application_numeric_qualification:false,global_qualification:"HOLD"};
}
return Object.freeze({select,accept,acceptSourceDocument,acceptELFAudit,finish,originalJSON,requiredSourceDocuments:()=>REQUIRED_SOURCE_DOCUMENTS.slice()});
}
