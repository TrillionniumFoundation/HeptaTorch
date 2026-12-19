function assembleCdfaFailureReceivers(input,U){
 const compose=new Function("return ("+input.complete_composer+");")();
 const files={},locks={},generated={};
 for(const name of ["autograd","tensor"]){
  const a=compose(input.complete_profile_inputs[name],U),f={...a.complete_files},ns=input.namespace+"/"+name;
  f["README.md"]=input.complete_profile_READMEs[name];
  f["source-controls.py"]=input.complete_source_controls;
  const lock={schema:"heptatorch.public.tensor-baseline-cdfa-source-lock.v1",profile:a.complete_contract.profile_id,files:Object.fromEntries(Object.entries(f).map(([leaf,text])=>[ns+"/"+leaf,U.identity(text)])),archived_code_executed:false};
  f["source-lock.json"]=JSON.stringify(lock,null,2)+"\n";
  locks[name]={...U.identity(f["source-lock.json"]),schema:lock.schema,files:Object.keys(lock.files).length};
  for(const [leaf,text]of Object.entries(f))files[ns+"/"+leaf]=text;
  generated[name]={parent_receiver:a.parent_receiver,complete_edits:a.complete_edits,new_receiver:a.new_receiver,complete_forward_equal:a.complete_forward_equal,complete_coordinate_inverse_equal:a.complete_coordinate_inverse_equal};
 }
 files[input.workflow_path]=input.complete_workflow_template.replace("__AUTOGRAD_LOCK__",locks.autograd.sha256).replace("__TENSOR_LOCK__",locks.tensor.sha256);
 return {schema:"heptatorch.public.tensor-cdfa.two-profile-publication.v1",status:"SOURCE_READY_ACTUAL_RECEIPTS_PENDING",namespace:input.namespace,workflow:input.workflow_path,complete_files:files,complete_profile_source_locks:locks,complete_original_source_derivations:generated,new_receivers_executed:false,originals_reexecuted:false};
}