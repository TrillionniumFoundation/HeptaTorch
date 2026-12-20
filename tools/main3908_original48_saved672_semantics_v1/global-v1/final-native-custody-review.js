function createMain3908Original48FinalNativeReview(U,P,T,K,fixed){
"use strict";
const {need,same}=K,G=K.G,NAMES=["streamed-linker/toolchain","streamed-linker/cold-a","streamed-linker/cold-b"],PHASES=K.normal.concat(["custody"]);
function inputSnapshotReport(name,build,custodyRow){
 const originalPath=name+"/build.json",copyPath="custody/"+originalPath;
 need(build&&build.inputs&&typeof build.inputs==="object"&&!Array.isArray(build.inputs),"complete original attempted-input table");
 same(custodyRow.original,K.local(originalPath),"whole selected original attempted build");
 same(custodyRow.copied_report,K.original(copyPath),"whole separately archived custody build");
 need(custodyRow.source===K.roots().gate+"/"+originalPath,"exact original custody source path");
 const entries=Object.entries(build.inputs);need(custodyRow.attempted_inputs===entries.length&&entries.length>0,"every original attempted input counted");
 const originals=[],unique=new Set();
 for(const[path,fact]of entries){
  K.abs(path);K.has(fact,["bytes","sha256","mode"],"complete original snapshot input fact");
  const identity={bytes:fact.bytes,sha256:fact.sha256};K.pin(identity);
  need(Number.isSafeInteger(fact.mode)&&fact.mode>=0&&fact.mode<=4095,"original input mode retained");
  const relative="input-snapshots/"+identity.sha256+".bin",archived="custody/"+name+"/"+relative;
  same(K.original(archived),identity,"each original immutable custody snapshot identity");
  const a=K.archive.get(archived);need(a.mode===256,"original snapshot is readonly0400");
  K.physical(a.physical,identity,archived,false);
  need((T.integer(a.physical.st_mode)&4095n)===256n,"complete original snapshot permission bits");
  const expected={path:relative,...fact};
  if(K.own(build,"complete_input_snapshots")){
   need(build.complete_input_snapshots&&K.own(build.complete_input_snapshots,path),"original build already contains its complete snapshot map");
   same(build.complete_input_snapshots[path],expected,"all original preexisting snapshot fields preserved");
  }
  unique.add(archived);originals.push({original_path:path,complete_original_input:fact,complete_snapshot_record:expected,complete_archived_member:{path:archived,identity,mode:a.mode,physical:a.physical},snapshot_body_in_selected1071:K.files.has(archived),snapshot_payload_reread_by_this_review:false});
 }
 if(K.own(build,"complete_input_snapshots"))same(Object.keys(build.complete_input_snapshots).sort(),Object.keys(build.inputs).sort(),"all preexisting snapshot paths");
 const actual=Array.from(K.archive.keys()).filter(p=>p.startsWith("custody/"+name+"/input-snapshots/")).sort();
 same(actual,Array.from(unique).sort(),"complete archived snapshot member population, including duplicate identity collapse");
 return{name,complete_original_build:K.local(originalPath),complete_archived_copied_build:K.original(copyPath),attempted_inputs:entries.length,unique_archived_snapshot_members:unique.size,complete_original_inputs_and_snapshot_metadata:originals,copied_build_body_in_selected1071:K.files.has(copyPath),copied_build_payload_reread_by_this_review:false,all_snapshot_payloads_received_here:false};
}
function review(finalRun,custody,image,documents,attemptedBuilds){
 need(image&&image.native_source_and_image_report_binding_complete===true&&image.global_qualification==="HOLD","complete original seven-phase image/source/ELF report review first");
 K.status(finalRun,"heptatorch.main3908.call-forwarders.actual-native-build-run.v1","PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY");
 same(finalRun.source,K.C.source,"whole actual final native source");
 same(finalRun.phases.map(x=>x.phase),PHASES,"all eight original native/custody phases in exact order");
 same(finalRun.failed_phases,[],"no omitted final failed phase");
 K.flags(finalRun,{qualification:"HOLD",runtime_qualified:false,full_pytorch_rewrite_complete:false,Torch_executed:false,application_executed:false,earlier_failure_conclusions_changed:false});
 K.checkContext(finalRun.context);same(finalRun.context,image.context,"final eight-phase and earlier seven-phase original contexts");
 const prior={...finalRun,phases:finalRun.phases.slice(0,7)};
 same(K.id(prior),image.complete_original_registry.complete_value_identity,"whole final registry minus only custody exactly equals original seven-phase snapshot");
 const w=finalRun.complete_workflow,wp=fixed.original_workflow;
 K.has(w,["identity","file"],"complete actual original workflow physical record");
 need(wp&&wp.path===G.workflow_path,"whole source-owned original workflow identity");
 same(w.identity,{bytes:wp.bytes,sha256:wp.sha256},"whole actual workflow source");
 same({bytes:w.file.bytes,sha256:w.file.sha256},w.identity,"entire workflow file fact identity");
 K.physical(w.file.stat,w.identity,"whole original workflow",false);
 need((T.integer(w.file.stat.st_mode)&4095n)===BigInt(w.file.mode),"entire original workflow mode");
 const phaseReviews=[];
 for(let i=0;i<PHASES.length;i++){
  const phase=PHASES[i],row=finalRun.phases[i],isCustody=phase==="custody";
  const relative=isCustody?"custody/result.json":K.expected[phase][0],status=isCustody?"PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY":K.expected[phase][1],r=documents[phase];
  need(row.phase===phase&&row.status==="PASS"&&row.report_path===relative&&row.producer_status===status&&row.all_fixed_inputs_unchanged===true&&!K.own(row,"execution_error"),"complete original final native phase");
  same(row.complete_producer_report,K.local(relative),"all whole original stage producer reports");
  need(row.cwd===K.roots().base&&row.output_directory===K.roots().gate+"/processes/"+phase&&row.timeout_seconds===1800,"original phase path/cwd/timeout");
  const python=K.py(row.argv);
  const argv=isCustody?[python,"-I","-S","-B",K.roots().producer+"/"+G.namespace+"/stage.py","--phase","custody","--base",K.roots().base,"--upstream",K.roots().upstream,"--root",K.roots().gate]:K.phaseArgv(phase,python);
  same(row.argv,argv,"entire original actual native phase command");
  same(row.controller_environment_from_fixed_supervisor,{PATH:"/bin:/usr/bin",LANG:"C.UTF-8",LC_ALL:"C.UTF-8"},"unaltered fixed original controller environment");
  need(r&&r.runner&&r.stdout&&r.stderr,"all three selected original phase records");
  same(r.runner,row.process_receipt,"whole independent original runner and embedded phase receipt");
  same(r.runner_identity,K.local("processes/"+phase+"/runner.json"),"entire runner raw identity");
  const terminal=K.supervised(r.runner,argv,1800,{stdout:r.stdout.identity,stderr:r.stderr.identity});
  const census=K.inputMap(row.complete_fixed_inputs);
  phaseReviews.push({phase,complete_original_row_identity:K.id(row),whole_original_report:row.complete_producer_report,whole_runner:r.runner_identity,complete_terminal:terminal,complete_fixed_input_census:census});
 }
 K.status(custody,"heptatorch.public32.original-native-stage.v1","PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY");
 need(custody.phase==="custody","exact original custody stage");
 K.flags(custody,{application_executed:false,Torch_executed:false,runtime_qualified:false,full_pytorch_rewrite_complete:false,qualification:"transport-only",earlier_failure_conclusions_changed:false,all_fixed_inputs_unchanged:true});
 same(custody.supervised_processes,[],"custody snapshot stage starts no new native/application process");
 same(custody.missing_original_reports,[],"all three original attempted build reports existed");
 T.keys(custody.original_reports,NAMES,"complete three original custody report rows");
 T.keys(attemptedBuilds,NAMES,"all three selected original complete attempted build reports");
 const snapshots=NAMES.map(name=>inputSnapshotReport(name,attemptedBuilds[name],custody.original_reports[name]));
 const inputCensus=K.inputMap(custody.complete_fixed_inputs);
 return{schema:"heptatorch.main3908.original48.final-native-custody-report-review.v1",status:"PASS_COMPLETE_ORIGINAL_EIGHT_PHASES_AND_CUSTODY_METADATA_ONLY",complete_final_run:K.local("run.json"),complete_seven_phase_snapshot:image.complete_original_raw_JSON_reconstructions.registry.identity,complete_workflow_source:{path:wp.path,blob_sha:wp.blob_sha,bytes:wp.bytes,sha256:wp.sha256},complete_original_workflow_physical_record:w,complete_original_phase_reviews:phaseReviews,complete_custody_report:K.local("custody/result.json"),complete_custody_input_census:inputCensus,complete_attempted_input_snapshot_metadata:snapshots,all1071_selected_original_bytes_required_separately:true,all_custody_snapshot_bodies_received_here:false,unselected_custody_bodies_not_promoted:true,recorded_native_tools_or_processes_reexecuted:false,actual_ELF_binary_bytes_received:false,complete_native_runtime_qualification_replaced:false,original14_qualified:false,global_qualification:"HOLD"};
}
return Object.freeze({review});
}