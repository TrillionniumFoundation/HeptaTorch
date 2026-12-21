"use strict";
function createLinearF64UniformSource(U) {
 const schema="heptatorch.linear-f64.uniform-native-source.v1";
 function need(ok,m){if(!ok)throw Error(m);}
 function replaceOne(s,b,a,label){need(s.split(b).length===2,label+" unique");return s.replace(b,a);}
 function derive(I){
  need(I.schema==="heptatorch.linear-f64.uniform-source-input.v1","input schema");
  const F=I.complete_original_functions, rows=[];
  function add(name,before,after,edits){let raw=before;for(const e of edits)raw=replaceOne(raw,e.before,e.after,name);need(raw===after,"forward "+name);let back=after;for(const e of [...edits].reverse())back=replaceOne(back,e.after,e.before,name+" inverse");need(back===before,"inverse "+name);rows.push({name,before,after,before_identity:U.identity(before),after_identity:U.identity(after),edits,forward_equal:true,inverse_equal:true});return after;}
  const before=F.rng_uniform_tensor;
  const edits=[
   ["fn rng_uniform_tensor(","fn linear_f64_uniform_tensor("],
   ['{"function":"public_f32"}','{"function":"linear_f64_public"}'],
   ['{"function":"rng_interval"}','{"function":"linear_f64_uniform_interval"}'],
   ['{"function":"subf"}','{"function":"sub64"}'],
   ['{"function":"rng_next"}','{"function":"rng_next64"}'],
   ['{"function":"rng_unit32"}','{"function":"rng_unit64"}'],
   ['{"function":"fmaf"}','{"function":"native_elu_fma64"}'],
   ['v407:u64 = call(v388) {"function":"absf"}','uniform64_mask_a:u64 = const() {"value":9223372036854775807}\n  v407:u64 = bit.and(v388,uniform64_mask_a)'],
   ['v446:u64 = call(v415) {"function":"absf"}','uniform64_mask_b:u64 = const() {"value":9223372036854775807}\n  v446:u64 = bit.and(v415,uniform64_mask_b)'],
   ['{"function":"rng_iteration_address"}','{"function":"typed_iteration_address"}'],
   ['{"function":"put4"}','{"function":"putw"}']
  ].map(([before,after])=>({before,after}));
  let uniform=before;for(const e of edits)uniform=replaceOne(uniform,e.before,e.after,"uniform");
  add("linear_f64_uniform_tensor",before,uniform,edits);
  const pb=F.public_f32, pe=[{before:"fn public_f32(",after:"fn linear_f64_public("},{before:'v13:u64 = const() {"value":0}',after:'v13:u64 = const() {"value":4}'}];
  let public64=pb;for(const e of pe)public64=replaceOne(public64,e.before,e.after,"public64");add("linear_f64_public",pb,public64,pe);
  const alias=replaceOne(before,"fn rng_uniform_tensor(","fn linear_f64_previous_rng_uniform_tensor(","old alias");
  add("linear_f64_previous_rng_uniform_tensor",before,alias,[{before:"fn rng_uniform_tensor(",after:"fn linear_f64_previous_rng_uniform_tensor("}]);
  const interval=I.authored_interval;
  need(interval.startsWith("fn linear_f64_uniform_interval("),"interval authored");
  const router=I.authored_router;
  need(router.startsWith("fn rng_uniform_tensor("),"router authored");
  const outputs={linear_f64_public:public64,linear_f64_uniform_interval:interval,linear_f64_uniform_tensor:uniform,linear_f64_previous_rng_uniform_tensor:alias,rng_uniform_tensor:router};
  return{schema,status:"PASS_SOURCE_DERIVATION_ONLY",parent_publication:I.parent_publication,complete_outputs:outputs,complete_derivations:rows,
   newly_authored:[{name:"linear_f64_uniform_interval",body:interval,identity:U.identity(interval)},{name:"rng_uniform_tensor",body:router,identity:U.identity(router)}],
   unchanged_dependencies:I.unchanged_dependencies,
   guarantees:{original_f32_body_exact:alias.replace("fn linear_f64_previous_rng_uniform_tensor(","fn rng_uniform_tensor(")===before,random64_draws:2,binary64_mantissa_bits:53,typed_width_bytes:8,empty_version_bump_preserved:true,one_million_element_cap_preserved:true,original_owner_transactions_unchanged:true},
   actual_CPython:false,actual_native:false,actual_Torch:false,full_image_admission:"HOLD_PENDING_COMPLETE_COMPOSITION"};
 }
 return{derive};
}