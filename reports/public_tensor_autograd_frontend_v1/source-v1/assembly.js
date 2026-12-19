function assemblePublicTensorAutograd(input,U) {
  function need(value,message){if(!value)throw Error(message);}
  function derive(row) {
    let forward=row.complete_parent;
    for(const edit of row.complete_edits){
      need(forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"complete before edit");
      forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
    }
    need(forward===row.complete_current,"whole derived source");
    let inverse=forward;
    for(const edit of [...row.complete_edits].reverse()){
      need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"complete after edit");
      inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
    }
    need(inverse===row.complete_parent && JSON.stringify(U.identity(inverse))===JSON.stringify(row.parent_identity)
      && JSON.stringify(U.identity(forward))===JSON.stringify(row.current_identity),"whole source inverse");
    return forward;
  }
  const core=new Function("return ("+input.complete_core_generator+");")()(input.complete_core_input,U);
  const baseline=new Function("return ("+input.complete_baseline_generator+");")()(
    {complete_parent_files:input.complete_original_tensor_files,complete_core:core},U);
  const files={...baseline.complete_files,...input.complete_reference_files,...input.complete_authored_files};
  need(Object.keys(files).length===28,"complete source population before ledger and contract");
  const checkPath="tests/public_tensor_autograd_frontend_v1/check.py";
  const runPath="tests/public_tensor_autograd_frontend_v1/run.py";
  need(input.complete_check_derivation.complete_parent===input.complete_original_tensor_files["tests/public_tensor_frontend_v1/check.py"],
    "whole original source checker");
  need(input.complete_run_derivation.complete_parent===baseline.complete_files["tests/public_tensor_autograd_frontend_v1/baseline_run.py"],
    "whole same independent baseline runner");
  files[checkPath]=derive(input.complete_check_derivation);
  files[runPath]=derive(input.complete_run_derivation);
  const derivations={...baseline.complete_derivations,
    "tools/public_tensor_autograd_frontend_v1/package/heptatorch/tensors.py":{
      complete_parent:core.complete_parent_tensor_source,complete_current:core.complete_tensor_source,
      complete_edits:core.complete_edits,parent_identity:core.parent_identity,current_identity:core.current_identity,
      whole_inverse_equal:true}};
  derivations[runPath]=input.complete_run_derivation;
  derivations[checkPath]=input.complete_check_derivation;
  for(const[path,row]of Object.entries(derivations))need(derive(row)===files[path],"all current production derivations");
  const ledger={schema:"heptatorch.public.tensor-autograd-complete-source-derivations.v1",
    complete_file_derivations:derivations,complete_parent_profile:core.complete_parent_profile,
    complete_current_profile:core.complete_profile,original_session_protocol_cli_and_catalogue_unchanged:true,
    actual_Python_executed:false};
  const ledgerPath="tools/public_tensor_autograd_frontend_v1/source-derivations.json";
  files[ledgerPath]=JSON.stringify(ledger,null,2)+"\n";
  const contract=JSON.parse(input.complete_parent_contract);
  const actualPatches=[];
  for(const row of input.complete_contract_field_patches){
    need(Object.prototype.hasOwnProperty.call(contract,row.key)===row.parent_present,"exact parent contract presence");
    if(row.parent_present)need(JSON.stringify(contract[row.key])===JSON.stringify(row.before),"exact parent contract field");
    contract[row.key]=row.after;
    actualPatches.push(row);
  }
  contract.production_files=Object.fromEntries(Object.entries(files).map(([path,raw])=>[path,U.identity(raw)]));
  const prefix="tools/public_tensor_autograd_frontend_v1/package/";
  contract.installed_package=Object.fromEntries(Object.entries(files).filter(([p])=>p.startsWith(prefix)).map(([p,r])=>[p.slice(prefix.length),U.identity(r)]));
  contract.source_derivations=U.identity(files[ledgerPath]);
  const fixturePath="tests/public_tensor_autograd_frontend_v1/autograd-fixtures.json";
  contract.autograd_fixture=U.identity(files[fixturePath]);
  const referencePath="tests/public_tensor_autograd_reference_v1/source-contract.json";
  contract.reference_contract=U.identity(files[referencePath]);
  contract.planned_reference.reference_contract=contract.reference_contract;
  need(contract.runtime_profile==="main3777-f32-autograd-v1"&&contract.schema==="heptatorch.public.tensor-autograd-front-end-contract.v1","current source-owned finite profile");
  const parent=JSON.parse(input.complete_parent_contract);
  for(const key of ["source","native","Owner","process_owner","environment","unchanged_native_limits","unchanged_public_frame_limits","complete_original_dtype_files"])
    need(JSON.stringify(parent[key])===JSON.stringify(contract[key]),"unchanged whole native/dtype/limit field:"+key);
  const contractPath="tools/public_tensor_autograd_frontend_v1/contract.json";
  files[contractPath]=JSON.stringify(contract,null,2)+"\n";
  const workflowInput={complete_parent_workflow:input.complete_parent_workflow,complete_production_files:files,
    complete_reference_contract:JSON.parse(files[referencePath]),complete_five_new_steps:input.complete_five_new_steps,
    complete_archive_extension:input.complete_archive_extension};
  const workflow=new Function("return ("+input.complete_workflow_generator+");")()(workflowInput,U);
  files[".github/workflows/hia-public-tensor-autograd-frontend.yml"]=workflow.complete_current;
  need(Object.keys(files).length===31,"all31 complete production files");
  return {schema:"heptatorch.public.tensor-autograd-complete-source-assembly.v1",
    status:"PASS_COMPLETE_FINITE_SOURCE_ASSEMBLY_ONLY",
    complete_files:files,complete_file_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)])),
    complete_core_derivation:core,complete_baseline_derivation:baseline,
    complete_source_derivations:ledger,complete_contract_field_edits:actualPatches,
    complete_workflow_derivation:workflow,actual_Python_executed:false,
    actual_HIA_executed:false,actual_native_executed:false,actual_Torch_executed:false,
    first_Tensor_or_dtype_production_modified:false,full_frontend_qualified:false};
}
