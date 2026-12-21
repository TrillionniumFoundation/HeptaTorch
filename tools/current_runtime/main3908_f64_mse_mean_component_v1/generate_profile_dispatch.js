"use strict";
function createMseF64DispatchComponent(U) {
 function one(raw,before,after,label){if(raw.split(before).length!==2)throw Error("unique whole edit "+label);const out=raw.replace(before,after);if(out.split(after).length!==2||out.replace(after,before)!==raw)throw Error("complete inverse "+label);return{after:out,edit:{before,after}};}
 function generate(input){
  if(input.schema!=="heptatorch.f64-mse.dispatch-input.v1"||input.source_only!==true||input.kind!==63292)throw Error("fixed dispatch SOURCE");
  const replacements=[];
  function apply(name,beforeLiteral,afterLiteral){
   const p=input.originals[name];if(!p||p.name!==name)throw Error("original "+name);
   const id=U.identity(p.body);if(id.bytes!==p.identity.bytes||id.sha256!==p.identity.sha256)throw Error("whole original identity "+name);
   const d=one(p.body,beforeLiteral,afterLiteral,name);
   replacements.push({name,before_location:p.location,complete_before:p.body,before_identity:id,complete_after:d.after,after_identity:U.identity(d.after),edits:[d.edit],whole_inverse_equal:true});
  }
  apply("f64ad_node_valid",
   "fn f64ad_node_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(start_s:mutbuf,start_node:u64)\n",
   "fn f64ad_node_valid(mse_s:mutbuf,mse_node:u64) -> (u64) effects(read,write,trap) entry(mse_dispatch)\n"+
   "block mse_dispatch(mse_s:mutbuf,mse_node:u64)\n"+
   "  mse_valid:u64 = call(mse_s,mse_node) {\"function\":\"mse_f64_v1_node_valid\"}\n"+
   "  mse_one:u64 = const() {\"value\":1}\n"+
   "  mse_ok:bool = compare.eq(mse_valid,mse_one)\n"+
   "  branch mse_ok mse_accept() start(mse_s,mse_node)\n"+
   "block mse_accept()\n"+
   "  mse_success:u64 = const() {\"value\":1}\n"+
   "  ret(mse_success)\n"+
   "block start(start_s:mutbuf,start_node:u64)\n");
  apply("f64ad_chain_check",
   "  branch v9 yes() binary_select(kind_s,kind_node,v4,v7)\nblock binary_select",
   "  branch v9 yes() mse_select(kind_s,kind_node,v4,v7)\n"+
   "block mse_select(ms:mutbuf,mn:u64,mp:u64,mo:u64)\n"+
   "  mse_tag:u64 = const() {\"value\":63292}\n"+
   "  mse_selected:bool = compare.eq(mo,mse_tag)\n"+
   "  branch mse_selected mse_check(ms,mn) binary_select(ms,mn,mp,mo)\n"+
   "block mse_check(mcs:mutbuf,mcn:u64)\n"+
   "  mse_checked:u64 = call(mcs,mcn) {\"function\":\"mse_f64_v1_preflight\"}\n"+
   "  ret(mse_checked)\n"+
   "block binary_select");
  apply("f64ad_backward",
   "  branch cdselected scan_flags(cds,cdn,cdseed,cdretain,cdp,cdbudget) sum_previous(cds,cdn,cdseed,cdretain)\nblock scan_flags",
   "  branch cdselected scan_flags(cds,cdn,cdseed,cdretain,cdp,cdbudget) mse_classify(cds,cdn,cdseed,cdretain,cdop)\n"+
   "block mse_classify(ms:mutbuf,mn:u64,mg:u64,mr:u64,mo:u64)\n"+
   "  mse_tag:u64 = const() {\"value\":63292}\n"+
   "  mse_selected:bool = compare.eq(mo,mse_tag)\n"+
   "  branch mse_selected mse_backward(ms,mn,mg,mr) sum_previous(ms,mn,mg,mr)\n"+
   "block mse_backward(mbs:mutbuf,mbn:u64,mbg:u64,mbr:u64)\n"+
   "  mse_result:u64 = call(mbs,mbn,mbg,mbr) {\"function\":\"mse_f64_v1_backward\"}\n"+
   "  ret(mse_result)\n"+
   "block scan_flags");
  apply("f64clonejoin_previous_backward",
   "  branch bias linear_f64_edge(cs,cn,cg,cr) scanpost_classify(cs,cn,cg,cr,cp,cc,co)\nblock scanpost_classify",
   "  branch bias linear_f64_edge(cs,cn,cg,cr) mse_classify(cs,cn,cg,cr,cp,cc,co)\n"+
   "block mse_classify(ms:mutbuf,mn:u64,mg:u64,mr:u64,mp:u64,mc:u64,mo:u64)\n"+
   "  mse_tag:u64 = const() {\"value\":63292}\n"+
   "  mse_selected:bool = compare.eq(mo,mse_tag)\n"+
   "  branch mse_selected mse_backward(ms,mn,mg,mr) scanpost_classify(ms,mn,mg,mr,mp,mc,mo)\n"+
   "block mse_backward(mbs:mutbuf,mbn:u64,mbg:u64,mbr:u64)\n"+
   "  mse_result:u64 = call(mbs,mbn,mbg,mbr) {\"function\":\"mse_f64_v1_backward\"}\n"+
   "  ret(mse_result)\n"+
   "block scanpost_classify");
  apply("typedclone2711_previous_tensor_row_release",
   "  supported_kind:bool = bool.or(scan_prior_supported,scan_selected)\n",
   "  mse_prior_supported:bool = bool.or(scan_prior_supported,scan_selected)\n"+
   "  mse_operation:u64 = const() {\"value\":63292}\n"+
   "  mse_selected:bool = compare.eq(v16,mse_operation)\n"+
   "  supported_kind:bool = bool.or(mse_prior_supported,mse_selected)\n");
  const hia="hia-asm.v1 hepta.hia.program.v8 mse_f64_mean_dispatch_v1\n"+replacements.map(r=>r.complete_after).join("");
  return JSON.stringify({schema:"heptatorch.f64-mse.dispatch-result.v1",source_only:true,kind:input.kind,parent_component:input.parent_component,core:input.core,replacements,hia,identity:U.identity(hia),additions:[],scope:{global_node:true,whole_two_parent_preflight:true,root_and_mid_unary_backward:true,held_tensor_release:true,original_non_mse_bodies_preserved_by_complete_inverse:true,public_opcode16:"UNCHANGED_PENDING_NATIVE_PROFILE",actual_CPython:false,actual_native:false,actual_Torch:false,full_module_graph:"PENDING_COMPLETE_COMPOSITION"}},null,2)+"\n";
 }
 return{generate};
}

"use strict";
function createMseF64ProfileDispatchComponent(U,Dispatch) {
 function identity(raw,p,label){const i=U.identity(raw);if(i.bytes!==p.bytes||i.sha256!==p.sha256)throw Error("whole identity "+label);return i;}
 function edit(raw,before,after,label){if(raw.split(before).length!==2)throw Error("unique literal "+label);const result=raw.replace(before,after);if(result.split(after).length!==2||result.replace(after,before)!==raw)throw Error("full inverse "+label);return{before,after,result};}
 function generate(input,coreRaw) {
  if(input.schema!=="heptatorch.f64-mse.profile-dispatch-input.v1"||input.source_only!==true)throw Error("fixed profile dispatch SOURCE");
  identity(coreRaw,input.core,"core");
  if(input.profile.profile_id!=="x86-avx2-f64-sum-ilp4-serial-v1"||input.profile.effective_sum_lanes!==4||input.profile.reference_threads!==1)throw Error("immutable profile");
  const originalDispatch=JSON.parse(Dispatch.generate(input.dispatch_input));
  const profile="fn mse_f64_v1_sum_profile_lanes() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  lanes:u64 = const() {\"value\":4}\n  ret(lanes)\nend\n";
  function full(name){const re=new RegExp("^fn "+name+"\\(","m"),m=re.exec(coreRaw);if(!m)throw Error("core function "+name);const end=coreRaw.indexOf("\nend\n",m.index);if(end<0)throw Error("core end");return coreRaw.slice(m.index,end+5);}
  const nodeBefore=full("mse_f64_v1_node_valid"),makeBefore=full("mse_f64_v1_make");
  const nodeEdit=edit(nodeBefore,
   "  v209:u64 = const() {\"value\":4}\n  v210:bool = compare.eq(v208,v209)\n  v211:u64 = const() {\"value\":8}\n  v212:bool = compare.eq(v208,v211)\n  v213:bool = bool.or(v210,v212)\n",
   "  v209:u64 = call() {\"function\":\"mse_f64_v1_sum_profile_lanes\"}\n  v213:bool = compare.eq(v208,v209)\n","node profile");
  const makeEdit=edit(makeBefore,
   "  v1:u64 = const() {\"value\":4}\n  v2:bool = compare.eq(a_lanes,v1)\n  v3:u64 = const() {\"value\":8}\n  v4:bool = compare.eq(a_lanes,v3)\n  v5:bool = bool.or(v2,v4)\n",
   "  v1:u64 = call() {\"function\":\"mse_f64_v1_sum_profile_lanes\"}\n  v5:bool = compare.eq(a_lanes,v1)\n","make profile");
  const mseOriginal=input.original_mse;identity(mseOriginal.body,mseOriginal.identity,"original mse");
  const before="fn mse(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64,v2:u64)\n";
  const after="fn mse(a_s:mutbuf,a_left:u64,a_right:u64) -> (u64) effects(read,write,trap) entry(mse_profile_start)\n"+
   "block mse_profile_start(a_s:mutbuf,a_left:u64,a_right:u64)\n"+
   "  left_live:u64 = call(a_s,a_left) {\"function\":\"valid\"}\n"+
   "  right_live:u64 = call(a_s,a_right) {\"function\":\"valid\"}\n"+
   "  zero:u64 = const() {\"value\":0}\n"+
   "  left_valid:bool = compare.ne(left_live,zero)\n"+
   "  right_valid:bool = compare.ne(right_live,zero)\n"+
   "  both_valid:bool = bool.and(left_valid,right_valid)\n"+
   "  branch both_valid mse_dtype(a_s,a_left,a_right) b0(a_s,a_left,a_right)\n"+
   "block mse_dtype(ds:mutbuf,dl:u64,dr:u64)\n"+
   "  left_dtype:u64 = call(ds,dl) {\"function\":\"tensor_dtype\"}\n"+
   "  right_dtype:u64 = call(ds,dr) {\"function\":\"tensor_dtype\"}\n"+
   "  f64:u64 = const() {\"value\":4}\n"+
   "  left_f64:bool = compare.eq(left_dtype,f64)\n"+
   "  right_f64:bool = compare.eq(right_dtype,f64)\n"+
   "  both_f64:bool = bool.and(left_f64,right_f64)\n"+
   "  branch both_f64 mse_profile(ds,dl,dr) b0(ds,dl,dr)\n"+
   "block mse_profile(ps:mutbuf,pl:u64,pr:u64)\n"+
   "  lanes:u64 = call() {\"function\":\"mse_f64_v1_sum_profile_lanes\"}\n"+
   "  result:u64 = call(ps,pl,pr,lanes) {\"function\":\"mse_f64_v1_make\"}\n"+
   "  ret(result)\n"+
   "block b0(v0:mutbuf,v1:u64,v2:u64)\n";
  const pub=edit(mseOriginal.body,before,after,"mse F64 profile branch");
  const replacements=[...originalDispatch.replacements,{name:"mse",before_location:mseOriginal.location,complete_before:mseOriginal.body,before_identity:mseOriginal.identity,complete_after:pub.result,after_identity:U.identity(pub.result),edits:[{before:pub.before,after:pub.after}],whole_inverse_equal:true}];
  const core_overlay=[["mse_f64_v1_node_valid",nodeBefore,nodeEdit],["mse_f64_v1_make",makeBefore,makeEdit]].map(([name,b,e])=>({name,before_component:input.core,complete_before:b,before_identity:U.identity(b),complete_after:e.result,after_identity:U.identity(e.result),edits:[{before:e.before,after:e.after}],whole_inverse_equal:true}));
  let core=coreRaw;for(const r of core_overlay){if(core.split(r.complete_before).length!==2)throw Error("whole core overlay "+r.name);core=core.replace(r.complete_before,r.complete_after);}core+=profile;
  const hia="hia-asm.v1 hepta.hia.program.v8 mse_f64_mean_profile_dispatch_v1\n"+replacements.map(x=>x.complete_after).join("")+core_overlay.map(x=>x.complete_after).join("")+profile;
  return JSON.stringify({schema:"heptatorch.f64-mse.profile-dispatch-result.v1",source_only:true,profile:input.profile,parent_component:input.dispatch_input.parent_component,core_before:input.core,core_after_identity:U.identity(core),core_overlay,replacements,additions:[{name:"mse_f64_v1_sum_profile_lanes",body:profile,identity:U.identity(profile)}],hia,identity:U.identity(hia),scope:{actual_CPython:false,actual_native:false,actual_Torch:false,public_HIA_mse:"EXACT_F32_FALLBACK_AND_PROFILE_BOUND_F64_CANDIDATE",public_Runtime:"UNCHANGED_PENDING_SUCCESSOR",reference_and_native_profile_admission:"PENDING_ACTUAL_BUILD_AND_FIXED_WHEEL_VALIDATION",full_module_graph:"PENDING_COMPLETE_COMPOSITION"}},null,2)+"\n";
 }
 return{generate};
}
