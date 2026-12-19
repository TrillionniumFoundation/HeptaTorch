function completeMain3884NativeContract(input,U){
 const need=(v,m)=>{if(!v)throw Error(m);},id=s=>U.identity(s),copy=x=>JSON.parse(JSON.stringify(x));
 const files=copy(input.core.files),deltas=[];
 function change(name,before,after,reason){const raw=files[name];need(raw.split(before).length===2&&raw.split(after).length===1,"single complete edit "+name+" "+reason);const at=raw.indexOf(before),next=raw.replace(before,after);need(next.replace(after,before)===raw&&next.slice(at,at+after.length)===after,"global/context inverse "+name);deltas.push({path:name,reason,before,after,at,complete_before:raw,complete_after:next,original:id(raw),current:id(next),global_inverse:true,coordinate_inverse:true});files[name]=next;}
 files["source_receipt.py"]=input.source_receipt;
 files["source-qualification.json"]=input.source_qualification;
 change("compose.py",'    verifier.before(common.ROOT, output, manifest)\n',
 `    receipt_reader = inputs.module(HERE / "source_receipt.py", "main3884_complete_actual_source_receipt",\n                                   contract["local_inputs"]["source_receipt.py"])\n    original_receipt = receipt_reader.verify(inputs, contract)\n    verifier.before(common.ROOT, output, manifest)\n    save(output / "historical-source-qualification.json", original_receipt)\n`,"full actual source receipt precedes the new supervised preparation");
 change("source.py",
 `def bind(admission, base, contract):\n    inputs = common.bind_inputs(base, contract)\n    plan = fixed_plan(inputs, contract)\n`,
 `def bind(admission, base, contract):\n    inputs = common.bind_inputs(base, contract)\n    plan = fixed_plan(inputs, contract)\n    receipt_reader = inputs.module(HERE / "source_receipt.py", "main3884_bound_actual_source_receipt",\n                                   contract["local_inputs"]["source_receipt.py"])\n    original_receipt = receipt_reader.verify(inputs, contract)\n`,"same exact historical source evidence at complete native source binding");
 change("source.py",'    prepared_dir = root / "prepared"\n',
 `    prepared_dir = root / "prepared"\n    original_receipt_raw = inputs.read(root / "historical-source-qualification.json")\n    need(decode(original_receipt_raw) == original_receipt,\n         "entire original source qualification is the same before and after preparation")\n`,"complete stored receipt equality, no source-result projection");
 change("source.py",'    proof = dict(source=common.SOURCE, Owner_source=contract["Owner_source"],\n',
 `    proof = dict(source=common.SOURCE, Owner_source=contract["Owner_source"],\n        source_preflight_actual_receipt=identity(original_receipt_raw),\n        complete_source_preflight_actual_receipt=original_receipt,\n`,"actual source provenance retained separately from new native qualification");
 change("archive.py",'                "admission/wide-source/result.json", "admission/wide-source/input-custody-before.json",\n',
 `                "admission/wide-source/result.json", "admission/wide-source/input-custody-before.json",\n                "admission/wide-source/historical-source-qualification.json",\n`,"complete source qualification included in the original bounded report transport");
 change("native_build.py",'"""Build the fixed main3777 with original native predicates and one actually qualified streamed linker."""',
 '"""Build the independent current3884 with original native predicates and the qualified streamed linker."""',"current candidate documentation without changing historical builder proof");
 files["README.md"]=input.readme;
 const C=copy(input.parent_contract),ns=input.namespace,source=input.source_namespace,oldSource=C.source_namespace;
 const path=(x)=>x.startsWith(oldSource+"/")?source+x.slice(oldSource.length):x;
 C.schema="heptatorch.main3884.step64.complete-native-build-contract.v1";
 C.qualification="SOURCE_PREFLIGHT_ADMITTED_INDEPENDENT_NATIVE_AND_APPLICATION_PENDING";
 C.namespace=ns;C.source_namespace=source;
 C.source_publication_commit=C.source_preparation_publication_commit=input.source_publication;
 C.candidate=copy(input.source_identity);C.functions=3884;
 C.total_native_defined_functions=3912;C.global_exports=3895;C.import_declarations=6040;
 C.partition_name="main-step64-3884-complete-v1";C.partition_prefix="main_step64_3884_v1";
 for(const key of ["source_plan_path","partitioner_path","affinity_builder_path","rng_path","owners_path","source_index_path","facts_path","source_preparer_path","source_preparation_lock_path","core_composition_lock_path","source_composer_path"])C[key]=path(C[key]);
 C.basis_checker_paths=Object.fromEntries(Object.entries(C.basis_checker_paths).map(([k,v])=>[k,path(v)]));
 C.source_preflight_manifest_path=input.preflight_namespace+"/input-pins.json";
 C.source_preflight_original_verifier_path=input.preflight_namespace+"/verify.py";
 C.source_parts=input.source_parts.map(({kind,...r})=>r);
 C.composition_parent=copy(input.component.parent);
 C.current_facts_raw=copy(input.source_lock.current_facts_raw);C.current_facts_canonical=copy(input.source_lock.current_facts_canonical);
 C.source_packing_limits=copy(input.source_lock.original_packing_limits);
 C.source_partition_limits=copy(input.source_lock.original_native_limits);
 C.original_global_source_prediction={threshold:32768,predicate:"external_calls < 32768",external_calls:40265,accepted:false};
 C.step_domain=copy(input.component.step_domain);
 C.source_preflight_actual_receipt=JSON.parse(input.source_qualification);
 C.source_preflight_qualification_required=true;C.native_execution_enabled=true;
 C.workflow_path=input.workflow_path;
 C.current_runtime_image=C.current_runtime_ELF=C.current_runtime_stack=C.actual_native_identity=null;
 C.compiler_executed=C.linker_executed=C.application_executed=C.Torch_executed=C.runtime_qualified=false;
 C.scope="Independent current3884 floating step-word source, exact unchanged26483-byte21-import Owner, original63-unit budgets and full actual source preflight. Reexecute complete2+14 composition, full scoped source/SSA checks and original check-only before two fresh runtime builds. The qualified streamed linker remains separate; no3870/c55d/donor runtime or numerical qualification transfers.";
 C.wide_application_entry_pending=true;
 C.step_word_application_entry_pending=true;
 C.original_48_8_cases_unchanged=true;C.original_Adam16_gate_unchanged=true;
 C.original_protocols_64_65_66_unchanged=true;C.new_protocol="HTOPT067";
 C.step_word_fixtures=copy(input.fixture_scope);
 const keep=Object.fromEntries(Object.entries(input.parent_contract.repository_inputs).filter(([p])=>
   p.startsWith("tools/current_runtime/linker_image16_object_stream_v1/")||
   p.startsWith("tools/current_runtime/linker_image16_object_stream_native_v1/")||
   p===".github/workflows/hia-linker-image16-object-stream-native.yml"||
   p.startsWith("tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/")));
 need(Object.keys(keep).length===40,"all14 exact streamed producer and26 complete historical qualification inputs");
 const repository={...keep};function pin(p,w){const value={bytes:w.bytes,sha256:w.sha256};need(!repository[p]||JSON.stringify(repository[p])===JSON.stringify(value),"exact repeated input "+p);repository[p]=value;}
 for(const [p,w]of Object.entries(input.preflight_manifest.inputs))pin(p,w);
 need(Object.keys(input.preflight_manifest.inputs).length===118,"all118 current source-preflight original inputs");
 pin(C.source_preflight_manifest_path,id(input.preflight_manifest_raw));pin(C.source_preflight_original_verifier_path,id(input.preflight_verifier));
 for(const row of C.source_preflight_actual_receipt.complete_evidence)pin(row.path,row);
 for(const row of C.source_preflight_actual_receipt.complete_original_reports)for(const piece of row.complete_parts)pin(piece.storage.path,piece.storage);
 for(const row of input.source_production)if(row.path.startsWith(source+"/"))need(JSON.stringify(repository[row.path])===JSON.stringify({bytes:row.bytes,sha256:row.sha256}),"entire current source package covered "+row.path);
 need(Object.keys(repository).length===183,"complete historical, source and actual-evidence input population");
 C.repository_inputs=Object.fromEntries(Object.entries(repository).sort(([a],[b])=>a.localeCompare(b)));
 C.local_inputs=Object.fromEntries(Object.entries(files).sort(([a],[b])=>a.localeCompare(b)).map(([n,r])=>[n,id(r)]));
 need(Object.keys(C.local_inputs).length===17,"complete seventeen local producer sources");
 need(JSON.stringify(C.limits)===JSON.stringify(input.parent_contract.limits)
   &&JSON.stringify(C.base_inputs)===JSON.stringify(input.parent_contract.base_inputs)
   &&JSON.stringify(C.source_partition_limits)===JSON.stringify(input.parent_contract.source_partition_limits)
   &&JSON.stringify(C.recorded_builder)===JSON.stringify(input.parent_contract.recorded_builder)
   &&JSON.stringify(C.qualified_streamed_linker)===JSON.stringify(input.parent_contract.qualified_streamed_linker)
   &&C.units===63&&C.cold_builds===2&&C.expected_application_compiler_linker_children===128
   &&C.current_fresh_linker_native_children===8,"all original tool, Owner, budget and separate process contracts");
 files["contract.json"]=JSON.stringify(C,null,2)+"\n";
 return {schema:"heptatorch.main3884.native-controller.complete-source-draft.v1",namespace:ns,contract:C,files,
  complete_core_derivation_identity:id(JSON.stringify(input.core,null,2)+"\n"),complete_followup_edits:deltas,
  parent_contract:copy(input.parent_contract),complete_current_contract:C,whole_contract_inverse:JSON.stringify(input.parent_contract),
  original_qualification_preserved:true,source_actual_qualification_admitted:true,
  new_native_execution:false,new_application_execution:false,native_image:null,qualification:"SOURCE_ADMITTED_NEW_NATIVE_PENDING"};
}
