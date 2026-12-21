function reviewUnified3963ConsumerSources(I,U,G) {
 const checks=[],id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),simple=p=>({bytes:p.bytes,sha256:p.sha256});
 const need=(v,label)=>{if(!v)throw Error(label);checks.push({label,passed:true});};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pin=(raw,p,label)=>{const q=id(raw);for(const k of ["blob_sha","bytes","sha256"])if(k in p)need(q[k]===p[k],label+"/"+k);return q;};
 function inverse(row,label){
  pin(row.complete_before,row.before,label+"/whole-before");pin(row.complete_after,row.after,label+"/whole-after");
  let current=row.complete_before;
  for(const[eidx,e]of row.edits.entries()){
   pin(current,e.complete_before,label+"/edit"+eidx+"/before");
   need(Number.isSafeInteger(e.offset)&&e.offset>=0&&current.slice(e.offset,e.offset+e.before.length)===e.before,label+"/edit"+eidx+"/literal");
   current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
   pin(current,e.complete_after,label+"/edit"+eidx+"/after");
  }
  need(current===row.complete_after,label+"/entire-forward");
  for(const[eidx,e]of [...row.edits].reverse().entries()){
   need(current.slice(e.offset,e.offset+e.after.length)===e.after,label+"/reverse"+eidx+"/literal");
   current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
   pin(current,e.complete_before,label+"/reverse"+eidx+"/identity");
  }
  need(current===row.complete_before&&row.whole_inverse===true,label+"/entire-inverse");
 }
 const SC=JSON.parse(I.source_contract.complete_after),N=JSON.parse(I.native_contract.complete_after),A=JSON.parse(I.source_contract.complete_before),oldN=JSON.parse(I.native_contract.complete_before);
 inverse(I.source_contract,"SOURCE contract");
 inverse(I.source_checker.base_derivation,"SOURCE checker prior complete derivation");
 inverse(I.source_checker.unit_derivation,"SOURCE checker strict-unit successor");
 need(I.source_checker.base_derivation.complete_after===I.source_checker.unit_derivation.complete_before,"whole SOURCE two-stage derivation join");
 inverse(I.native_contract,"native contract");inverse(I.consumer_checker,"consumer checker");
 inverse(I.typed_calls,"new typed-call whole population successor");
 need(I.typed_calls.complete_before===I.original_typed_calls,"whole original typed-call helper retained");
 pin(I.typed_calls.complete_after,SC.typed_calls,"exact current typed-call helper in contract");
 const parseCount=raw=>{const matches=[...raw.matchAll(/need\(len\(done\) == ([0-9]+), "all([0-9]+)\+18\+10 complete scoped functions"\)/g)];need(matches.length===1,"one exact actual source scoped-call census");return{total:Number(matches[0][1]),core:Number(matches[0][2])};};
 const oldCount=parseCount(I.typed_calls.complete_before),newCount=parseCount(I.typed_calls.complete_after);
 need(oldCount.total===3988&&oldCount.core===3960&&newCount.total===3991&&newCount.core===3963,"actual helper final predicates match their two whole graphs");
 const predicateModels=[];for(const [label,total,value,wanted] of [["original3988",oldCount.total,3988,true],["old-rejects-new3991",oldCount.total,3991,false],["new3991",newCount.total,3991,true],["new-rejects-old3988",newCount.total,3988,false],["new-missing-function",newCount.total,3990,false],["new-extra-function",newCount.total,3992,false]]){
  const actual=value===total;need(actual===wanted,"NON_NATIVE source predicate "+label);predicateModels.push({label,source_population:total,graph_population:value,expected:wanted,actual,classification:"NON_NATIVE_SOURCE_PREDICATE_MODEL_NO_PYTHON"});
 }
 const source=I.source_checker.unit_derivation.complete_after,consumer=I.consumer_checker.complete_after;
 const programs={};for(const row of I.native_programs.programs){inverse(row,"native/"+row.path);programs[row.path.split("/").at(-1)]=row.complete_after;}
 need(I.native_programs.programs.length===14,"all14 native complete before/after rows");
 for(const row of I.native_delta.programs){inverse(row,"native strict-unit/"+row.path);const name=row.path.split("/").at(-1);need(programs[name]===row.complete_before,"exact native delta before "+name);programs[name]=row.complete_after;}
 need(I.native_delta.programs.length===2,"only prepare and build need storage-specific successor");
 const roles=Object.keys(N.local_inputs),ns="tools/current_runtime/main3908_unified_f64_cumsum_native_v1";
 for(const name of roles){pin(programs[name],N.local_inputs[name],"final native local "+name);need(I.whole_published_programs[ns+"/"+name]===programs[name],"complete remote final native source "+name);}
 for(const name of ["portable.py","probe.hepta","public.py","cases.json"]){
  const before=I.native_programs.programs.find(p=>p.path.endsWith("/"+name)).complete_before;
  need(programs[name]===before,"entire original no-change native role "+name);
 }
 need(roles.length===14&&roles.filter(n=>n.endsWith(".py")).length===12,"all original14/12 consumer roles");
 for(const key of ["regression_population","tools","original_source_object_stack_limits","native_address_limit","explicit_existing_image16_profile","dependencies","probe","owners_probe"])
  need(equal(N[key],oldN[key]),"complete original native obligation "+key);
 need(equal(N.regression_population,{state_copy_cases:50,successful_shared_cases:36,native_protocol_refusals:14,AD_lifetime_cases:5,native_cases_per_cold_image:55,cold_images:2,pinned_reference_cases:41,complete_cross_execution_comparisons:82,owned_entry_processes:17,owned_entry_seed_sessions:2,application_sessions:110,independent_outer_supervised_phases:5,cold_build_processes:130,additional_joint_preparation_processes:2}),"all55x2/41/82/17/2/130/2 exact native populations");
 need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"actual native activation absent");
 need(SC.native_execution_enabled===false&&SC.native_image===null&&equal(SC.limits,A.limits),"all inherited source/stack/compiler hard limits");
 need(SC.source.bytes===13100707&&SC.source.sha256==="7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008","exact corrected3963 complete source");
 need(equal(SC.complete_counts,{core_functions:3963,native_definitions:3991,global_exports:3974,all_calls:44529,external_calls:31933,objects:64,changed_units:4,whole_unchanged_units:60}),"complete main graph census");
 need(equal(SC.qualification_only_counts,{core_functions:3963,native_definitions:3992,global_exports:3975,all_calls:44537,external_calls:31940,objects:64}),"complete separate Owner/probe census");
 need(SC.limits.strict_external_calls===32768&&31940<32768&&SC.limits.stack_path_bytes===8384512&&SC.limits.stack_bytes===8388608&&SC.limits.stack_reserve_bytes===4096,"unchanged strict call and stack bounds");
 pin(source,N.source_checker,"native binds exact whole SOURCE checker");pin(I.source_contract.complete_after,N.source_contract,"native binds entire SOURCE contract");
 need(SC.aggregate_storage_mode==="complete64-unit-exact-body-reconstruction-v1"&&!("aggregate_parts" in SC)&&!("aggregate_storage_manifest" in SC),"one strict unit-source representation");
 need(equal(SC.complete_aggregate_reconstruction_descriptor,I.reconstruction),"entire immutable Root reconstruction descriptor");
 need(equal(SC.complete_units.map(p=>({name:p.name,path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),I.reconstruction.complete_units.map(p=>({name:p.name,path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}))),"all64 physical pins match whole Root descriptor");
 need(SC.complete_units.length===64&&new Set(SC.complete_units.map(p=>p.path)).size===64,"unique exact64 physical input paths");
 for(const [token,label] of [
  ['aggregate, reconstruction = reconstruct_current_aggregate(C,plan,builder,bind)','actual whole unit reconstruction call'],
  ['runtime, units, summary = builder.check_sources(manifest,source_root,virtual_bind)','original full-body ABI provider and DAG gate'],
  ['original.run(directory)','actual unchanged original3960 checker is executed'],
  ['"complete_parent3960_source"] = execute_original_parent_source(','entire ancestor report and inputs propagated'],
  ['component_inverse(','complete48 component literal inverses'],
  ['typed_calls.scoped_calls(modules)','all typed call interfaces'],
  ['structural.check_function(name, body)','every full function structural checker'],
  ['highest = slots.highest_slot(body)','every function SSA slot gate'],
  ['Q.check_global(builder,variant,adapter,packing,32768)','complete separate Owner/probe graph with original cap'],
  ['validate_two_layer_source_report(report,C)','own report re-admitted before writing']
 ])need(source.includes(token),label);
 need(!source.includes('C["aggregate_parts"]')&&!programs["prepare.py"].includes('source["aggregate_parts"]'),"new source and preparation never take legacy aggregate-parts path");
 const sourceRun=source.slice(source.indexOf("\ndef run(output):"));
 need(sourceRun.indexOf("component_inverse(")<sourceRun.indexOf("execute_original_parent_source("),"complete immediate inverse before original ancestor execution");
 need(source.includes('("changed-reconstruction",lambda c:c["aggregate_reconstruction"].update(sha256="0"*64))')&&!source.includes('("swapped-pieces",lambda c:c["aggregate_parts"].reverse())'),"new eighth descriptor control cannot access removed field");
 need(I.original_parent_checker.includes('("swapped-pieces",lambda c:c["aggregate_parts"].reverse())'),"original parent eighth control completely retained");
 need(source.includes('value["original_functions_bound"] == 35')&&source.includes('original_functions_bound=len(original_functions["functions"])'),"all35 complete original state functions keep actual count and parent predicate");
 const build=programs["build.py"],prepare=programs["prepare.py"],gate=programs["native_gate.py"];
 need(build.includes('"duplicate-unit","changed-reconstruction"]')&&!build.includes('"duplicate-unit","swapped-pieces"]'),"native exact current descriptor names match producer");
 need(prepare.includes("checker.validate_two_layer_source_report(report,source)")&&build.includes("source_checker.validate_two_layer_source_report(value,source_contract)"),"both preparation and prior/fresh build admit full nested source reports");
 need(prepare.includes("checker.reconstruct_current_aggregate(source,plan,B,source_bind)")&&prepare.includes('reconstruction == report["complete_current_source_reconstruction"]'),"materialized source uses same entire strict reconstruction");
 need(build.includes('current["complete_parent3960_source"]["complete_report_identity"]')&&build.includes('prepared["both_source_inverse_layers_completed"] is True'),"actual preparation consumes complete parent report identity");
 need(build.includes('for field in ("complete_inputs","complete_inputs_after"):')&&build.includes('{k:v["identity"] for k,v in a[field].items()}'),"independent ancestor SOURCE executions compare every identity without pretending equal inode states");
 need(build.includes('relocations == 31940 < 32768')&&build.includes('== 31933 < 32768'),"both actual ELF populations retain strict cap");
 need(build.includes('b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"')&&build.includes('len(objects) == 64'),"original 63 cold plus one joint Owner probe and actual HIASTKR1 entry");
 need(build.includes('runtime_report["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"')&&build.includes('len(runtime_report["processes"]) == 6'),"independent original image16 runtime-linker lineage");
 need(gate.includes('1800, build / "result.json"')&&gate.includes('600, out / side / "report.json"')&&gate.includes('if channel == "stderr":')&&gate.includes('raw == b""'),"original supervised phase deadlines and strict stderr");
 need(consumer.includes('len(rows) == 12')&&consumer.includes('len(controls) == 12 and len(rejected) == 5')&&consumer.includes('"prior3960-source-schema"'),"all12 source imports/12 predicate controls plus5 early refusals");
 need(consumer.includes('"state_copy_join.py","elf.py")')&&consumer.includes('COMMON["sha256"].encode() in raw_sources[name]'),"ELF and every original importer use exact same common");
 const functions=raw=>{const out={};const lines=raw.split(/(?<=\n)/);let at=0;for(let i=0;i<lines.length;i++){const m=/^def ([A-Za-z_]\w*)\(/.exec(lines[i]);if(!m){at+=lines[i].length;continue;}let j=i+1;while(j<lines.length&&(!lines[j].trim()||/^[ \t]/.test(lines[j])))j++;out[m[1]]=lines.slice(i,j).join("");at+=lines[i].length;}return out;};
 const unchanged=[];
 for(const [file,names]of [["run.py",["mutate","ordinary","ad_case"]],["state_copy_reference.py",["snapshot","main"]],["state_copy_join.py",["join"]]]){
  const row=I.native_programs.programs.find(r=>r.path.endsWith("/"+file)),before=functions(row.complete_before),after=functions(programs[file]);
  for(const name of names){need(typeof before[name]==="string"&&before[name]===after[name],"entire original numerical/Owner/reference function unchanged "+file+"/"+name);unchanged.push({file,name,identity:id(after[name])});}
 }
 const joinRow=I.native_programs.programs.find(r=>r.path.endsWith("/state_copy_join.py")),joinBefore=functions(joinRow.complete_before).main,joinAfter=functions(programs["state_copy_join.py"]).main;
 const oldReferencePath="tools/current_runtime/main3908_unified_training_native_v1/state_copy_reference.py",newReferencePath="tools/current_runtime/main3908_unified_f64_cumsum_native_v1/state_copy_reference.py";
 need(joinBefore.split(oldReferencePath).length===2&&joinAfter.split(newReferencePath).length===2&&joinBefore.replace(oldReferencePath,newReferencePath)===joinAfter,"entire reference supervisor main differs only in its exact fixed reference path");
 need(I.input_sets.current_source_report.count===247&&I.input_sets.unchanged_parent3960_source_report.count===164&&I.input_sets.consumer_source_report.count===18&&I.input_sets.complete_checkout_closure.count===280,"exact derived declared runtime input-set populations");
 for(const key of ["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"]){
  const rows=I.input_sets[key].files;need(rows.length===I.input_sets[key].count&&new Set(rows.map(p=>p.path)).size===rows.length,"whole unique input set "+key);
  need(rows.reduce((n,p)=>n+p.bytes,0)===I.input_sets[key].bytes,"whole declared bytes "+key);
 }
 const nativeByPath=Object.fromEntries(I.input_sets.consumer_source_report.files.map(p=>[p.path,p]));
 for(const[name,p]of Object.entries(N.local_inputs))need(equal(simple(nativeByPath[ns+"/"+name]),simple(p)),"complete input-set role "+name);
 need(equal(simple(I.interface.complete_contracts.source),simple(id(I.source_contract.complete_after)))&&equal(simple(I.interface.complete_contracts.native),simple(id(I.native_contract.complete_after))),"whole public interface contracts");
 need(equal(simple(I.interface.complete_checkers.source),simple(id(source)))&&equal(simple(I.interface.complete_checkers.consumer),simple(id(consumer))),"whole public interface checker pins");
 need(I.interface.reports.source.schema==="heptatorch.unified3963.actual-python-source.v1"&&I.interface.reports.ancestor3960.schema==="heptatorch.unified3960.actual-python-source.v1"&&I.interface.reports.consumer.schema==="heptatorch.unified3963.actual-consumer-source.v1","actual producer and public report schema map");
 need(I.interface.actual_native===false&&I.interface.actual_CPython===false&&I.interface.native_execution_enabled===false&&I.interface.native_image===null,"SOURCE interface grants no actual qualification");
 return {schema:"heptatorch.unified3963.consumer-source-author-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_CONSUMER_REVIEW_ONLY",checks,check_count:checks.length,typed_call_population_models:predicateModels,unchanged_complete_numerical_functions:unchanged,complete_original_regression_population:N.regression_population,complete_source_limits:SC.limits,main_counts:SC.complete_counts,probe_counts:SC.qualification_only_counts,original_source_controls_retained_in_ancestor:true,current_storage_control_explicitly_renamed:true,actual_CPython:false,actual_native:false,actual_Torch:false,actual_source_qualification:null,scope:"Complete deterministic source derivations, consumer interfaces, exact declared input sets and unchanged original numerical functions. No Python/native/Torch or whole64 graph replay."};
}