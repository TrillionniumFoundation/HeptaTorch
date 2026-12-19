function assembleMain3777Applications(input,U){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const clone=x=>JSON.parse(JSON.stringify(x));
 const source=input.source,owner=input.Owner,gate=input.matrix_gate;
 const namespaces={original94:"tests/main3777_original94_v1",bool25:"tests/main3777_bool25_v1",saved6_22:"tests/main3777_saved6_native22_v1"};
 const files={},profiles={},history=[],additionalEdits=[];
 const oldProfiles=input.original_profiles;
 const gateContract=JSON.parse(gate.complete_current_contract);
 function normalize(e){
   const positions=e.source_offsets??e.locations?.map(x=>x.original)??[e.at];
   const targets=e.target_offsets??e.locations?.map(x=>x.current)??[e.at];
   return {before:e.before,after:e.after,count:e.count??1,source_offsets:positions,target_offsets:targets,
           original:e.original??e.before_source,current:e.current??e.after_source};
 }
 function replay(raw,rows){
   for(const e of rows){
     need(same(U.identity(raw),e.original),"complete immediate parent");
     const found=[];let at=0;while((at=raw.indexOf(e.before,at))>=0){found.push(at);at+=e.before.length;}
     need(same(found,e.source_offsets)&&found.length===e.count,"all source coordinates");
     const next=raw.split(e.before).join(e.after);
     need(same(U.identity(next),e.current)&&next.split(e.after).join(e.before)===raw,"whole forward/global inverse");
     let back=next;for(const n of e.target_offsets.slice().reverse()){need(back.slice(n,n+e.after.length)===e.after,"all target coordinates");back=back.slice(0,n)+e.before+back.slice(n+e.after.length);}
     need(back===raw,"whole coordinate inverse");raw=next;
   }return raw;
 }
 function definitions(raw){
   const ms=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],o={};
   for(let i=0;i<ms.length;i++)o[ms[i][1]]=raw.slice(ms[i].index,i+1<ms.length?ms[i+1].index:raw.length).trimEnd();
   return o;
 }
 function addRow(target,path,pin){if(target[path])need(same(target[path],pin),"one whole origin for each path "+path);else target[path]=pin;}
 for(const [index,key]of ["original94","bool25","saved6_22"].entries()){
   const old=oldProfiles[index],oldContract=JSON.parse(old.contract.raw),ns=namespaces[key];
   const current=index===0?{...input.original94.complete_files}:Object.fromEntries(Object.entries(input.runtime.complete_files).filter(([n])=>n.startsWith(key+"/")).map(([n,v])=>[n.slice(key.length+1),v]));
   current["cold_binding.py"]=input.matrix_cold.outputs[index];
   current["source_binding.py"]=input.shared.source_binding;
   current["source-binding.json"]=input.shared.source_binding_input_raw;
   current["complete-cold-reader.py"]=input.shared.complete_cold_reader;
   current["cold-reader-edits.json"]=JSON.stringify(input.shared.complete_cold_reader_ledger,null,2)+"\n";
   if(index===2)for(const [name,row]of Object.entries(input.saved6_unchanged_evidence))current[name]=row.raw;
   const extra=[];
   function editCurrent(name,label,before,after){
     const original=current[name],offsets=[];let at=0;while((at=original.indexOf(before,at))>=0){offsets.push(at);at+=before.length;}
     need(offsets.length&&before!==after,"explicit current edit "+label);
     const next=original.split(before).join(after),targets=offsets.map((n,i)=>n+i*(after.length-before.length));
     need(next.split(after).join(before)===original,"whole additional inverse");
     extra.push({key:name,label,before,after,count:offsets.length,source_offsets:offsets,target_offsets:targets,original:U.identity(original),current:U.identity(next)});
     current[name]=next;
   }
   if(index===0){
     editCurrent("archive.py","new same-workspace native gate","tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1",gate.namespace);
     editCurrent("archive.py","exact current native common","4b16e5ef375d76e185e396a30e5fd189ed63c24e7a4f117f2d58bc76b4b7c2ff",gateContract.local_inputs["common.py"].sha256);
     editCurrent("archive.py","exact current application contract","heptatorch.int64-original94-combined3439.native-contract.v1",input.shared.common[index].schema);
     editCurrent("archive.py","distinct current archive metadata","heptatorch.int64-original94-combined3439.complete-attempted-evidence-archive.v1","heptatorch.main3777.original94.complete-attempted-evidence-archive.v1");
   }
   additionalEdits.push(...extra.map(e=>({...e,profile:key})));
   current["check.py"]=input.source_check_template.replace("@@COMMON_SHA@@",U.identity(current["common.py"]).sha256);
   current["README.md"]="# "+key+" on exact current3777\n\nThis independent source preparation preserves all original case objects, complete references, tensor fields, refusal policies and resource limits. The source is "+source.sha256+"; the Owner is "+owner.sha256+".\n\nThe common matrix performs one fresh double-cold runtime build. Each application reads the same two actual images and their complete same-workspace source, process, EOF and physical-file evidence. A separately admitted actual current3777 image identity is required; both runtime image identities remain null until that evidence activates the matrix. No historical runtime image or application qualification is transferred.\n\nThe complete immutable historical source checker executes from its own independent source tree before the current full-file derivations. Historical source checks do not execute HIA, native or Torch. The current native, reference and pure replay retain their original complete processes and failure archives.\n\n"+(index===0?"Original94 retains 94 recipes plus the separate UInt64 prerequisite per image, 190 native processes total, and all 3668 original tensor-field comparisons per image. Complete historical92 reports and custody are restored; Torch is not rerun.\n":index===1?"Bool25 retains one 25-command trajectory per image. Each fresh reference process first reproduces the complete original failed first observation, then executes the corrected Bool-only byte observer and full original trajectory. The noncanonical Bool bytes remain unchanged.\n":"Saved6-22 retains all22 complete cases and all29 semantic negatives. Only original named cases13/21 use the preserved Saved6 prefix policy; the other27 retain their original atomic rollback predicates. The entire prefix-policy.py and fixture bytes remain unchanged; their SOURCE label records historical fixture origin, while the current observer and source bridge enforce actual3777.\n")+"\nPreparation state: HOLD. Python/native/Torch and the current matrix workflow have not been executed by this generator.\n";
   const derivations={},unchanged={},protectedDefs={},definitionParents={},authored={},baseRows={};
   function parentRecord(row){return{path:row.path,identity:{bytes:row.bytes,sha256:row.sha256},publication:row.head,blob:row.blob};}
   function chain(name,parent,rows){
     const normalized=rows.map(normalize);
     need(replay(parent.raw,normalized)===current[name],"complete derivation "+key+"/"+name);
     derivations[name]={parent:parentRecord(parent),edits:normalized};
     baseRows[name]=parent;
   }
   for(const [name,row]of Object.entries(old.files)){
     if(!(name in current))continue;
     if(current[name]===row.raw){unchanged[name]=parentRecord(row);baseRows[name]=row;}
   }
   for(const [name,value]of Object.entries(current)){
     if(name==="common.py"){chain(name,old.files[name],input.shared.common[index].ledger.edits);continue;}
     if(name==="cold_binding.py"){
       const b=input.shared.cold_bindings[index],m=input.matrix_cold.edits.find(x=>x.profile===index);
       let raw=b.raw,rows=[];
       for(const e of m.edits){const next=raw.replace(e.before,e.after);rows.push({before:e.before,after:e.after,at:e.at,count:1,original:U.identity(raw),current:U.identity(next)});raw=next;}
       need(raw===current[name],"matrix cold final");
       chain(name,oldProfiles[0].files["cold_binding.py"],[...b.base_ledger.edits,...b.ledger.edits,...rows]);continue;
     }
     if(name==="complete-cold-reader.py"){
       chain(name,input.original_gate_cold,input.shared.complete_cold_reader_ledger.edits);continue;
     }
     if(["check.py","README.md","source_binding.py","source-binding.json","source-contract.json","cold-reader-edits.json"].includes(name)){authored[name]=U.identity(value);continue;}
     if(unchanged[name])continue;
     if(index===0&&old.files[name]){
       chain(name,old.files[name],[...input.original94.complete_source_edits.filter(x=>x.key===name),...extra.filter(x=>x.key===name)]);continue;
     }
     if(index!==0&&old.files[name]){
       const path=key+"/"+name;
       chain(name,old.files[name],[...input.core.complete_source_edits.filter(x=>x.key===path),...input.runtime.complete_source_edits.filter(x=>x.key===path)]);continue;
     }
     authored[name]=U.identity(value);
   }

   for(const [name,parent]of Object.entries(baseRows)){
     if(!name.endsWith(".py"))continue;
     const a=definitions(parent.raw),b=definitions(current[name]);
     const preserved=Object.keys(a).filter(n=>b[n]===a[n]);
     if(preserved.length){protectedDefs[name]=preserved;definitionParents[name]=parentRecord(parent);}
   }
   const originalNamespace=old.namespace,originalContractPin=U.identity(old.contract.raw);
   const historicalInputs={};
   addRow(historicalInputs,originalNamespace+"/contract.json",originalContractPin);
   for(const [name,pin]of Object.entries(oldContract.local_inputs))addRow(historicalInputs,originalNamespace+"/"+name,pin);
   for(const field of ["original_stage_inputs","producer_inputs"])for(const [path,pin]of Object.entries(oldContract[field]))addRow(historicalInputs,path,pin);
   addRow(historicalInputs,"tools/current_runtime/current_f32_small_reduce_validation_v1/common.py",{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"});
   const loadable=index===0?["adapt.py","reference.py","cold_binding.py","qualify.py"]:["observer.py","cases.py","torch_case.py","native.py","replay.py","reference.py","qualify.py","cold_binding.py",...(index===1?["original-reference.py"]:["prefix-policy.py","fixture_lineage.py","plan.py"])];
   const provenance={schema:"heptatorch.main3777.application-source-provenance.v1",source,profile:key,
     complete_original_contract:old.contract.raw,original_publication:old.publication,
     complete_file_derivations:derivations,complete_unchanged_files:unchanged,
     complete_unchanged_definitions:protectedDefs,complete_definition_parents:definitionParents,
     complete_authored_files:authored,complete_loadable_modules:loadable,
     full_historical_source_check_preserved:true,original_case_objects_changed:false,
     original_numeric_thresholds_changed:false,old_runtime_qualification_transferred:false,
     actual_current_runtime:null,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
   current["source-provenance.json"]=JSON.stringify(provenance,null,2)+"\n";
   const local=Object.fromEntries(Object.entries(current).map(([name,raw])=>[name,U.identity(raw)]));
   const contract=clone(oldContract);
   const changes=[];
   function set(name,v){const exists=Object.hasOwn(contract,name);const before=exists?clone(contract[name]):null;contract[name]=v;changes.push({field:name,existed:exists,before,after:clone(v)});}
   set("schema",input.shared.common[index].schema);
   set("profile_name",key);set("source",source);set("source_functions",3777);
   set("namespace",ns);set("dedicated_namespace",ns);
   set("workflow_path",gate.workflow_path);set("application_workflow_path",gate.workflow_path);
   set("source_publication_commit","382b418c128f624f62e83543ebcf56ab334060cb");
   set("required_Owner",owner);
   if(index===2)set("fixture_origin_source",oldContract.source);
   set("historical_application",{publication:old.publication,namespace:originalNamespace,contract:originalContractPin,
      check:oldContract.local_inputs["check.py"],report:index===1?"source-admission.json":"report.json",
      success_status:index===0?"PASS_CURRENT_ORIGINAL94_APPLICATION_SOURCE_ONLY":index===1?"PASS_COMPLETE_BOOL_NOT25_SOURCE_ONLY":"PASS_COMPLETE_DECLARED22_APPLICATION_SOURCE_ONLY"});
   set("historical_inputs",historicalInputs);
   set("native_gate",{namespace:gate.namespace,publication_commit:null,contract:U.identity(gate.complete_current_contract),
     baseline_commit:gateContract.baseline_commit,upstream_commit:gateContract.upstream_commit,
     source,Owner_source:owner,functions:3777,units:63,cold_builds:2,compiler_linker_children:128,
     separately_recorded_fresh_linker_children:8,image_paths:["cold/a/native/heptatorch","cold/b/native/heptatorch"],
     original_limits:gateContract.limits,source_partition_limits:gateContract.source_partition_limits,
     native_tool_timeout_seconds:gateContract.native_tool_timeout_seconds,
     outer_phase_timeout_seconds:gateContract.outer_phase_timeout_seconds,
     original_toolchain_phase_timeout_seconds:gateContract.original_toolchain_phase_timeout_seconds,
     runtime_image_identity_not_prebound:true,same_workspace_only:true});
   const producer={...gateContract.repository_inputs};
   for(const [name,pin]of Object.entries(gateContract.local_inputs))addRow(producer,gate.namespace+"/"+name,pin);
   addRow(producer,gate.namespace+"/contract.json",U.identity(gate.complete_current_contract));
   for(const row of input.donor_parts)addRow(producer,row.path,{bytes:row.bytes,sha256:row.sha256});
   set("producer_inputs",producer);
   set("local_inputs",local);set("source_provenance",local["source-provenance.json"]);
   set("source_check_status","PASS_COMPLETE_CURRENT3777_APPLICATION_SOURCE_ONLY");
   set("current_source_binding",{source,Owner:owner,module:local["source_binding.py"],input:local["source-binding.json"],
       historical_HIA_executed:false,actual_source_and_physical_images_checked_later:true});
   set("application_execution_enabled",false);set("required_runtime_identity",null);
   set("current3777_actual_gate_qualification",null);
   set("historical_scope_metadata",{workflow_integration:oldContract.workflow_integration??null,
       existing_image_reuse:oldContract.existing_image_reuse??null,native_gate:oldContract.native_gate,
       shared_cold_execution:oldContract.shared_cold_execution??null,
       workflow_fresh_compiler_linker_children:oldContract.workflow_fresh_compiler_linker_children??null});
   set("workflow_integration",{status:"SOURCE_PREPARATION_ONLY_WAITING_FOR_ACTUAL_CURRENT3777_RUNTIME_QUALIFICATION",
     original_workflows_modified:false,new_gate_namespace:gate.namespace,new_workflow:gate.workflow_path,
     shared_runtime_build_children:128,separately_qualified_linker_children:8,
     actual_runtime_a:null,actual_runtime_b:null,workflow_emitted:false});
   if(Object.hasOwn(oldContract,"existing_image_reuse"))set("existing_image_reuse",{historical_failure_kept:true,
       current_same_workspace_images_only:true,historical_artifact_images_used:false,prior_complete_original_failure_reproduction_required:true});
   if(Object.hasOwn(oldContract,"workflow_fresh_compiler_linker_children"))set("workflow_fresh_compiler_linker_children",128);
   if(index===1){set("actual_success_status","PASS_ACTUAL_BOOL_NOT25_CURRENT3777_NATIVE_AND_REFERENCE");set("bounded_qualification_status","PASS_BOUNDED_BOOL_NOT25_CURRENT3777_ONLY");}
   if(index===2){set("actual_success_status","PASS_ACTUAL_DECLARED22_SAVED6_3777_NATIVE_AND_REFERENCE");set("bounded_qualification_status","PASS_BOUNDED_DECLARED22_SAVED6_3777_ONLY");}
   const restored=clone(contract);
   for(const e of changes.slice().reverse()){if(e.existed)restored[e.field]=e.before;else delete restored[e.field];}
   need(same(restored,oldContract),"complete original contract inverse "+key);
   for(const field of ["planned_population","reference","fixed_reference","supervision_seconds","source_gate_timeout_seconds","budgets","archive","original_stage_inputs"]){
     if(Object.hasOwn(oldContract,field))need(same(contract[field],oldContract[field]),"whole unchanged comparison/budget field "+key+"/"+field);
   }
   current["contract.json"]=JSON.stringify(contract,null,2)+"\n";
   for(const[name,raw]of Object.entries(current))files[ns+"/"+name]=raw;
   profiles[key]={namespace:ns,contract:U.identity(current["contract.json"]),complete_contract:contract,
      complete_contract_edits:changes,complete_original_contract:old.contract.raw,complete_file_pins:local,
      unchanged_original_function_count:Object.values(protectedDefs).reduce((n,a)=>n+a.length,0)};
   history.push({profile:key,files:Object.keys(current).length,source_edits:Object.values(derivations).reduce((n,x)=>n+x.edits.length,0),unchanged_files:Object.keys(unchanged).length,
     authored_files:Object.keys(authored).length,contract_edits:changes.length,original_complete_source_checker_preserved:true});
 }
 return {schema:"heptatorch.main3777.three-application-pending-complete-source.v1",source,Owner:owner,
   complete_files:files,complete_profiles:profiles,complete_summary:history,complete_additional_source_edits:additionalEdits,
   matrix_native_namespace:gate.namespace,workflow_path:gate.workflow_path,planned_application_native_processes:236,
   separately_planned_fresh_linker_children:8,separately_planned_runtime_build_children:128,
   current_runtime_a:null,current_runtime_b:null,workflow_emitted:false,Python_executed:false,native_executed:false,
   Torch_executed:false,qualification:"HOLD"};
}
