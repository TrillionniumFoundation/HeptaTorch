function reviewActualSource3394(input, identity) {
 const {decoded:D, config:C, plan:P}=input, checks=[];
 const canon=v=>Array.isArray(v)?JSON.stringify(v.map(x=>JSON.parse(canon(x)))):v&&typeof v==="object"?JSON.stringify(Object.fromEntries(Object.keys(v).sort().map(k=>[k,JSON.parse(canon(v[k]))]))):JSON.stringify(v);
 const eq=(a,b)=>canon(a)===canon(b), need=(x,label)=>{if(!x)throw Error(label);checks.push(label);};
 const J=p=>JSON.parse(D[p]);
 const R=J("result.json"),L=J("literal-composition.json"),G=J("original-source-gates.json"),I=J("complete-input-identities.json"),M=J("packed62/manifest.json"),Q=J("packed62/partition.json"),B=J("independent-source-check/build.json"),O=J("original65/manifest.json");
 need(Object.keys(D).length===20,"all20 complete source proof members");
 need(R.status==="PASS_ACTUAL_PYTHON3394_COMPOSITION_AND62_UNIT_SOURCE_PARTITION","actual production source gate passed");
 need(R.source_functions===3394&&eq(R.source,C.candidate)&&eq(R.source,P.source)&&eq(R.parent,C.parent),"exact3394 source and3393 parent");
 need(R.complete_fixed_inputs===25&&R.all_complete_inputs_unchanged===true&&R.original_Python_executed===true&&R.all3394_original_block_SSA_and_call_gates_executed===true,"all25 pinned inputs and original Python gates");
 need(R.original_object_limit===64&&R.total_native_defined_functions===3422&&R.global_exports===3405,"unchanged64-object cap and complete function/export counts");
 for(const k of ["compiler_executed","linker_executed","native_executed","Torch_executed","native_or_numerical_qualification","full_pytorch_rewrite_complete"])need(R[k]===false,"source-only scope "+k);
 need(R.public_qualification==="HOLD","original public HOLD retained");
 need(eq(R.complete_actual_composition,L)&&eq(R.complete_original_source_gates,G)&&eq(R.actual62_partition.complete_original_report,Q)&&eq(R.independent_source_check.complete_original_report,B),"whole standalone reports equal nested actual reports");
 need(eq(L.candidate,C.candidate)&&eq(L.parent,C.parent)&&L.functions===3394&&L.unchanged_original_bodies===3391&&L.all_inputs_unchanged===true&&L.all_original_function_order_and_ABIs_unchanged===true&&L.whole_global_and_coordinate_inverses===true,"complete literal composition and independent unchanged bodies");
 need(G.functions===3394&&G.unchanged_original_bodies===3391&&G.all_original_ABIs_unchanged===true&&G.all_original_function_order_unchanged===true&&G.all_original_block_and_SSA_checks===true&&G.complete_internal_call_arity_and_DAG===true,"all original function ABI/order/block/SSA/call gates");
 need(eq([...G.changed].sort(),[...C.changed_functions].sort())&&eq(G.added,C.added_functions),"exact2 changed and1 added function roster");
 need(eq(G.exact_call_bridge,C.exact_call_bridge)&&eq(G.complete_protected_functions,C.protected_functions),"complete original ABI bridge and all protected functions");
 need(G.maximum_highest_ssa_slot===1504&&G.ssa_slot_limit===2047,"unchanged SSA budget");
 const pins=[...C.parent_parts,...C.candidate_parts,...C.new_component_files,...C.existing_inputs];
 need(pins.length===25&&new Set(pins.map(x=>x.path)).size===25&&eq(Object.keys(I).sort(),pins.map(x=>x.path).sort()),"exact complete fixed input path set");
 const inputPins=[];for(const p of pins){const a=I[p.path];need(eq(a.identity,{bytes:p.bytes,sha256:p.sha256})&&Number(a.physical.st_size)===p.bytes&&Number(a.physical.st_nlink)===1&&(Number(a.physical.st_mode)&61440)===32768,"whole fixed input "+p.path);inputPins.push({path:p.path,identity:a.identity});}
 need(eq(M,P.manifest)&&D["packed62/manifest.json"]===P.manifest_raw&&eq(identity(D["packed62/manifest.json"]),P.manifest_identity)&&eq(R.actual62_partition.manifest,P.manifest_identity),"whole62-unit manifest equals independently frozen plan");
 need(M.units.length===62&&R.actual62_partition.complete_units.length===62&&P.unit_roster.length===62,"exact62 complete units");
 const units=[];for(let i=0;i<62;i++){const p=P.unit_roster[i],m=M.units[i],a=R.actual62_partition.complete_units[i];need(m.name===p.name&&m.path===p.path&&m.sha256===p.source.sha256&&eq(a,{name:p.name,source:p.source,functions:p.functions,signatures:p.signatures}),"complete unit identity and ABI count "+p.name);units.push({name:p.name,source:p.source,functions:p.functions,signatures:p.signatures});}
 need(units.reduce((n,x)=>n+x.functions,0)===3422,"complete3422 native definitions");
 for(const x of [Q,B])need(x.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&x.functions===3394&&x.complete_core_bodies_matched===3394&&x.units_planned===62&&x.global_exports===3405&&x.blocks===37102&&x.instructions===156894&&x.source_sha256===C.candidate.sha256&&x.manifest_sha256===P.manifest_identity.sha256&&eq(x.module_dependencies,P.module_dependencies),"whole source field agreement");
 need(eq(B.limits,P.unchanged_original_builder_limits)&&eq(B.limits,C.original_limits)&&B.all_inputs_unchanged===true&&B.profile===C.profile&&B.processes.length===0&&B.units.length===0&&B.runtime_qualified===false&&B.result_executable_executed===false,"unchanged independent builder limits and no native execution");
 need(Q.compiler_executed===false&&Q.runtime_executed===false&&Q.original_unit_pins_reproduced===false,"partition source-only metadata retained");
 need(O.units.length===65&&R.original65_refusal.complete_emitted_units.length===65&&R.original65_refusal.expected_error==="ValueError: invalid unit count"&&R.original65_refusal.original_object_limit===64,"original65 refusal remains required");
 for(let i=0;i<65;i++){const a=O.units[i],b=R.original65_refusal.complete_emitted_units[i];need(a.name===b.name&&a.sha256===b.identity.sha256,"original65 emitted whole unit "+i);}
 const processes=[];
 for(const [name,nested,exit,script] of [
  ["compose",R.production_composer_process,0,"rankn_f32_leaf_fill_v1/compose.py"],
  ["original65",R.original65_refusal.process,1,"rankn_f32_leaf_fill_partition3394_v1/original_partition_portable.py"],
  ["packed62",R.actual62_partition.process,0,"rankn_f32_leaf_fill_partition3394_v1/partition_portable.py"],
  ["independent-source-check",R.independent_source_check.process,0,"rankn_f32_leaf_fill_partition3394_v1/build_portable.py"]]){
  const a=J("process-"+name+"/process.json"),out=D["process-"+name+"/stdout.bin"],err=D["process-"+name+"/stderr.bin"];
  need(eq(a,nested)&&a.started===true&&a.exit_code===exit&&a.timed_out===false&&a.stdout_EOF===true&&a.stderr_EOF===true&&a.timeout_seconds===600,"complete original child receipt "+name);
  need(eq(identity(out),a.complete_stdout)&&eq(identity(err),a.complete_stderr),"complete stdout/stderr byte identities "+name);
  need(eq(a.argv.slice(0,4),["/usr/bin/python3.12","-I","-S","-B"])&&a.argv[4].endsWith("/tools/current_runtime/"+script)&&a.cwd.endsWith("/process-"+name),"fixed Python isolation and whole intended child "+name);
  need(name==="original65"?out===""&&err.endsWith("ValueError: invalid unit count\n"):err==="","actual expected child outcome "+name);
  processes.push({name,receipt:a});
 }
 need(eq(R.original_whole_grouping_inverse.original,{bytes:6372,sha256:"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"})&&eq(R.original_whole_grouping_inverse.current,{bytes:7662,sha256:"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"})&&R.original_whole_grouping_inverse.one_grouping_block_changed===true&&R.original_whole_grouping_inverse.whole_global_and_coordinate_forwards===true&&R.original_whole_grouping_inverse.whole_global_and_coordinate_inverses===true,"complete original grouping forward and both inverses");
 return {schema:"heptatorch.current3394.actual-source.root-complete-review.v1",status:"PASS_ACTUAL_PYTHON3394_SOURCE_AND62_UNIT_PARTITION",source:R.source,parent:R.parent,actual_proof_members:Object.entries(D).map(([path,raw])=>({path,...identity(raw)})),checks,complete_fixed_input_pins:inputPins,complete_unit_comparison:units,complete_original_child_receipts:processes,functions:3394,native_definitions:3422,exports:3405,blocks:37102,instructions:156894,original65_expected_refusal:true,actual_Python_executed:true,compiler_executed:false,linker_executed:false,target_application_executed:false,Torch_executed:false,artifact_zip_downloaded:false,qualification:"HOLD",full_pytorch_rewrite_complete:false};
}