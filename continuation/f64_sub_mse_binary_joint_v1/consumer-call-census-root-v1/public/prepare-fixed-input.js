function preparePublicCensusSuccessor(I,bodies,H){
 const J=v=>JSON.stringify(v,null,2)+"\n",base=JSON.parse(bodies.before_core),P=Object.fromEntries(I.inputs.map(x=>[x.role,x]));
 const core=Function("return ("+bodies.core_generator+")")(),contract=Function("return ("+bodies.contract_generator+")")();
 const identity=raw=>H.identity(raw),G=(raw,U)=>U.identity(raw).blob_sha;
 const make=(role,raw,path)=>({role,path,...identity(raw),complete_utf8:raw});
 const coreRoles=["parent_public","parent_runtime","parent_spec","parent_pending","parent_admit","parent_backend","parent_installer","parent_native_template","new_native","new_source","consumer_map"];
 const inp={schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs:coreRoles.map(role=>{
  if(role==="parent_public")return make(role,bodies.parent_public,P.parent_public.path);
  if(role==="new_native"||role==="new_source")return make(role,bodies[role],P[role].path);
  if(role==="consumer_map")return make(role,bodies.new_map,P.new_map.path);
  const row=base.complete_files.find(x=>x.role===role.slice(7));if(!row)throw Error("missing fixed original "+role);return make(role,row.before.complete_utf8,row.before.path);
 })};
 const C=core(inp,H,G),cr=J(C),cp={path:P.before_core.path,...identity(cr)};
 const ci={schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",inputs:[
  make("parent_public",bodies.parent_public,P.parent_public.path),make("core_component",cr,cp.path),
  make("checker_component",bodies.checker_component,P.checker_component.path),make("consumer_map",bodies.new_map,P.new_map.path),make("source_contract",bodies.new_source,P.new_source.path)
 ]};
 const D=contract(ci,H,G),production=C.complete_files.map(x=>({role:x.role,path:x.after.path,...identity(x.after.complete_utf8)}));
 production.push({role:"core_component",...cp});
 for(const role of ["identity_successor","public_contract"]){const p=D.complete_output_files.find(x=>x.role===role);production.push({role,path:p.path,...identity(p.complete_utf8)});}
 const result=JSON.parse(JSON.stringify(I));result.expected={production,core_generator_checks:C.checks,contract_generator_checks:D.checks,installed_bodies:23,unchanged_installed:D.complete_unchanged_installed.length};
 return result;
}