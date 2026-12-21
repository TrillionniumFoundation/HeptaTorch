function deriveUnified3963CompleteInputSets(I,U,G,D) {
 const read=(raw,pin,label)=>{D.check(raw,pin,label);return JSON.parse(raw);};
 const C=read(I.source_contract_raw,I.source_contract_pin,"new source contract"),
       A=read(I.parent_contract_raw,I.parent_contract_pin,"unchanged3960 source contract"),
       P=read(I.current_plan_manifest_raw,I.current_plan_manifest_pin,"new seven-part plan descriptor"),
       AP=read(I.parent_plan_manifest_raw,I.parent_plan_manifest_pin,"original six-part ancestor plan descriptor"),
       N=read(I.native_contract_raw,I.native_contract_pin,"new native contract"),
       R=read(I.source_interface_raw,I.source_interface_pin,"Root complete v2 source interface");
 const tests=[]; const need=(ok,label)=>{D.need(ok,label);tests.push({label,passed:true});};
 const clean=p=>D.clean(p),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function inventory(label) {
  const map=new Map(),roles={};
  function add(p,why) {
   const q=clean(p);
   need(typeof q.path==="string"&&q.path.length>0&&!q.path.startsWith("/")&&!q.path.includes("\\")&&!q.path.split("/").includes(".."),label+" canonical path "+why);
   need(/^[a-f0-9]{40}$/.test(q.blob_sha)&&Number.isSafeInteger(q.bytes)&&q.bytes>=0&&/^[a-f0-9]{64}$/.test(q.sha256),label+" complete physical pin "+why);
   const previous=map.get(q.path);
   need(!previous||same(previous,q),label+" duplicate path retains every pin "+q.path);
   map.set(q.path,q);(roles[q.path]??=[]).push(why);
  }
  function result(){const files=[...map.values()].sort((a,b)=>a.path.localeCompare(b.path));return {files,count:files.length,bytes:files.reduce((s,p)=>s+p.bytes,0),roles};}
  return {add,result};
 }
 const old=inventory("original3960 SOURCE");
 old.add(I.parent_contract_pin,"original contract");old.add(C.immediate_parent_checker,"unchanged original checker");
 for(const role of ["original_builder","manifest","complete_plan_manifest","complete_original_state_functions","complete_changed_function_model","structure","SSA","typed_calls","probe_composer","probe"])old.add(A[role],role);
 for(const [key,label]of [["aggregate_parts","original18 aggregate parts"],["complete_units","original3960 complete64 units"],["parent_units","original3940 complete64 units"]])for(const pin of A[key])old.add(pin,label);
 need(AP.ordered_parts.length===6,"original complete plan has six physical parts");
 for(const pin of AP.ordered_parts)old.add({...pin,path:"tools/current_runtime/main3908_unified_f64_headroom_v1/"+pin.path},"original six plan parts");
 const ancestor=old.result(),source=inventory("current3963 SOURCE");
 source.add(I.source_contract_pin,"current contract");source.add(I.source_checker_pin,"current checker");
 for(const role of ["original_builder","manifest","source_interface","aggregate_reconstruction","complete_plan_manifest","complete_original_state_functions","complete_changed_function_model","structure","SSA","typed_calls","probe_composer","probe","tracked_cumsum_component"])source.add(C[role],role);
 need(P.complete_ordered_parts.length===7,"current exact plan has seven physical pieces");
 for(const pin of P.complete_ordered_parts)source.add(pin,"current plan part");
 for(const pin of C.complete_units)source.add(pin,"current complete64 physical units");
 for(const pin of ancestor.files)source.add(pin,"every exact input propagated from original3960 checker");
 need(C.complete_units.length===64&&A.complete_units.length===64&&A.parent_units.length===64,"all three complete64 input layers");
 need(C.parent_units.every((p,i)=>same(clean(p),clean(A.complete_units[i]))),"exact current parent equals all original3960 units");
 const current=source.result(),consumers=inventory("consumer SOURCE");
 consumers.add(I.consumer_checker_pin,"actual consumer checker");consumers.add(I.native_contract_pin,"native template");
 consumers.add(I.source_contract_pin,"source contract");consumers.add(I.source_checker_pin,"source checker interface");
 const ns="tools/current_runtime/main3908_unified_f64_cumsum_native_v1";
 need(Object.keys(N.local_inputs).length===14,"all fourteen native local roles");
 for(const[name,pin]of Object.entries(N.local_inputs))consumers.add({path:ns+"/"+name,...pin},"native local "+name);
 const consumer=consumers.result(),closure=inventory("complete checkout SOURCE closure");
 for(const p of current.files)closure.add(p,"complete current SOURCE report input");
 for(const p of consumer.files)closure.add(p,"complete consumer SOURCE report input");
 for(const p of R.complete_source_files)closure.add(p,"all Root physical source files, including unused-by-checker description files");
 closure.add(I.source_interface_pin,"Root interface itself");
 for(const[k,p]of Object.entries(N.dependencies))closure.add(p,"native fixed dependency "+k);
 for(const[k,p]of Object.entries(N.reference_inputs))closure.add(p,"native reference fixed source "+k);
 need(R.schema==="heptatorch.unified3963.complete-source-interface.v2"&&R.complete_source_files.length===79,"exact Root v2 eighty physical source file publication");
 need(!("aggregate_parts" in C)&&!("aggregate_parts" in R)&&C.aggregate_storage_mode==="complete64-unit-exact-body-reconstruction-v1","no new aggregate-parts storage alternative");
 for(const p of current.files)need(![C.complete_source_identity.blob_sha,C.complete_plan_identity.blob_sha,AP.logical_output.blob_sha].includes(p.blob_sha),"physical-only SOURCE input "+p.path);
 return {schema:"heptatorch.unified3963.complete-source-input-sets.v1",status:"SOURCE_ONLY_EXACT_DECLARED_RUNTIME_INPUTS",current_source_report:current,unchanged_parent3960_source_report:ancestor,consumer_source_report:consumer,complete_checkout_closure:closure.result(),
 report_path_conventions:{current_source:"repository-relative POSIX path keys; physical fields st_dev/st_ino/st_mode/st_size/st_mtime_ns/st_ctime_ns/st_nlink",parent_source:"repository-relative POSIX path keys, same seven fields",consumer_source:"absolute resolved paths rooted at checkout; physical device/inode/mode/size/mtime_ns/ctime_ns/links"},
 exact_role_note:"These sets describe the corresponding fixed SOURCE programs. They are not native runtime reports, compiler binaries or dynamic Torch/environment inputs. The preparation/source.json input set additionally contains its dynamic source-check/source-report.json and generated materialization facts.",
 complete_original_state_functions:C.complete_original_state_functions,original_functions_bound:35,current_contract_controls:["old-source","old-population","native-enabled","old-image","relaxed-call-limit","missing-unit","duplicate-unit","changed-reconstruction"],
 ancestor_contract_controls:["old-source","old-population","native-enabled","old-image","relaxed-call-limit","missing-unit","duplicate-unit","swapped-pieces"],
 checks:tests,actual_CPython:false,actual_native:false,actual_Torch:false,logical_aggregate_reads:0,logical_plan_reads:0};
}