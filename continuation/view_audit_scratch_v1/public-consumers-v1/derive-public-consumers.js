function deriveJointSubMsePublic(I, bodies, H, capture) {
"use strict";
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const checks=[],need=(ok,label)=>{if(!ok)throw Error("joint public successor: "+label);checks.push(label);};
const memo=new Map(),identity=raw=>{if(!memo.has(raw))memo.set(raw,H.identity(raw));return memo.get(raw);};
const U={...H,identity},G=(raw,u)=>u.identity(raw).blob_sha;
const pin=x=>({path:x.path,blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
const roles=["core_generator","contract_generator","parent_public","checker_component","before_public","before_identity","before_core","before_source","before_native","before_map","new_source","new_native","new_map"];
need(I.schema==="heptatorch.joint-sub-mse.public-successor-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===roles.length,"thirteen whole fixed input roles");
need(typeof capture==="function","complete output callback required");
const R={},P={};
for(const x of I.inputs){need(roles.includes(x.role)&&!Object.hasOwn(R,x.role),"unique input role");need(typeof bodies[x.role]==="string","whole UTF8 body "+x.role);need(same(identity(bodies[x.role]),{blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256}),"whole identity "+x.role);R[x.role]=bodies[x.role];P[x.role]=pin(x);}
need(P.core_generator.blob_sha==="51ed97f01738798f2fb5a5a961878a0b086e4392"&&P.contract_generator.blob_sha==="dddb849795374cbb5f2e5f796a2f48cd173e1385","two unchanged original generators");
need(P.parent_public.blob_sha==="ebd68363c97240fe714bf376aee670ea227e620a"&&P.checker_component.blob_sha==="81e59d1e6ef9e3d136edcc9899e870fde1758d1f","unchanged scalar ancestry and checker component");
const baseline=JSON.parse(R.before_core),oldPublic=JSON.parse(R.before_public),scalar=JSON.parse(R.parent_public);
const beforeFiles=baseline.complete_files,core=(0,eval)("("+R.core_generator+")"),contract=(0,eval)("("+R.contract_generator+")");
function coreInput(prefix){
 const order=["parent_public","parent_runtime","parent_spec","parent_pending","parent_admit","parent_backend","parent_installer","parent_native_template","new_native","new_source","consumer_map"];
 return {schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs:order.map(role=>{
  let raw,path;
  if(role==="parent_public"){raw=R.parent_public;path=P.parent_public.path;}
  else if(role==="new_native"){raw=R[prefix+"_native"];path=P[prefix+"_native"].path;}
  else if(role==="new_source"){raw=R[prefix+"_source"];path=P[prefix+"_source"].path;}
  else if(role==="consumer_map"){raw=R[prefix+"_map"];path=P[prefix+"_map"].path;}
  else {const row=beforeFiles.find(x=>x.role===role.slice(7));need(!!row,"complete fixed original "+role);raw=row.before.complete_utf8;path=row.before.path;need(same(identity(raw),{blob_sha:row.before.blob_sha,bytes:row.before.bytes,sha256:row.before.sha256}),"complete original envelope "+role);need(same(pin(row.before),scalar.production_files[path]),"exact scalar original "+role);}
  return {role,path,...identity(raw),complete_utf8:raw};
 })};
}
function contractInput(coreRaw,prefix){
 const order=["parent_public","core_component","checker_component","consumer_map","source_contract"];
 return {schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",inputs:order.map(role=>{
  const raw=role==="core_component"?coreRaw:role==="consumer_map"?R[prefix+"_map"]:role==="source_contract"?R[prefix+"_source"]:R[role];
  const path=role==="core_component"?P.before_core.path:role==="consumer_map"?P[prefix+"_map"].path:role==="source_contract"?P[prefix+"_source"].path:P[role].path;
  return {role,path,...identity(raw),complete_utf8:raw};
 })};
}
const oldCore=core(coreInput("before"),U,G),oldCoreRaw=J(oldCore);
need(oldCoreRaw===R.before_core,"whole published current core proof reproduced");
const oldContract=contract(contractInput(oldCoreRaw,"before"),U,G);
need(oldContract.complete_output_files.find(x=>x.role==="public_contract").complete_utf8===R.before_public,"whole published current public contract reproduced");
need(oldContract.complete_output_files.find(x=>x.role==="identity_successor").complete_utf8===R.before_identity,"whole published current identity manifest reproduced");
const newCore=core(coreInput("new"),U,G),newCoreRaw=J(newCore),newContract=contract(contractInput(newCoreRaw,"new"),U,G);
const newContractRaw=J(newContract),newPublicRaw=newContract.complete_output_files.find(x=>x.role==="public_contract").complete_utf8,newPublic=JSON.parse(newPublicRaw),deltas=[];
for(const row of newCore.complete_files){
 const b=beforeFiles.find(x=>x.role===row.role);need(!!b,"published current core row "+row.role);need(b.before.complete_utf8===row.before.complete_utf8,"same complete scalar base "+row.role);
 need(same(pin(b.after),oldPublic.production_files[b.after.path]),"exact canonical current before "+row.role);
 let edits=[],replay=b.after.complete_utf8;
 if(row.method==="literal"){
  for(const e of row.literal_edits){const prior=b.literal_edits.find(x=>x.before===e.before);need(!!prior&&prior.occurrences===e.occurrences,"same complete literal anchor "+row.role);if(prior.after===e.after)continue;
   need(replay.split(prior.after).length-1===e.occurrences,"exact current forward cardinality "+row.role);
   edits.push({before:prior.after,after:e.after,occurrences:e.occurrences});replay=replay.split(prior.after).join(e.after);
  }
  need(replay===row.after.complete_utf8,"whole current forward "+row.role);
  for(const e of [...edits].reverse()){need(replay.split(e.after).length-1===e.occurrences,"exact current inverse cardinality "+row.role);replay=replay.split(e.after).join(e.before);}
  need(replay===b.after.complete_utf8,"whole current inverse "+row.role);
 }else if(row.method==="JSON-fields"){
  const a=JSON.parse(b.after.complete_utf8),z=JSON.parse(row.after.complete_utf8),paths=new Map([...b.field_edits,...row.field_edits].map(e=>[JSON.stringify(e.path),e.path]));let v=cp(a);
  for(const path of paths.values()){let aa=a,zz=z,vv=v;for(const k of path.slice(0,-1)){aa=aa[k];zz=zz[k];vv=vv[k];}const key=path.at(-1);if(same(aa[key],zz[key]))continue;edits.push({path,before_present:Object.hasOwn(aa,key),before:aa[key]??null,after:zz[key]});vv[key]=zz[key];}
  need(J(v)===row.after.complete_utf8,"whole current JSON forward "+row.role);
  for(const e of [...edits].reverse()){let vv=v;for(const k of e.path.slice(0,-1))vv=vv[k];need(same(vv[e.path.at(-1)],e.after),"current JSON inverse value "+row.role);if(e.before_present)vv[e.path.at(-1)]=e.before;else delete vv[e.path.at(-1)];}
  need(J(v)===b.after.complete_utf8,"whole current JSON inverse "+row.role);
 }else{need(row.method==="whole-native-template-copy"&&b.after.complete_utf8===R.before_native&&row.after.complete_utf8===R.new_native,"exact whole immutable template replacement");}
 deltas.push({role:row.role,method:row.method,before:b.after,after:row.after,edits});
}
for(const [role,before,after,path]of [["identity_successor",R.before_identity,newContract.complete_output_files.find(x=>x.role==="identity_successor").complete_utf8,newContract.identity_successor.path],["public_contract",R.before_public,newPublicRaw,newContract.public_contract.path]]){
 const a=JSON.parse(before),b=JSON.parse(after),edits=[],v=cp(a);
 for(const k of Object.keys(b)){if(same(a[k],b[k]))continue;edits.push({path:[k],before_present:Object.hasOwn(a,k),before:a[k]??null,after:b[k]});v[k]=b[k];}
 need(J(v)===after,"whole canonical field forward "+role);
 for(const e of [...edits].reverse()){need(same(v[e.path[0]],e.after),"canonical field inverse "+role);if(e.before_present)v[e.path[0]]=e.before;else delete v[e.path[0]];}
 need(J(v)===before,"whole canonical field inverse "+role);
 deltas.push({role,method:"JSON-fields",before:{path,...identity(before),complete_utf8:before},after:{path,...identity(after),complete_utf8:after},edits});
}
const checker=JSON.parse(R.checker_component).complete_files[0];
need(same(oldPublic.production_files[checker.after.path],newPublic.production_files[checker.after.path]),"checker entire body unchanged");
for(const k of ["preserved_parent_obligations","new_reductions_population","activation","qualification","scope","public_identity_successor","R2_original_afterimages","loan_identity_successor","loan_original_afterimages","scalar_identity_successor","scalar_original_afterimages","scalar_runtime_component"])need(same(oldPublic[k],newPublic[k]),"current entire obligation unchanged "+k);
need(Object.keys(newPublic.installed_package).length===23,"twenty-three installed bodies");
need(!Object.hasOwn(newPublic.basis_files,newPublic.native_contract.path)&&!Object.hasOwn(newPublic.production_files,newPublic.native_contract.path),"canonical active-native excluded from immutable source");
need(same(newPublic.f64_mse_scalar_broadcast,{...oldPublic.f64_mse_scalar_broadcast,source:newPublic.candidate_source}),"scalar public numerical profile unchanged");
const outputs=newCore.complete_files.map(x=>({role:x.role,pin:pin(x.after),raw:x.after.complete_utf8}));
outputs.push({role:"core_component",pin:{path:P.before_core.path,...identity(newCoreRaw)},raw:newCoreRaw});
for(const role of ["identity_successor","public_contract"]){const x=newContract.complete_output_files.find(x=>x.role===role);outputs.push({role,pin:pin(x),raw:x.complete_utf8});}
need(outputs.length===10&&new Set(outputs.map(x=>x.pin.path)).size===10,"ten canonical production paths");
for(const x of outputs){const expected=I.expected.production.find(p=>p.role===x.role);need(expected&&same(pin(expected),x.pin),"expected exact full output "+x.role);capture("production:"+x.role,x.raw);}
const inverse={schema:"heptatorch.joint-sub-mse.complete-current-public-inverse.v1",canonical_before_commit:I.canonical_before_commit,source_publication_commit:I.source_publication_commit,before_core:P.before_core,after_core:outputs.find(x=>x.role==="core_component").pin,core_inverse_method:"two unchanged original generators reproduce the complete old and new proof from their exact eleven inputs",complete_files:deltas,actual_CPython:false,actual_native:false,actual_Torch:false};
const inverseRaw=J(inverse);capture("complete-contract-generator-return",newContractRaw);capture("complete-current-public-inverse",inverseRaw);
const result={schema:"heptatorch.joint-sub-mse.public-successor-result.v1",status:"SOURCE_ONLY_COMPLETE_SAME_LAYER_SUCCESSOR",inputs:I.inputs,canonical_before_commit:I.canonical_before_commit,source_publication_commit:I.source_publication_commit,complete_output_pins:outputs.map(x=>({role:x.role,...x.pin})),public_contract:newContract.public_contract,identity_successor:newContract.identity_successor,unchanged_installed_bodies:newContract.complete_unchanged_installed,original_generator_checks:{before_core:oldCore.checks,before_contract:oldContract.checks,current_core:newCore.checks,current_contract:newContract.checks},checks:checks.length,complete_checks:checks,complete_contract_generator_return:identity(newContractRaw),complete_current_public_inverse:identity(inverseRaw),all_old_actual_qualification_not_transferred:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,qualification:false,refs_written:false};
capture("complete-original-result",J(result));return result;
}
