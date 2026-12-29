function composeHighComplex196(input,byteTools){
 const B=byteTools,need=(v,m)=>{if(!v)throw Error(m);},S=JSON.parse(input.SPEC38),C=JSON.parse(input.CURRENT38),I=JSON.parse(input.BF27_INDEX);
 const from=JSON.parse(JSON.stringify(C)),donor=[];
 const pinEqual=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const expectedInputs={"SPEC38":{"bytes":1170396,"sha256":"71818e9d2fdb0ea6c07e2c12d02ceebc318de2256fe4183eb016fb8d81f1d06d"},"CURRENT38":{"bytes":580908,"sha256":"81d690605b96cba128fc70a16640209a2ca5666b97e849ec3f1792322a93d5ff"},"BF27_INDEX":{"bytes":39023,"sha256":"bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452"},"COMPLEX_FILL":{"bytes":21856,"sha256":"7d1f0a8c463f1d038d9d517ca937e5a0d0b98406a0f49b217f9204774b3f7d5c"},"HALF_AUDIT":{"bytes":17290,"sha256":"66e952508ce88e5b73e0e69e8b8c73ce52d1a90677414964018b04be5425e3ce"},"NOGRAD":{"bytes":26982,"sha256":"f6db182083e31dff4fab1b0c98dab1429b30fd83a094c2390de4888cdd6151e4"},"PARENT666E_INDEX":{"bytes":37566,"sha256":"666e1227154444a3c0895daee52dfc838afaca19edb6b2dc692f69846c16ca6a"},"BF27_STRUCTURE_REPORT":{"bytes":62892,"sha256":"67f6bccf0b940ab2a4febb8fa3ce9f4761668cecc0aa6a0108436da4cd646160"}};
 for(const [key,expected]of Object.entries(expectedInputs))need(typeof input[key]==="string"&&pinEqual(B.pin(input[key]),expected),"fixed complete input "+key);
 const oldI=JSON.parse(input.PARENT666E_INDEX),structureR=JSON.parse(input.BF27_STRUCTURE_REPORT),memberChanges=[];
 need(pinEqual(C.parent_index,B.pin(input.PARENT666E_INDEX)),"current38 fixed old parent");
 for(const [g,count]of [["source82",82],["client14",14],["canonical_client14",14]]){need(Object.keys(oldI[g]).length===count&&Object.keys(I[g]).length===count&&Object.keys(oldI[g]).join("\n")===Object.keys(I[g]).join("\n"),"all original110 group members");for(const[n,r]of Object.entries(oldI[g]))if(!pinEqual(r,I[g][n]))memberChanges.push(g+"/"+n);}
 const expectedMemberChanges=["source82/tools/current_runtime/source/manifest.json","source82/tools/current_runtime/source/runtime.hepta","source82/tools/current_runtime/source/units/resize_inplace_storage_v1.hepta","source82/tools/current_runtime/source/units/scan3920v1_11.hepta"];
 need(JSON.stringify(memberChanges)===JSON.stringify(expectedMemberChanges),"exact bf27 four-member parent delta");
 need(structureR.status==="PASS_COMPLEX_RANKN_FILL_COMPLETE110_ORIGINAL64_14_SSA_DECLARATIONS_CFG_STRUCTURE_ONLY"&&pinEqual(structureR.source_index,B.pin(input.BF27_INDEX))&&structureR.whole110_inverse_checked===true&&structureR.all28_clients_unchanged===true,"reported exact parent structure binding");
 need(I.unit_count===64&&Object.keys(I.limits).length===14&&I.limits.image_bytes===16777216,"original limits");

 function replace(t,b,a,label){need(b.length>0&&t.split(b).length===2,"unique before "+label);const offset=t.indexOf(b),after=t.slice(0,offset)+a+t.slice(offset+b.length);need(after.slice(offset,offset+a.length)===a,"span post "+label);need(after.slice(0,offset)+b+after.slice(offset+a.length)===t,"span inverse "+label);return {text:after,edit:{before:b,after:a,offset,before_pin:B.pin(b),after_pin:B.pin(a),reason:label}};}
 function specCheck(f,label){need(pinEqual(B.pin(f.before.text),f.before)&&pinEqual(B.pin(f.after.text),f.after),"complete input endpoints "+label);let t=f.before.text,steps=[];for(let j=0;j<f.exact_edits.length;j++){const e=f.exact_edits[j],r=replace(t,e.before,e.after,label+" donor "+j);t=r.text;steps.push(r.edit);}need(t===f.after.text,"complete donor after "+label);for(const e of [...steps].reverse()){need(t.slice(e.offset,e.offset+e.after.length)===e.after,"donor inverse span");t=t.slice(0,e.offset)+e.before+t.slice(e.offset+e.after.length);}need(t===f.before.text,"complete donor inverse "+label);return steps;}
 for(const [name,f]of Object.entries(S.functions))specCheck(f,name);
 for(const [name,f]of Object.entries(S.clients))specCheck(f,name);
 for(const key of ["COMPLEX_FILL","HALF_AUDIT","NOGRAD"]){const p=JSON.parse(input[key]);need(from.functions[p.function].before.text===p.before.text,"current parent fill donor "+p.function);specCheck({...p,exact_edits:p.edits},p.function+" fill");from.functions[p.function].before=p.after;donor.push({function:p.function,before:{bytes:p.before.bytes,sha256:p.before.sha256},after:{bytes:p.after.bytes,sha256:p.after.sha256}});}
 const ranges={
  "rankn_to_copy_tensor/0":["hho_cs","castad_cs_dtype","c32_cast_source_prior"],
  "rankn_to_copy_tensor/1":["hho_co_source","hho_co_dtype","c32_cast_options_prior"],
  "rankn_to_copy_tensor/2":["hho_rg_source","hho_rg_source_dtype","c32_cast_record_prior"],
  "rankn_cast_ad_header_r46_v1/0":["hho_cp","cp_dtype","c32_cast_parent_prior"],
  "normalization_cast_selected_r46_v1/0":["hho_if","hho_if_dtype","c32_identity_prior"],
  "rankn_views_tensor/0":["hho_cfs","cfs_dtype","c32_view_source_prior"],
  "rankn_views_tensor/1":["hho_ces","ces_dtype","c32_view_edge_prior"],
  "normalization_cast_backward_r46_v1/0":["hho_bf","hho_bf_dtype","c32_backward_prior"]
 };
 function rangeEdit(spec,label){const[p,d,v]=spec;const before=`  ${p}_six:u64 = const() {"value":6}\n  ${p}_f16:bool = compare.eq(${d},${p}_five)\n  ${p}_bf16:bool = compare.eq(${d},${p}_six)\n  ${v}:bool = bool.or(${p}_f16,${p}_bf16)\n`,after=`  ${p}_six:u64 = const() {"value":8}\n  ${p}_f16:bool = compare.ge(${d},${p}_five)\n  ${p}_bf16:bool = compare.le(${d},${p}_six)\n  ${v}:bool = bool.and(${p}_f16,${p}_bf16)\n`;return {before,after,reason:"Extend the existing 5/6 subpredicate to 5..8; preserve the separate current C32 branch. "+label};}
 const functions={},changes=[],allEdits=[];
 for(const[name,f]of Object.entries(S.functions)){
  const base=from.functions[name],before=base.before.text;let t=before;const edits=[];
  need(pinEqual(B.pin(before),base.before),"complete current before "+name);
  for(let j=0;j<f.exact_edits.length;j++){
   const original=f.exact_edits[j],key=name+"/"+j;let e={...original,reason:"Original SPEC38 exact span; surrounding current code retained."};
   if(ranges[key])e=rangeEdit(ranges[key],key);
   else if(["ranknf64suffix_geometry","strided60015_gradient_structure","u1542_rankn_adview_geometry_valid"].includes(name)){
    const declaration="  v364:bool = bool.or(c32_geometry_prior,c32_geometry_new)\n";
    e={before:declaration+"  branch v364 g365(s_data,node_data,p_data,rank_data,v359) bad()\n",after:declaration+original.after.slice(original.after.indexOf("\n")+1),reason:"Union high-rank wide-complex geometry with the complete current C32 predicate."};
   }else if(name==="native_half_owned_graph_type_admit_r47_v1"){
    e={before:"  high_half_node:bool = bool.and(c32_high_leaf_type,high_leaf_view)\n",after:"  hc196_high_source:bool = bool.or(c32_high_leaf_type,high_complex_pair)\n  high_half_node:bool = bool.and(hc196_high_source,high_leaf_view)\n",reason:"Keep the current C32/half leaf-view family and add only the existing wide-complex pair."};
   }else if(name==="capacity_graph_classification_shared_r46_v1"){
    e={before:"  c32_class_high_named:bool = bool.and(c32_class_type,high_gcl_named_rank)\n",after:"  hc196_class_named_type:bool = bool.or(c32_class_type,cad_class_complex)\n  c32_class_high_named:bool = bool.and(hc196_class_named_type,high_gcl_named_rank)\n",reason:"Preserve current C32 and existing inline complex classification; add 7/8 only on the existing bounded high named-view route."};
   }else if(name==="f32_grad_fill_previous_tensor_v1"&&j===1){
    const branch="  branch rw_invalid b3(rws) b4(rws,rwn,rww,rwg,rwp,rwd,rw_width,high_rw_preflight)\n";
    e={before:branch,after:original.after.slice(original.after.indexOf("\n")+1),reason:"Keep the current C32 preflight union and add the original FP8 oversize rejection before the same write path."};
   }
   const r=replace(t,e.before,e.after,name+" edit "+j);r.edit.reason=e.reason;edits.push(r.edit);t=r.text;
  }
  if(name==="native_f32_nograd_fill_admit_v1"){
   const r=replace(t,"  hf_half_leaf:bool = bool.and(hf_typed,hf_leaf)\n","  hf_half_leaf:bool = bool.and(hc196_hforiginal,hf_leaf)\n","Keep tracked high-rank leaves limited to 5/6/13; allow 14..17 only on the existing cast-kind43 route.");
   edits.push(r.edit);t=r.text;
  }
  let inv=t;for(const e of [...edits].reverse()){need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse span "+name);inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);}need(inv===before,"whole current inverse "+name);
  const calls=x=>Array.from(x.matchAll(/\{"function":"([^"]+)"\}/g),m=>m[1]),oldCalls=calls(before),newCalls=calls(t);
  const oldBlocks=(before.match(/^block /gm)||[]).length,newBlocks=(t.match(/^block /gm)||[]).length,oldInstructions=(before.match(/^  [A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+ = /gm)||[]).length,newInstructions=(t.match(/^  [A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+ = /gm)||[]).length;
  need(t.split("\n")[0]===before.split("\n")[0],"signature ABI/effects unchanged "+name);
  functions[name]={before:{...B.pin(before),text:before},after:{...B.pin(t),text:t},owner:base.owner,parent_owner:I.source82[base.owner],exact_edits:edits,source_spec_before:{bytes:f.before.bytes,sha256:f.before.sha256},source_spec_after:{bytes:f.after.bytes,sha256:f.after.sha256},calls_before:oldCalls,calls_after:newCalls,added_callee_symbols:[...new Set(newCalls)].filter(n=>!oldCalls.includes(n)),removed_callee_symbols:[...new Set(oldCalls)].filter(n=>!newCalls.includes(n)),instructions_delta:newInstructions-oldInstructions,blocks_delta:newBlocks-oldBlocks,whole_forward_and_inverse:true};
  changes.push({function:name,before:B.pin(before),after:B.pin(t),owner:base.owner,edits:edits.length,instructions_delta:newInstructions-oldInstructions,blocks_delta:newBlocks-oldBlocks,new_callee_symbols:functions[name].added_callee_symbols});
 }
 const clients={};
 for(const [name,c]of Object.entries(from.clients)){
  const [g,...rest]=name.split("/"),n=rest.join("/");need(I[g][n].sha256===c.before.sha256,"current client parent pin "+name);
  const before=c.before.text,oldLine="    if requires_grad and dtype.value not in (0, 4, 5, 6, 13):\n",newLine="    if requires_grad and dtype.value not in (0, 4, 5, 6, 7, 8, 13):\n",r=replace(before,oldLine,newLine,"Preserve current C32 literal admission and add 7/8.");
  clients[name]={input:I[g][n],before:{...B.pin(before),text:before},after:{...B.pin(r.text),text:r.text},exact_edits:[r.edit],whole_forward_and_inverse:true};
 }
 need(Object.keys(functions).length===38&&Object.keys(clients).length===2,"fixed composition population");
 return {schema:"r47.highcomplex196.on-bf27-composition.v1",complete_input_pins:expectedInputs,base_derivation:{memberChanges,current38_donor_inputs_verified:true,three_fill_inverse_replayed:true,reported_parent_structure_reused:true,physical_inputs_reread_here:false},parent_source_index:{...B.pin(input.BF27_INDEX),git_blob:"808b3fcca7a15f5406d5cbaf5805012bb102d2c8"},parent_runtime:I.source82["tools/current_runtime/source/runtime.hepta"],source_spec:{...B.pin(input.SPEC38),git_blob:"d4ba32a771953e8d35af0131c04ec7bbbb7fdec8"},current38:{...B.pin(input.CURRENT38),git_blob:"9ef56de79ca8d845d2500dec2e06712d6356e54f"},fill_parent_deltas:donor,functions,clients,changes,original_reference_records:S.original_records,scope:"Source composition and complete function/client inverses only. No aggregate/physical integration, whole SSA/CFG, compiler, model, SOURCE, Owner or native execution occurs here.",qualifications:{structure:null,model:null,SOURCE:null,cold:null,native:null,Owner:null,original196:null},new_functions:[],new_physical_units:[],original_limits:I.limits};
}