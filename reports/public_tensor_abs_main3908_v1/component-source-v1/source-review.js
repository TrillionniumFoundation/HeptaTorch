function reviewAbsoluteValueComponent(input, U) {
 const checks=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 function same(a,b){
  if(typeof a!==typeof b)return false;
  if(typeof a==="number")return Object.is(a,b);
  if(a===null||b===null||typeof a!=="object")return a===b;
  if(Array.isArray(a)!==Array.isArray(b))return false;
  const ka=Object.keys(a),kb=Object.keys(b);
  return ka.length===kb.length&&ka.every((k,i)=>k===kb[i]&&same(a[k],b[k]));
 }
 function exact(raw,pin,label){const p=U.identity(raw);need(p.bytes===pin.bytes&&p.sha256===pin.sha256,label);}
 const {before,after,evidence}=input;
 for(const key of ["API","profile","fixture"]){
  exact(before[key].raw,before[key].pin,"complete before "+key);
  exact(after[key].raw,after[key].pin,"complete after "+key);
 }
 const d=JSON.parse(input.API_derivation),fledger=JSON.parse(input.fixture_derivation);
 need(d.API===after.API.raw&&d.profile===after.profile.raw,"complete API/profile derivation outputs");
 need(d.complete_profile_before===before.profile.raw&&d.complete_profile_after===after.profile.raw,"complete profile ledger");
 need(d.complete_edits.length===5,"five explicit Python edits");
 let forward=before.API.raw;
 for(const [i,r]of d.complete_edits.entries()){
  need(forward.slice(r.offset,r.offset+r.before.length)===r.before,"forward exact span "+i);
  forward=forward.slice(0,r.offset)+r.after+forward.slice(r.offset+r.before.length);
 }
 need(forward===after.API.raw,"whole API forward");
 let reverse=after.API.raw;
 for(const [i,r]of [...d.complete_edits].reverse().entries()){
  need(reverse.slice(r.offset,r.offset+r.after.length)===r.after,"reverse exact span "+i);
  reverse=reverse.slice(0,r.offset)+r.before+reverse.slice(r.offset+r.after.length);
 }
 need(reverse===before.API.raw,"whole API reverse");
 function methods(raw){
  const classes=[...raw.matchAll(/^class (Tensor|Runtime):$/gm)],out=new Map();
  need(classes.length===2,"two public classes");
  for(let i=0;i<classes.length;i++){
   const start=classes[i].index;
   let end=i+1<classes.length?classes[i+1].index:raw.length;
   const global=raw.slice(start).search(/\n(?:def |class (?!Tensor:|Runtime:))/);
   if(global>=0)end=Math.min(end,start+global+1);
   const body=raw.slice(start,end),defs=[...body.matchAll(/^    def ([A-Za-z0-9_]+)\(/gm)],counts=new Map();
   for(let j=0;j<defs.length;j++){
    const name=defs[j][1],n=counts.get(name)||0;counts.set(name,n+1);
    out.set(classes[i][1]+"."+name+"#"+n,body.slice(defs[j].index,j+1<defs.length?defs[j+1].index:body.length));
   }
  }return out;
 }
 const old=methods(before.API.raw),now=methods(after.API.raw);
 for(const [name,body]of old)need(now.get(name)===body,"unchanged whole method "+name);
 const added=[...now.keys()].filter(n=>!old.has(n));
 need(same(added,["Tensor.abs#0","Tensor.__abs__#0","Runtime._abs#0"]),"exact new public/operator/runtime methods");
 need(now.get("Runtime._abs#0")===old.get("Runtime._neg#0").replace("def _neg(","def _abs(")
  .replace("[(3, 6, value._handle)]","[(3, 26, value._handle)]")
  .replace("neg metadata failure cleanup: ","abs metadata failure cleanup: "),"complete lock/Owner/adopt/cleanup inherited");
 need(now.get("Tensor.__abs__#0")==="    def __abs__(self):\n        return self.abs()\n\n","operator delegates to native method");
 const bp=JSON.parse(before.profile.raw),ap=JSON.parse(after.profile.raw),ext=ap.absolute_value_extension;
 for(const key of ["source","native","Owner","helper_sources","negation_extension"])
  need(same(ap[key],bp[key]),"unchanged whole profile field "+key);
 need(same(ap.autograd_contract.created_node_operations,bp.autograd_contract.created_node_operations.concat(54)),"graph kind54, not request operation26");
 need(same(ap.autograd_contract.ordinary_operations,bp.autograd_contract.ordinary_operations.concat("abs")),"one ordinary operation added");
 need(same(ext.request,[3,26])&&ext.created_graph_kind===54,"wire opcode/operation distinct from graph kind");
 need(ext.geometry.contiguous===true&&ext.geometry.storage_offset===0&&ext.geometry.refusal_status===7,"original native geometry rejection");
 need(ext.first_order_only&&ext.abs_results_not_matmul_operands&&ext.abs_results_not_new_retain_grad_targets,"existing selected domains");
 need(ext.Python_gradient_math===false&&ext.actual_native_executed===false&&ext.actual_reference_executed===false,"no invented execution");
 const restored=JSON.parse(after.profile.raw);delete restored.domain.abs;delete restored.absolute_value_extension;
 restored.autograd_contract.ordinary_operations.pop();restored.autograd_contract.created_node_operations.pop();
 restored.autograd_contract.metadata_dtype_origin=bp.autograd_contract.metadata_dtype_origin;
 need(JSON.stringify(restored,null,2)+"\n"===before.profile.raw,"whole profile reverse");
 const bf=JSON.parse(before.fixture.raw),af=JSON.parse(after.fixture.raw);
 need(fledger.complete_fixture_before===before.fixture.raw&&fledger.complete_fixture_after===after.fixture.raw&&fledger.whole_fixture_inverse,"whole fixture derivation");
 need(bf.cases.length===40&&af.cases.length===48,"40 old plus eight abs cases");
 for(let i=0;i<40;i++)need(same(bf.cases[i],af.cases[i]),"old complete case and signed-zero tokens "+i);
 for(const k of Object.keys(bf).filter(k=>!["cases","host_rejections"].includes(k)))need(same(bf[k],af[k]),"old fixture field "+k);
 need(same(bf.host_rejections,af.host_rejections.slice(0,18)),"all original host refusals");
 need(same(af.host_rejections.slice(18),[{name:"closed_abs_method",type:"RuntimeError"},{name:"closed_abs_operator",type:"RuntimeError"}]),"two closed-input boundaries only");
 need(same(bf.cases.flatMap(c=>c.actions).filter(a=>"native_status"in a),af.cases.flatMap(c=>c.actions).filter(a=>"native_status"in a)),"all original native refusal actions");
 exact(input.baseline.raw,input.baseline.pin,"whole original baseline");
 need(JSON.parse(input.baseline.raw).cases.length===8,"eight baseline objects unchanged");
 need(same(fledger.counts,{cases:48,actions:608,captures:334,host_rejections:20,native_refusals:6,new_cases:8,new_actions:100,new_captures:57}),"complete fixture counts");
 const cases=af.cases.slice(40),actions=cases.flatMap(c=>c.actions),z=cases[1];
 need(actions.length===100,"complete new100 actions");
 need(Object.is(z.actions[0].values[0],0)&&Object.is(z.actions[0].values[1],-0)&&Object.is(z.actions[0].values[3],-0),"both input zero signs");
 need(z.actions[2].values.slice(0,4).join(",")==="1,-1,-3,4"&&Object.is(z.actions[2].values[9],-0),"signed upstream seeds");
 need(Object.is(z.actions[4].expected.values[0],0)&&Object.is(z.actions[4].expected.values[1],-0)&&Object.is(z.actions[4].expected.values[2],-0),"unmodified zero-point gradient expectations");
 for(const [ci,c]of cases.entries())for(const [ai,a]of c.actions.entries()){
  if(a.op==="abs")need(["method","operator"].includes(a.method),"explicit abs spelling "+ci+"/"+ai);
  if(a.expected&&a.expected.values.some(v=>v===0)){
   const bytes=new Uint8Array(a.expected.values.length*4),view=new DataView(bytes.buffer);
   a.expected.values.forEach((v,i)=>view.setFloat32(4*i,v,true));
   need(a.expected.values_binary32_hex===[...bytes].map(v=>v.toString(16).padStart(2,"0")).join(""),"exact complete zero bytes "+ci+"/"+ai);
  }
 }
 for(const op of ["forget","collect","retain_grad","clear"])need(actions.some(a=>a.op===op),"new native lifecycle fixture action "+op);
 need(actions.some(a=>a.op==="backward"&&a.retain_graph),"shared repeated backward accumulation");
 need(actions.some(a=>a.op==="create"&&a.values.length===0),"empty case");
 need(actions.some(a=>a.op==="abs"&&!a.expected.requires_grad),"untracked case");

 need(evidence.schema==="heptatorch.public.tensor-main3908.abs-complete-selected-source.v1","selected HIA schema");
 for(const key of ["source","native","Owner"])need(same(evidence[key],bp[key]),"fixed actual profile "+key);
 const functions=new Map();
 for(const row of evidence.complete_selected_functions){
  need(!functions.has(row.name),"unique selected body "+row.name);exact(row.body,row,"whole body "+row.name);
  const h=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(row.body);
  need(h&&h[1]===row.name&&row.body.endsWith("\nend\n"),"whole typed function "+row.name);
  const ABI=[h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];
  need(same(ABI,row.ABI),"all ABI tokens "+row.name);
  const calls=[...row.body.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]),counts=new Map();
  for(const name of calls)counts.set(name,(counts.get(name)||0)+1);
  need(same([...new Set(calls)].sort(),row.callees)&&same([...counts].sort((a,b)=>a[0].localeCompare(b[0])),row.complete_callee_multiplicities),"all original call names/counts "+row.name);
  functions.set(row.name,row);
 }
 need(functions.size===92&&evidence.complete_selected_module_origins.length===21,"bounded actual92 bodies/21 modules");
 for(const [route,names]of Object.entries(evidence.complete_routes))
  for(let i=0;i+1<names.length;i++)need(functions.get(names[i]).callees.includes(names[i+1]),"actual "+route+" edge "+i);
 const outside=[...new Set([...functions.values()].flatMap(r=>r.callees).filter(n=>!functions.has(n)))].sort();
 need(same(outside,evidence.complete_unexpanded_callee_boundary)&&outside.length===203,"all203 transitive boundary names retained");
 need(evidence.scope.complete_dependency_closure_claimed===false,"no whole dependency closure claim");
 function contains(name,snippets){const body=functions.get(name).body;for(const [i,s]of snippets.entries())need(body.includes(s),name+" exact predicate "+i);}
 contains("half_sign_previous_unary",['absc_code:u64 = const() {"value":26}','absc_is32:bool = compare.eq(absc_dtype,absc_zero)','branch absc_is32 abs_common_f32','{"function":"opt_in_abs_f32"}']);
 contains("opt_in_abs_f32",['offset_at:u64 = const() {"value":232}','offset_ok:bool = compare.eq(offset,zerot)','contiguous:bool = compare.eq(stride_ok,onet)','admitted:bool = bool.and(offset_ok,contiguous)','codeu:u64 = const() {"value":7}','call(sa,rank,shape,grad) {"function":"tnew"}','branch ngd plain(yd) record_abs(sd,xd,yd,zd)','graph_op:u64 = const() {"value":54}','call(sr,yr,graph_op,xr,zr) {"function":"record"}']);
 contains("opt_in_word_abs_f32",['code:u64 = const() {"value":26}','signless:u64 = const() {"value":2147483647}','out:u64 = bit.and(wm,signless)']);
 contains("leaky_relu_previous_apply_node",['abs_graph_op:u64 = const() {"value":54}','is_abs:bool = compare.eq(v5,abs_graph_op)','branch aas abs_backward','{"function":"opt_in_abs_f32_backward"}']);
 contains("opt_in_abs_f32_backward",['parentoff:u64 = const() {"value":48}','slot:u64 = const() {"value":160}','call(se,xe,ie) {"function":"tget"}','call(g,x) {"function":"opt_in_abs_f32_gradient_word"}','call(se,xe,ie,contribution) {"function":"gadd"}']);
 contains("opt_in_abs_f32_gradient_word",['x_zero:bool = compare.eq(mx,zero)','branch zero_sign zero_product','signed_zero_word:u64 = bit.and(gs,zero_sign_mask)','product_word:u64 = bit.xor(gp,product_sign)','gx_nan:bool = compare.gt(mg,inf)','indefinite_word:u64 = const() {"value":4290772992}']);
 contains("record_body",['abs_graph_op:u64 = const() {"value":54}','abs_saves_input:bool = compare.eq(v357,abs_graph_op)','unary_saves_input:bool = bool.or(square_saves_input,abs_saves_input)','{"function":"saved_create"}','{"function":"node_retain"}']);
 contains("release_backward_saved_body",['{"function":"saved_release"}','v3:u64 = const() {"value":280}']);
 contains("saved_create",['{"function":"so_storage_retain"}','{"function":"so_version_retain"}','{"function":"tversion"}']);
 contains("saved_release",['{"function":"so_version_release"}','{"function":"so_storage_release"}','{"function":"so_slot_drop"}']);
 contains("incoming_gadd",['branch v143 b13(','v169:u64 = call(v144,v152,v148) {"function":"put4"}']);
 need(input.complete_module_bindings.length===21,"all21 original whole modules checked");
 let bound=0;
 for(const row of input.complete_module_bindings){
  const p=evidence.complete_selected_module_origins.find(x=>x.path===row.path);
  need(p&&same(row.pin,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"original whole module "+row.path);
  const names=evidence.complete_selected_functions.filter(x=>x.module===row.path).map(x=>x.name);
  need(same(names,row.complete_verified_function_names)&&row.all_original_spans_equal===true,"all selected original spans "+row.path);
  bound+=names.length;
 }
 need(bound===92,"every selected full body bound");
 for(const key of ["Python_executed","native_executed","Torch_executed","refs_written"])need(input.execution[key]===false,"execution boundary "+key);
 return {schema:"heptatorch.public.tensor-main3908.abs-component-source-review.v1",status:"PASS_FINITE_ABS_COMPONENT_SOURCE_ONLY",
  checks:checks.length,complete_checks:checks,complete_afterimages:{API:U.identity(after.API.raw),profile:U.identity(after.profile.raw),fixture:U.identity(after.fixture.raw)},
  preserved_complete_methods:old.size,new_complete_methods:added,fixture_counts:fledger.counts,selected_HIA_bodies:92,original_HIA_modules:21,unexpanded_callees:203,
  original_40_cases_and_8_baseline_unchanged:true,original_native_refusals_unchanged:true,
  Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
  reference_workflow_contract_integration:"PENDING_SEPARATE_EXPLICIT_MERGE",
  actual_signed_zero_reference_and_native:"HOLD",full_frontend_qualified:false};
}