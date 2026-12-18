function buildLegacy3434SourceGate(oldPacket, prepared, index, sourcePublication, programs, identity, H) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("legacy3434 source gate: "+m);},clone=x=>JSON.parse(JSON.stringify(x)),pretty=x=>JSON.stringify(x,null,2)+"\n",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(/^[0-9a-f]{40}$/.test(sourcePublication),"fixed real3434 source publication");
 const oldNS=oldPacket.complete_source_config.namespace,ns="tools/current_runtime/legacy_f32_leaf202_partition3434_v1";
 const oldWF=".github/workflows/hia-rankn-f32-dag-source3424-single-owner.yml",wfPath=".github/workflows/hia-legacy-f32-leaf202-source3434.yml";
 const sourceDir="reports/legacy_f32_leaf202_3434_v1/source-v1",parentDir="reports/rankn_f32_dag3424_v1/source-single-owner-v1";
 const old=Object.fromEntries(oldPacket.complete_files.map(x=>[x.path,x.content])),files={},transactions=[];
 const oldInputs=JSON.parse(old["reports/rankn_f32_dag3424_v1/source-gate-single-owner-v1/replay-inputs.json"]);
 const cfg=clone(oldPacket.complete_source_config),plan=prepared.plan,graft=prepared.graft;
 need(eq(plan.source,index.source)&&eq(graft.parent,index.parent)&&eq(graft.candidate,index.source)&&graft.functions===3434,"whole source plan and graft identities");
 need(eq(identity(prepared.plan_raw),prepared.report.complete_plan)&&pretty(plan)===prepared.plan_raw&&pretty(graft)===prepared.graft_raw,"full plan and graft original bytes");
 const preserve=["partition_portable.py","build_portable.py","original_partition_portable.py","partition-derivation.json"];
 for(const name of preserve)files[ns+"/"+name]=old[oldNS+"/"+name];
 files[ns+"/source-graft.json"]=prepared.graft_raw;files[ns+"/complete-plan.json"]=prepared.plan_raw;files[ns+"/plan.js"]=prepared.planner_derivation.current;
 const fixed={graft:identity(prepared.graft_raw),builder:identity(files[ns+"/build_portable.py"]),parent:clone(index.parent),candidate:clone(index.source)};
 const composer=new Function(programs.composer+"\nreturn deriveLegacy3434Composer;")()(old[oldNS+"/compose.py"],fixed,identity,H);
 files[ns+"/compose.py"]=composer.current;transactions.push(composer);
 cfg.namespace=ns;cfg.component=ns;cfg.parent=clone(index.parent);cfg.candidate=clone(index.source);
 cfg.parent_parts=clone(oldPacket.complete_source_config.candidate_parts);
 cfg.candidate_parts=index.parts.map((r,i)=>({path:sourceDir+"/aggregate.part-"+i+".hepta",bytes:r.bytes,sha256:r.sha256}));
 cfg.new_component_files=oldPacket.complete_source_config.new_component_files.map(row=>{
  const name=row.path.slice(oldNS.length+1),path=ns+"/"+name;
  need(typeof files[path]==="string","complete new source production role "+name);
  return{path,...identity(files[path])};
 });
 cfg.existing_inputs=clone(oldPacket.complete_source_config.existing_inputs);
 const metadata=[
  ["source-parts.json",{bytes:2415,sha256:"b92803004e2f6c652584a658de80af3df4871b6dec8ef78c6579a121cd8b440f"}],
  ["complete-composition.json",{bytes:116710,sha256:"dede7a63392367d8cac3d6a4a0d416566e29964e9e4a11b197f80f6d9b424fd4"}],
  ["candidate-package.json",{bytes:2519202,sha256:"c1a1ea449ff972419420ee5c0bdbef21c2c47b925593f3e80aad9a9e4ee87510"}]
 ];
 for(const[name,pin]of metadata)cfg.existing_inputs.push({path:sourceDir+"/"+name,...pin});
 cfg.candidate_index_path=sourceDir+"/source-parts.json";cfg.candidate_composition_path=sourceDir+"/complete-composition.json";cfg.candidate_package_path=sourceDir+"/candidate-package.json";
 cfg.original_old_units=plan.original_contiguous_grouping.units;cfg.expected_new_units=plan.units_planned;
 cfg.prefix=plan.prefix;cfg.profile=plan.manifest.name;cfg.changed_functions=clone(graft.changed);cfg.added_functions=clone(graft.added);
 cfg.inherited_strict_affected=clone(oldPacket.complete_source_config.strict_affected);cfg.inherited_strict_functions=Object.keys(cfg.inherited_strict_affected);
 cfg.strict_affected=clone(programs.typed_report);cfg.required_original_offsets=clone(prepared.required_original_offsets);
 cfg.expected_global_exports=plan.global_exports;cfg.expected_total_native_definitions=plan.total_native_defined_functions;
 cfg.fixed_input_count=cfg.parent_parts.length+cfg.candidate_parts.length+cfg.new_component_files.length+cfg.existing_inputs.length;
 cfg.expected_whole_body_transactions=graft.complete_edits.map((e,i)=>({ordinal:i,kind:e.kind,name:e.name??null,offset:e.offset,complete_before:identity(e.before),complete_after:identity(e.after),original:e.original,derived:e.derived,whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true}));
 need(cfg.fixed_input_count===24&&Object.keys(cfg.inherited_strict_affected).length===35&&Object.keys(cfg.strict_affected).length===11,"preserve all old35 gates and add all11 new functions with24 full inputs");
 for(const n of [...graft.added,...graft.changed])need(eq(prepared.required_compiled_functions[n].function,{bytes:cfg.strict_affected[n].bytes,sha256:cfg.strict_affected[n].sha256}),"whole typed source and compiler coverage "+n);
 const checker=new Function(programs.checker+"\nreturn deriveLegacy3434Checker;")()(old[oldNS+"/check.py"],oldPacket.complete_source_config,cfg,programs.custody,identity,H);
 files[ns+"/check.py"]=checker.checker.current;transactions.push(checker.checker);
 const wf=clone(JSON.parse(old[oldWF]));
 function map(value){
  if(typeof value==="string")return value.replaceAll(oldNS,ns).replaceAll(oldWF,wfPath).replaceAll(parentDir,sourceDir).replaceAll("hia-current3424-single-owner-python-source","hia-legacy-f32-leaf2023434-python-source").replaceAll("CURRENT3424","LEGACY3434").replaceAll("complete3424","complete3434").replaceAll("exact3424","exact3434");
  if(Array.isArray(value))return value.map(map);
  if(value&&typeof value==="object")return Object.fromEntries(Object.entries(value).map(([k,v])=>[k,map(v)]));
  return value;
 }
 const workflow=map(wf),steps=workflow.jobs.source.steps;
 workflow.name="Validate complete legacy F32 leaf2023434 composition and original-budget native partition";
 workflow.on.push.paths=[wfPath,ns+"/**",sourceDir+"/**"];
 steps[0].with["sparse-checkout"]=[ns,parentDir,sourceDir,...oldPacket.complete_source_config.existing_inputs.map(r=>r.path)].join("\n");
 const oldCheckPin=JSON.stringify(identity(old[oldNS+"/check.py"])),newCheckPin=JSON.stringify(identity(files[ns+"/check.py"]));
 need(steps[1].run.split(oldCheckPin).length===2,"one whole checker workflow pin");
 steps[1].run=steps[1].run.replace(oldCheckPin,newCheckPin);
 steps[2].name="Execute complete3434 composition original"+cfg.original_old_units+" refusal and complete"+cfg.expected_new_units+" partition";
 files[wfPath]=pretty(workflow);
 files[ns+"/README.md"]="# Exact3434 legacy F32 leaf202 source and partition gate\n\nThis isolated gate reconstructs the complete 11,274,792-byte source 28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718 from the exact a0eb 3,424-function parent. One complete query lookup is replaced, ten complete named functions are appended, and all 3,423 other bodies, every original ABI and complete declaration order are verified. Both complete-source inverses are required.\n\nAll 35 original DAG typed/CFG/SSA/effect checks remain under their original helper. A separate strict helper checks the ten new functions and changed lookup, including exact mutable buffer length, checked right shift and distinct mutable call operands. The complete fixed source index, original composition report and candidate definition package are bound, and all 371 original dependency bodies are checked against the complete parent. The nine guard call closures are read only; the final wrapper retains the original audit and is explicitly not declared read only.\n\nThe original strict parser, block and SSA slot limits, complete call graph, separate rng03/owners modules and original partition budgets remain unchanged. Original contiguous grouping emits "+cfg.original_old_units+" units and must still refuse at the 64-object limit. The original dependency-constrained packing emits "+cfg.expected_new_units+" complete units under the same thresholds. Every unit and import/export ABI is checked. The full original compiler/native and PyTorch qualifications remain separate. SOURCE/HOLD until actual Python and native reports are received.\n";
 const wfTx=H.transaction(old[oldWF]);wfTx.wholeAfter(files[wfPath],"isolated complete3434 source pins and original5 source workflow stages");
 const fileDerivations=[];
 for(const[path,raw]of Object.entries(files)){
  const originalPath=path===wfPath?oldWF:path.replace(ns,oldNS);
  if(Object.hasOwn(old,originalPath)){
   if(path.endsWith("/complete-plan.json") || path.endsWith("/source-graft.json")){
    fileDerivations.push({file:path,original_path:originalPath,original:identity(old[originalPath]),current:identity(raw),
     derivation_kind:"complete-new-input-regeneration",complete_output_available_in_files:true,
     full_source_graft_inverse_required:true,complete_original_planner_algorithm_preserved:true});
   }else{
    const tx=H.transaction(old[originalPath]);tx.wholeAfter(raw,"complete new source file with all recorded original bytes");
    fileDerivations.push({...tx.finish(path),original_path:originalPath});
   }
  }
 }
 need(Object.keys(files).length===11&&steps.length===5&&workflow.jobs.source["timeout-minutes"]===45,"unchanged complete source workflow population and budget");
 return{schema:"heptatorch.legacy3434.complete-source-gate-candidate.v1",status:"SOURCE_READY_ACTUAL_PYTHON_AND_NATIVE_PENDING",namespace:ns,workflow_path:wfPath,source_publication_commit:sourcePublication,config:cfg,files,
  complete_composer_derivation:composer,complete_checker_derivation:checker.checker,complete_typed_derivation:checker.typed,
  complete_file_derivations:fileDerivations,complete_workflow_derivation:wfTx.finish(wfPath),required_compiled_functions:clone(prepared.required_compiled_functions),
  original_source_inputs:clone(oldInputs.complete_original_inputs),source:index.source,functions:3434,units:cfg.expected_new_units,
  Python_executed:false,HIA_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}