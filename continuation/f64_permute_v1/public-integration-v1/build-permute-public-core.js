function buildPermutePublicCore(I, bodies, H) {
"use strict";
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),id=r=>H.identity(r);
const pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const checks=[],need=(ok,s)=>{if(!ok)throw Error("permute public core: "+s);checks.push(s);};
need(I.schema==="heptatorch.public.permute-core-input.v1","input schema");
const roles=["original_core_generator","scalar_public","before_core","new_source","new_native","new_map","functional_component","profile","repaired_R8_runtime"],P={},R={};
need(I.inputs.length===roles.length,"nine complete fixed roles");
for (const p of I.inputs) {
need(roles.includes(p.role)&&!Object.hasOwn(P,p.role),"unique fixed role "+p.role);
const r=bodies[p.role];need(typeof r==="string"&&same(id(r),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole input identity "+p.role);R[p.role]=r;P[p.role]=pin(p);
}
need(P.original_core_generator.blob_sha==="51ed97f01738798f2fb5a5a961878a0b086e4392"&&P.scalar_public.blob_sha==="ebd68363c97240fe714bf376aee670ea227e620a","two original immutable generator inputs");
need(P.before_core.blob_sha==="67b7f3a7e35289e46a6798ca8dd44e1a5e047406","published R8 complete seven-source core");
need(P.functional_component.blob_sha==="6419c9b89bd641bd552d940abc7ea2393569400a"&&P.profile.blob_sha==="bd9de22d10cd5cb36829c7a21084393c6696debe","fixed independently generated functional component and profile");
need(P.repaired_R8_runtime.blob_sha==="9b7f45d6076b925eeae893611fb27a07cf22c1d3","independently reviewed complete R8 frontend");
const before=JSON.parse(R.before_core),S=JSON.parse(R.new_source),N=JSON.parse(R.new_native),M=JSON.parse(R.new_map);
const F=JSON.parse(R.functional_component),profile=JSON.parse(R.profile),scalar=JSON.parse(R.scalar_public);
need(F.schema==="heptatorch.public.permute-runtime-functional-component.v1"&&F.edits.length===6,"complete six functional edits");
need(F.before_identity.blob_sha==="6205fabaee6be9c4ce015424640de128fce3c664","fixed scalar original runtime");
need(same(id(F.before),F.before_identity)&&same(id(F.after),F.after_identity),"whole functional before and after identities");
need(profile.schema==="heptatorch.public.permute-source-profile.v1"&&same(profile.runtime_component,P.functional_component)&&same(profile.source,S.source)&&same(profile.HIA_component,S.permute_component)&&profile.source_snapshot===I.source_snapshot,"exact source and functional profile joins");
need(profile.opcode===116&&profile.info_opcode===93&&same(profile.dtype_codes,[0,4])&&same(profile.ranks,[0,1,2,3,4]),"complete public permutation domain");
need(profile.actual_native===false&&profile.actual_Torch===false&&profile.qualification===false&&F.actual_CPython===false&&F.actual_native===false&&F.actual_Torch===false&&F.qualification===false,"no actual execution transferred");
let fwd=F.before;
for(const e of F.edits){need(Number.isSafeInteger(e.offset)&&e.offset>=0&&fwd.slice(e.offset,e.offset+e.before.length)===e.before,"exact ordered functional offset "+e.label);fwd=fwd.slice(0,e.offset)+e.after+fwd.slice(e.offset+e.before.length);}
need(fwd===F.after,"complete functional forward equality");
for(const e of [...F.edits].reverse()){need(fwd.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse functional offset "+e.label);fwd=fwd.slice(0,e.offset)+e.before+fwd.slice(e.offset+e.after.length);}
need(fwd===F.before,"whole functional inverse to scalar runtime");
const order=["parent_public","parent_runtime","parent_spec","parent_pending","parent_admit","parent_backend","parent_installer","parent_native_template","new_native","new_source","consumer_map"];
const coreI={schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs:order.map(role=>{
 let raw,path;
 if(role==="parent_public"){raw=R.scalar_public;path=P.scalar_public.path;}
 else if(role==="new_native"){raw=R.new_native;path=P.new_native.path;}
 else if(role==="new_source"){raw=R.new_source;path=P.new_source.path;}
 else if(role==="consumer_map"){raw=R.new_map;path=P.new_map.path;}
 else{const r=before.complete_files.find(x=>x.role===role.slice(7));need(!!r,"original scalar full envelope "+role);raw=r.before.complete_utf8;path=r.before.path;need(same(pin(r.before),scalar.production_files[path]),"exact original scalar production "+role);}
 return {role,path,...id(raw),complete_utf8:raw};
})};
const original=Function("return ("+R.original_core_generator+")")(),base=original(coreI,H,(raw,U)=>U.identity(raw).blob_sha),baseRaw=J(base);
need(base.complete_files.length===7&&base.qualification===false,"unchanged original core generator replayed");
const runtime=base.complete_files.find(x=>x.role==="runtime");
need(runtime.before.complete_utf8===F.before&&runtime.method==="literal"&&runtime.literal_edits.length===5,"same scalar before and original five identity edits");
function literal(raw,edits,direction){
const seq=direction==="inverse"?[...edits].reverse():edits;
for(const e of seq){const a=direction==="inverse"?e.after:e.before,b=direction==="inverse"?e.before:e.after;need(a&&raw.split(a).length-1===e.occurrences,"exact "+direction+" identity cardinality");raw=raw.split(a).join(b);}
return raw;
}
need(literal(runtime.before.complete_utf8,runtime.literal_edits,"forward")===runtime.after.complete_utf8,"original complete identity core forward");
need(literal(runtime.after.complete_utf8,runtime.literal_edits,"inverse")===F.before,"original complete identity core inverse");
const finalRaw=literal(F.after,runtime.literal_edits,"forward");
need(literal(finalRaw,runtime.literal_edits,"inverse")===F.after,"complete final identity inverse to functional intermediate");
const oldRuntime=before.complete_files.find(x=>x.role==="runtime");
need(oldRuntime.literal_edits.length===5&&literal(R.repaired_R8_runtime,oldRuntime.literal_edits,"inverse")===F.after,"independent R8 frontend inverse reaches same complete functional intermediate");
let secondRoute=R.repaired_R8_runtime;const rebind=[];
for (let i=0;i<oldRuntime.literal_edits.length;i++){
const a=oldRuntime.literal_edits[i],b=runtime.literal_edits[i];
need(a.before===b.before&&a.occurrences===b.occurrences,"same identity slot "+i);
if(a.after!==b.after){const e={before:a.after,after:b.after,occurrences:a.occurrences};rebind.push(e);secondRoute=literal(secondRoute,[e],"forward");}
}
need(secondRoute===finalRaw,"independent repaired R8 to final R9 whole runtime commutation");
need(literal(finalRaw,rebind,"inverse")===R.repaired_R8_runtime,"complete immediate inverse to reviewed R8 frontend");
const out=cp(base);const rr=out.complete_files.find(x=>x.role==="runtime");
rr.method="permute-functional-then-literal";rr.functional_component=P.functional_component;rr.functional_after=cp(F.after_identity);
rr.after={path:rr.after.path,...id(finalRaw),complete_utf8:finalRaw};
out.status="SOURCE_ONLY_PERMUTE_FUNCTIONAL_AND_EXACT_IMAGE_BOUND_UNEXECUTED";
out.permute_profile=cp(profile);out.permute_profile_declaration=P.profile;
out.original_identity_generator=P.original_core_generator;
out.original_identity_core={path:I.base_core_path,...id(baseRaw)};
out.permute_runtime_component=P.functional_component;
out.inputs=out.inputs.concat([{role:"permute_functional_component",...P.functional_component},{role:"permute_profile",...P.profile},{role:"reviewed_R8_runtime",...P.repaired_R8_runtime}]);
for(const row of out.complete_files.filter(x=>x.role!=="runtime"))need(same(row,base.complete_files.find(x=>x.role===row.role)),"other original-generator complete row unchanged "+row.role);
need(!out.complete_files.find(x=>x.role==="runtime").literal_edits.some(e=>e.before.includes("_permute_grad")),"functional edits separate from original identity gates");
need(out.actual_CPython===false&&out.actual_native===false&&out.actual_Torch===false&&out.qualification===false,"new core remains source only");
out.checks=checks.length;out.complete_checks=cp(checks);
const commutation={schema:"heptatorch.public.permute-runtime-commutation.v1",before:P.repaired_R8_runtime,after:pin(rr.after),complete_before:R.repaired_R8_runtime,complete_after:finalRaw,identity_edits:rebind,complete_functional_intermediate:F.after_identity,whole_forward:true,whole_inverse:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
return {schema:"heptatorch.public.permute-core-generation.v1",inputs:I.inputs,source_snapshot:I.source_snapshot,base_core:base,core:out,complete_original_core_input:coreI,complete_runtime_commutation:commutation,checks:checks.length,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
