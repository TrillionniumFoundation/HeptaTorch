"use strict";
function createMse126Binding(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const canon=v=>Array.isArray(v)?v.map(canon):(v&&typeof v==="object")?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 async function build(fixed,readWhole,capture){
  const checks=[],inputs=[],need=(v,l)=>{checks.push({label:l,passed:!!v});if(!v)throw Error(l);};
  async function read(p,l){const r=await readWhole(p,l);need(eq(id(r),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+l);inputs.push(pin(p));return r;}
  const oldRaw=await read(fixed.parent_binding,"complete original126 binding"),old=JSON.parse(oldRaw);
  const P=JSON.parse(await read(fixed.public_contract,"final public contract")),M=JSON.parse(await read(fixed.gate_interface,"final126 declaration interface"));
  const B={schema:M.schema_image_binding,status:M.binding_status,source_publication_commit:P.cumsum126_gate.source_publication_commit,
   source_contract:P.source_contract,native_contract:P.native_contract,public_contract:pin(fixed.public_contract),
   required_HIA_bodies:M.required_HIA_bodies,installed_roles:{},old_image_qualification_transferred:false};
  need(eq(P.source_contract,M.required_current_image.source_contract)&&eq(P.native_contract,M.required_current_image.native_contract)&&eq(P.cumsum126_gate.contract,M.gate_contract),"current source/native/public/gate exact joins");
  for(const role of M.installed_roles){const path=old.installed_roles[role].installed_path,p=P.installed_package[path];need(!!p,"complete installed role "+role);B.installed_roles[role]={installed_path:path,pin:p};}
  need(eq(Object.keys(B).sort(),M.binding_fields.slice().sort())&&Object.keys(B.installed_roles).length===5,"exact nine binding fields and five original installed roles");
  need(P.native_execution_enabled===false&&B.old_image_qualification_transferred===false,"binding grants no activation");
  const changes=[];for(const key of Object.keys(B))if(!eq(B[key],old[key]))changes.push({field:key,before:old[key],after:B[key]});
  const restored=JSON.parse(JSON.stringify(B));for(const e of changes.slice().reverse())restored[e.field]=e.before;
  need(eq(restored,old),"complete original binding inverse");
  const raw=JSON.stringify(B,null,2)+"\n",after={path:P.cumsum126_gate.image_binding_path,...id(raw)};
  const result={schema:"heptatorch.mse3991.exact126-image-binding-construction.v1",source_only:true,fixed,inputs,checks,check_count:checks.length,complete_before:oldRaw,complete_after:raw,complete_edits:changes,after,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
  const out=JSON.stringify(result,null,2)+"\n";if(capture)await capture("whole126-image-binding-before-return",out);return out;
 }return{build};
}