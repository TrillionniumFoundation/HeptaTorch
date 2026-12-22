function generateTerminalEventPublicContract(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("view44 public contract: "+label);checks.push(label);};
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),pair=p=>({bytes:p.bytes,sha256:p.sha256}),pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const roles=["parent_public","core_component","checker_component","consumer_map","source_contract"],R={},pins={};
need(I.schema==="heptatorch.mse-scalar-view44.public-contract-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===roles.length,"exact five whole inputs");
for(const row of I.inputs){
 need(roles.includes(row.role)&&!Object.hasOwn(R,row.role),"unique input role");
 const p=ident(row.complete_utf8);
 need(same(p,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"complete input identity "+row.role);
 R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...p};
}
need(pins.parent_public.blob_sha==="ebd68363c97240fe714bf376aee670ea227e620a","fixed canonical scalar public parent");
need(pins.checker_component.blob_sha==="993f96496a28c304a00fa7256bf3cf8169e33277","fixed complete eleven-edit checker successor with exact original checker replay");
const P=JSON.parse(R.parent_public),core=JSON.parse(R.core_component),checker=JSON.parse(R.checker_component),M=JSON.parse(R.consumer_map),S=JSON.parse(R.source_contract);
need(core.schema==="heptatorch.mse-scalar-view44.public-core-successor.v1"&&core.complete_files.length===7&&core.qualification===false,"complete seven-source core successor");
need(checker.schema==="heptatorch.mse-scalar-view44.public-checker-successor.v1"&&checker.complete_files.length===1&&checker.qualification===false,"complete one checker successor");
need(same(core.source_contract,pins.source_contract)&&same(core.consumer_map,pins.consumer_map)&&same(core.source,S.source)&&same(core.source,M.source)&&same(core.source_population,S.complete_counts)&&same(core.probe_population,S.qualification_only_counts),"exact core/source/interface identities");
const BASE="tools/public_tensor_mse_scalar_view44_v1/identity-successor",out=cp(P),files=core.complete_files.concat(checker.complete_files),aliases={},physical=[],byRole={};
for(const row of files){
 const a=pin(row.after),b=pin(row.before);
 need(a.path===b.path&&same(ident(row.before.complete_utf8),{blob_sha:b.blob_sha,bytes:b.bytes,sha256:b.sha256})&&same(ident(row.after.complete_utf8),{blob_sha:a.blob_sha,bytes:a.bytes,sha256:a.sha256}),"complete original/current source "+row.role);
 need(same(P.production_files[b.path],b)&&!Object.hasOwn(aliases,b.path),"exact published beforeimage "+row.role);
 const old={...b,path:BASE+"/history/scalar/"+b.path};
 aliases[b.path]={original:b,physical:old};
 physical.push({role:"historical_"+row.role,...old,complete_utf8:row.before.complete_utf8,before:null});
 out.production_files[a.path]=a;byRole[row.role]=row;
 for(const[name,current]of Object.entries(out.installed_package))if(current.path===a.path)out.installed_package[name]=a;
}
need(Object.keys(aliases).length===8&&Object.keys(byRole).sort().join(",")==="admit,backend,checker,installer,native_template,pending,runtime,spec","exact eight named current successors");
need(byRole.runtime.method==="permute-functional-then-literal-then-owner-event-retention","explicit complete permutation and terminal-history Runtime derivation");
need(core.permute_profile&&core.permute_profile.schema==="heptatorch.public.permute-source-profile.v1","fixed explicit permutation profile schema");
need(core.permute_profile.opcode===116&&core.permute_profile.info_opcode===93&&same(core.permute_profile.dtype_codes,[0,4])&&same(core.permute_profile.ranks,[0,1,2,3,4]),"exact bounded public permutation domain");
need(same(core.permute_profile.source,core.source)&&same(core.permute_profile.HIA_component,S.permute_component)&&same(core.permute_profile.runtime_component,byRole.runtime.functional_component)&&same(checker.permute_runtime_component,core.permute_profile.runtime_component)&&same(checker.permute_profile_declaration,core.permute_profile_declaration),"exact source/checker/runtime/profile joins");
need(core.permute_profile.runtime_component.blob_sha==="6419c9b89bd641bd552d940abc7ea2393569400a"&&core.permute_profile.HIA_component.blob_sha==="7ae3ccb310372dc6c1bd2b383052c59956ff43d9"&&core.permute_profile_declaration.blob_sha==="bd9de22d10cd5cb36829c7a21084393c6696debe","complete fixed separately reviewed runtime/HIA/profile inputs");
need(core.permute_profile.actual_native===false&&core.permute_profile.actual_Torch===false&&core.permute_profile.qualification===false,"permutation profile carries no actual execution claim");
need(files.filter(row=>row.method==="permute-functional-then-literal-then-owner-event-retention").length===1,"only the exact Runtime role uses functional permutation and terminal-history method");
const eventComponent={"path":"continuation/terminal_event_readback_v1/r9-producer-fix-v1/complete-producer-component.json","blob_sha":"d9eb9010685c15e49b88bf9a5b05fe0933db823f","bytes":268156,"sha256":"0714970f4117fd55837d94a58253410342dbb558589e968d55e66dff9fe9341e"};
need(same(core.owner_event_retention_component,eventComponent)&&same(checker.owner_event_retention_component,eventComponent)&&same(byRole.runtime.owner_event_retention_component,eventComponent),"one fixed complete producer component across core/checker/runtime");
need(byRole.runtime.after.blob_sha==="49f9113ece098da52cabaa15c5c8dd61de3b093d"&&byRole.checker.literal_edits.length===11,"complete repaired Runtime and eleven-edit original checker");
const parentPhysical={...pins.parent_public,path:BASE+"/history/scalar/public-contract.json"};
physical.push({role:"historical_public",...parentPhysical,complete_utf8:R.parent_public,before:null});
const manifest={
 schema:"heptatorch.mse-scalar-view44.public-identity-successor.v1",status:"SOURCE_ONLY",
 parent_public_contract:{original:pins.parent_public,physical:parentPhysical},
 complete_original_afterimages:aliases,core_component:pins.core_component,checker_component:pins.checker_component,
 source_before:P.source_contract,source_after:pins.source_contract,
 native_before:P.native_contract,native_after:core.native_contract,
 map_before:P.source_native_consumer_map,map_after:pins.consumer_map,
 all_original_populations_preserved:true,Runtime_numerical_methods_changed:true,
 permute_profile:cp(core.permute_profile),
 owner_event_retention_component:cp(eventComponent),
 actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false
};
const manifestRaw=J(manifest),manifestPin={path:BASE+"/complete-public-identity-successor.json",...ident(manifestRaw)};
physical.push({role:"identity_successor",...manifestPin,complete_utf8:manifestRaw,before:null});
const spec=JSON.parse(byRole.spec.after.complete_utf8),native=JSON.parse(byRole.native_template.after.complete_utf8);
need(same(native.candidate_source,core.source)&&same(spec.source,core.source)&&same(M.native_contract,core.native_contract),"complete actual Spec/template source joins");
out.candidate_source=cp(core.source);out.source_population=cp(core.source_population);out.qualification_only_counts=cp(core.probe_population);
out.packing_strategy=cp(native.packing_strategy);out.runtime_source_profile=native.profile;
out.source_native_consumer_map=pins.consumer_map;out.complete_lowlevel_interface=cp(M.source_interface);
out.source_contract=pins.source_contract;out.native_contract=cp(core.native_contract);
out.native_template=pin(byRole.native_template.after);out.runtime_source=pin(byRole.runtime.after);
out.optimizer_sources=cp(spec.optimizer_sources);
for(const k of ["f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast"]){out[k]=cp(spec[k]);need(same(out[k],{...P[k],source:core.source}),"only exact source identity changes in "+k);}
need(same(spec.scope,P.scope),"public operation domain unchanged");
out.view44_identity_successor=manifestPin;out.view44_original_afterimages=aliases;
out.permute_profile=cp(core.permute_profile);
out.owner_event_retention_component=cp(eventComponent);
out.source_parents.current_scalar_view44_source=cp(M.source_interface);
out.source_parents.original_scalar_broadcast_public=parentPhysical;
out.current_SOURCE_interface.checker=pin(byRole.checker.after);
out.current_SOURCE_interface.complete_original_scalar_SOURCE_required=true;
out.current_SOURCE_interface.complete_view44_identity_successor=manifestPin;
out.current_SOURCE_interface.complete_original_scalar_return_output="complete-parent-scalar-original-return.json";
out.current_SOURCE_interface.source_graph_validation_delegated_to_exact_lowlevel_contract=true;
function basis(p){
 need(p&&typeof p.path==="string"&&p.path!==out.native_contract.path,"no immutable active-native SOURCE binding");
 if(Object.hasOwn(out.basis_files,p.path))need(same(out.basis_files[p.path],p),"no implicit basis overwrite");
 else out.basis_files[p.path]=cp(p);
}
for(const p of [pins.consumer_map,pins.source_contract,M.source_interface,manifestPin,pins.core_component,pins.checker_component,parentPhysical,core.permute_profile.runtime_component,core.permute_profile.HIA_component,core.permute_profile_declaration,eventComponent])basis(p);
for(const row of Object.values(aliases))basis(row.physical);
need(!Object.hasOwn(out.production_files,out.native_contract.path)&&!Object.hasOwn(out.basis_files,out.native_contract.path),"mutable active native contract excluded from complete SOURCE maps");
need(Object.keys(out.production_files).length===Object.keys(P.production_files).length&&Object.keys(out.installed_package).length===23,"original exact production/member populations");
const unchanged=Object.entries(out.installed_package).filter(([name,p])=>same(p,P.installed_package[name]));
need(unchanged.length===17,"all seventeen installed bodies unchanged");
need(out.schema===P.schema&&out.status===P.status,"original compatibility schema/status");
for(const k of ["preserved_parent_obligations","new_reductions_population","activation","qualification","scope","public_identity_successor","R2_original_afterimages","loan_identity_successor","loan_original_afterimages","scalar_identity_successor","scalar_original_afterimages","scalar_runtime_component"])need(same(out[k],P[k]),"whole original declaration retained: "+k);
need(out.native_execution_enabled===false&&out.actual_native_qualification===null&&out.actual_Torch_qualification===null&&out.old_image_qualification_transferred===false,"new image remains independently unqualified");
const outRaw=J(out),outPin={path:pins.parent_public.path,...ident(outRaw)};
physical.push({role:"public_contract",...outPin,complete_utf8:outRaw,before:pins.parent_public});
const changedKeys=Object.keys(out).filter(k=>!Object.hasOwn(P,k)||!same(P[k],out[k]));
const edits=changedKeys.map(k=>({path:[k],before_present:Object.hasOwn(P,k),before:Object.hasOwn(P,k)?cp(P[k]):null,after:cp(out[k])}));
let inverse=cp(out);for(const e of [...edits].reverse()){need(same(inverse[e.path[0]],e.after),"complete declaration field inverse");if(e.before_present)inverse[e.path[0]]=e.before;else delete inverse[e.path[0]];}
need(J(inverse)===R.parent_public,"whole canonical parent declaration byte inverse");
return{schema:"heptatorch.mse-scalar-view44.public-contract-generation.v1",status:"SOURCE_ONLY_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),complete_output_files:physical,public_contract:outPin,identity_successor:manifestPin,complete_public_declaration:{before:pins.parent_public,after:outPin,complete_before_in_output_role:"historical_public",complete_after_in_output_role:"public_contract",field_edits:edits},complete_canonical_replacement_pins:files.map(row=>({role:row.role,before:pin(row.before),after:pin(row.after)})).concat([{role:"public_contract",before:pins.parent_public,after:outPin}]),complete_unchanged_installed:unchanged.map(([name,p])=>({name,...p})),checks:checks.length,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
