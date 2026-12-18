function compareFrozenReports(N,T,C,P,bind){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 need(C.status==="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY"&&C.all_inputs_unchanged&&C.entire_before_after_custody_equal&&same(C.actual_native_reference,bind.reference),"complete actual reference custody");
 need(T.status==="PASS"&&T.cases===16&&T.failed.length===0&&T.actual_PyTorch_reference_executed,"actual complete reference");
 need(T.original_eleven_observe_unchanged&&T.original_tensor_observer_thirteen_fields_unchanged&&T.actual_dtype_observed&&!T.original_observe_unchanged,"unaltered original eleven and actual dtype observer");
 need(T.cpu_capability==="AVX2"&&T.threads===1&&same(T.source_manifest,bind.reference_source_index),"exact reference execution profile");
 need(N.cases===16&&P.cases.length===16&&same(N.plan,T.case_source)&&same(N.plan,bind.cases),"complete frozen population");
 need(same(N.source,bind.source)&&same(N.native,bind.native),"whole selected native image");
 need(same(N.rows.map(r=>r.name),T.rows.map(r=>r.name))&&same(N.rows.map(r=>r.name),P.cases.map(r=>r.name)),"original ordered cases");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"];
 let snapshots=0,compared=0;const differences=[],missing=[];
 function snap(name,stage,a,b){
  if(a==null||b==null){if(a!=b)missing.push({case:name,stage,actual_present:a!=null,reference_present:b!=null});return;}
  snapshots++;
  for(const f of fields){need(Object.prototype.hasOwnProperty.call(a,f)&&Object.prototype.hasOwnProperty.call(b,f),"whole tensor field "+f);compared++;if(!same(a[f],b[f]))differences.push({case:name,stage,field:f,native:a[f],reference:b[f]});}
 }
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];need(same(n.spec,t.spec)&&same(n.spec,p),"complete original spec");
  for(const name of Object.keys(p.inputs))snap(n.name,"input/"+name,n.inputs?.[name],t.inputs[name]);
  snap(n.name,"seed",n.seed,t.seed);need(n.operations.length===t.operations.length,"original operation population");
  for(let j=0;j<n.operations.length;j++){const a=n.operations[j],b=t.operations[j];need(same(a.operation,b.operation),"exact operation");snap(n.name,"forward/"+a.operation.name,a.tensor,b.tensor);}
  for(const [label,index] of [["gradients",0],["second_gradients",1]])for(const name of Object.keys(p.inputs))if(p.inputs[name].requires)snap(n.name,label+"/"+name,n[label]?.[name],t.cycles[index].gradients[name]);
  for(const name of Object.keys(t.held))snap(n.name,"held/"+name,n.held?.[name],t.held[name]);
  snap(n.name,"seed_after",n.seed_after,t.seed_after);
 }
 return {schema:"heptatorch.complete-readback-fourteen-field-diagnostic.r141.v1",status:"COMPLETE_DIAGNOSTIC_LIFECYCLE_INCOMPLETE",fields,snapshots,compared_fields:compared,differences,missing_snapshots:missing,original_observation_status:N.status,original_observation_failed:N.observation_failed,original_functionality_incomplete:N.functionality_incomplete,observed_snapshot_values_match:differences.length===0,full_lifecycle_qualified:false,binding:bind,reference_values_or_tolerance_changed:false,full_pytorch_rewrite_complete:false};
}
