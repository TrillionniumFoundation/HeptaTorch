function generateScalarPublicContract(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("scalar public declaration: "+label);checks.push(label);};
const J=value=>JSON.stringify(value,null,2)+"\n",cp=value=>JSON.parse(JSON.stringify(value));
const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])):value;
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),pair=pin=>({bytes:pin.bytes,sha256:pin.sha256}),pin=row=>({path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
const roles=["parent_public","core_component","checker_component","consumer_map","source_contract","functional_component","scalar_component","profile_template"];
need(I.schema==="heptatorch.mse-scalar-broadcast.public-contract-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===roles.length,"exact eight whole declaration inputs");
const R={},pins={};
for(const row of I.inputs){
 need(roles.includes(row.role)&&!Object.hasOwn(R,row.role),"unique whole role");
 const found=ident(row.complete_utf8);
 need(same(found,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"complete declared identity "+row.role);
 R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...found};
}
need(pins.parent_public.blob_sha==="c955529404ce6ec23e3b4766edf8d018e9cd7c64","exact original installer-corrected loan public");
need(pins.functional_component.blob_sha==="97de037fbf8816bfec0e8a4935a0147ae64a8743"&&pins.scalar_component.blob_sha==="9329379d80b8899d6726ed50d34a4bbfa502b95a"&&pins.profile_template.blob_sha==="a60d6449149a59b7d7aea3b553a62812650ddeda","exact published functional and HIA/profile components");
const P=JSON.parse(R.parent_public),core=JSON.parse(R.core_component),checker=JSON.parse(R.checker_component),M=JSON.parse(R.consumer_map),S=JSON.parse(R.source_contract);
need(core.schema==="heptatorch.mse-scalar-broadcast.public-core-candidate.v1"&&core.complete_files.length===7&&core.qualification===false,"complete seven core afterimages");
need(checker.schema==="heptatorch.mse-scalar-broadcast.public-checker-successor.v1"&&checker.complete_files.length===1&&checker.qualification===false,"complete one checker afterimage");
need(same(core.source_contract,pins.source_contract)&&same(core.consumer_map,pins.consumer_map)&&same(core.source,S.source)&&same(core.source,M.source)&&same(core.source_population,S.complete_counts)&&same(core.probe_population,S.qualification_only_counts),"exact current physical source/map/core");
const PUBLIC="tools/public_tensor_training_f64_mse_reductions_v1",TESTS="tests/public_tensor_training_f64_mse_reductions_v1",BASE="tools/public_tensor_mse_scalar_broadcast_v1/identity-successor";
const files=core.complete_files.concat(checker.complete_files),aliases={},physical=[],out=cp(P),byRole={};
for(const row of files){
 const a=pin(row.after),b=pin(row.before);
 need(a.path===b.path&&same(ident(row.before.complete_utf8),{blob_sha:b.blob_sha,bytes:b.bytes,sha256:b.sha256})&&same(ident(row.after.complete_utf8),{blob_sha:a.blob_sha,bytes:a.bytes,sha256:a.sha256}),"whole exact before/after "+row.role);
 need(same(P.production_files[b.path],b)&&!aliases[b.path],"actual parent production beforeimage "+row.role);
 const old={...b,path:BASE+"/history/loan/"+b.path};
 aliases[b.path]={original:b,physical:old};
 physical.push({role:"historical_"+row.role,path:old.path,...ident(row.before.complete_utf8),complete_utf8:row.before.complete_utf8,before:null});
 out.production_files[a.path]=a;byRole[row.role]=row;
 for(const[name,current]of Object.entries(out.installed_package))if(current.path===a.path)out.installed_package[name]=a;
}
need(Object.keys(aliases).length===8&&Object.keys(byRole).sort().join(",")==="admit,backend,checker,installer,native_template,pending,runtime,spec","exact eight named replacements");
const parentPhysical={...pins.parent_public,path:BASE+"/history/loan/public-contract.json"};
physical.push({role:"historical_public",...parentPhysical,complete_utf8:R.parent_public,before:null});
const history={original:pins.parent_public,physical:parentPhysical};
const manifest={
schema:"heptatorch.mse-scalar-broadcast.public-identity-successor.v1",status:"SOURCE_ONLY",
parent_public_contract:history,complete_original_afterimages:aliases,
core_component:pins.core_component,checker_component:pins.checker_component,
functional_runtime_component:pins.functional_component,scalar_function_component:pins.scalar_component,
scalar_profile_template:pins.profile_template,
source_before:P.source_contract,source_after:pins.source_contract,
native_before:P.native_contract,native_after:core.native_contract,
map_before:P.source_native_consumer_map,map_after:pins.consumer_map,
all_original_populations_preserved:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false
};
const manifestRaw=J(manifest),manifestPin={path:BASE+"/complete-public-identity-successor.json",...ident(manifestRaw)};
physical.push({role:"identity_successor",...manifestPin,complete_utf8:manifestRaw,before:null});
const spec=JSON.parse(byRole.spec.after.complete_utf8),native=JSON.parse(byRole.native_template.after.complete_utf8);
need(same(native.candidate_source,core.source)&&same(spec.source,core.source)&&same(M.native_contract,core.native_contract),"complete new native and Spec source");
out.candidate_source=cp(core.source);out.source_population=cp(core.source_population);
out.qualification_only_counts=cp(core.probe_population);out.packing_strategy=cp(native.packing_strategy);
out.runtime_source_profile=native.profile;out.source_native_consumer_map=pins.consumer_map;
out.complete_lowlevel_interface=cp(M.source_interface);out.source_contract=pins.source_contract;
out.native_contract=cp(core.native_contract);out.native_template=pin(byRole.native_template.after);
out.runtime_source=pin(byRole.runtime.after);out.optimizer_sources=cp(spec.optimizer_sources);
out.f64_mse_mean=cp(spec.f64_mse_mean);out.f64_mse_reductions=cp(spec.f64_mse_reductions);
out.f64_mse_scalar_broadcast=cp(spec.f64_mse_scalar_broadcast);out.scope=cp(spec.scope);
out.scalar_identity_successor=manifestPin;out.scalar_original_afterimages=aliases;
out.scalar_runtime_component=pins.functional_component;
out.source_parents.current_scalar_broadcast_source=cp(M.source_interface);
out.source_parents.original_loan_public=parentPhysical;
out.source_parents.scalar_broadcast_component=pins.scalar_component;
out.source_parents.scalar_broadcast_runtime_component=pins.functional_component;
out.current_SOURCE_interface.checker=pin(byRole.checker.after);
out.current_SOURCE_interface.complete_original_loan_SOURCE_required=true;
out.current_SOURCE_interface.complete_scalar_identity_successor=manifestPin;
out.current_SOURCE_interface.complete_original_loan_return_output="complete-parent-loan-original-return.json";
out.current_SOURCE_interface.current_scalar_binding_refusals=2;
out.current_SOURCE_interface.current_scalar_profile_refusals=2;
out.current_SOURCE_interface.source_graph_validation_delegated_to_exact_lowlevel_contract=true;
function basis(p){
need(p&&typeof p.path==="string"&&p.path!==out.native_contract.path,"no active native binding in immutable SOURCE");
if(Object.hasOwn(out.basis_files,p.path))need(same(out.basis_files[p.path],p),"no hidden basis path replacement");
else out.basis_files[p.path]=cp(p);
}
for(const p of [pins.consumer_map,pins.source_contract,M.source_interface,manifestPin,pins.core_component,pins.checker_component,pins.functional_component,pins.scalar_component,pins.profile_template,parentPhysical])basis(p);
for(const a of Object.values(aliases))basis(a.physical);
need(!Object.hasOwn(out.production_files,out.native_contract.path)&&!Object.hasOwn(out.basis_files,out.native_contract.path),"active canonical native contract remains outside whole SOURCE maps");
need(Object.keys(out.production_files).length===Object.keys(P.production_files).length&&Object.keys(out.installed_package).length===23,"original production and installed population sizes");
const unchanged=Object.entries(out.installed_package).filter(([name,p])=>same(p,P.installed_package[name]));
need(unchanged.length===17,"all seventeen complete installed sources unchanged");
need(out.schema===P.schema&&out.status===P.status,"compatibility declaration unchanged");
need(same(out.preserved_parent_obligations,P.preserved_parent_obligations)&&same(out.new_reductions_population,P.new_reductions_population)&&same(out.activation,P.activation)&&same(out.qualification,P.qualification),"all original populations and qualification fields unchanged");
need(out.native_execution_enabled===false&&out.actual_native_qualification===null&&out.actual_Torch_qualification===null&&out.old_image_qualification_transferred===false,"no transferred qualification");
const outRaw=J(out),outPin={path:pins.parent_public.path,...ident(outRaw)};
physical.push({role:"public_contract",...outPin,complete_utf8:outRaw,before:pins.parent_public});
const changedKeys=Object.keys(out).filter(k=>!Object.hasOwn(P,k)||!same(P[k],out[k]));
const fields=changedKeys.map(k=>({path:[k],before_present:Object.hasOwn(P,k),before:Object.hasOwn(P,k)?cp(P[k]):null,after:cp(out[k])}));
let inverse=cp(out);for(const e of [...fields].reverse()){need(same(inverse[e.path[0]],e.after),"exact declaration field inverse");if(e.before_present)inverse[e.path[0]]=e.before;else delete inverse[e.path[0]];}
need(J(inverse)===R.parent_public,"whole original declaration byte inverse");
return{schema:"heptatorch.mse-scalar-broadcast.public-contract-generation.v1",status:"SOURCE_ONLY_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),complete_output_files:physical,public_contract:outPin,identity_successor:manifestPin,
complete_public_declaration:{before:pins.parent_public,after:outPin,complete_before_in_output_role:"historical_public",complete_after_in_output_role:"public_contract",field_edits:fields},
complete_canonical_replacement_pins:files.map(row=>({role:row.role,before:pin(row.before),after:pin(row.after)})).concat([{role:"public_contract",before:pins.parent_public,after:outPin}]),
complete_unchanged_installed:unchanged.map(([name,p])=>({name,...p})),source_inputs:Object.keys(out.basis_files).length,checks:checks.length,complete_checks:checks,
actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
