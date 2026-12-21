"use strict";
function reviewTypedViewCumsumMergeControls(I,R,M,T,patchRaw,patchPin,captureOriginal) {
 const checks=[],cases=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={complete_checks:checks,complete_cases:cases};throw e;}}
 function defs(raw){const p="hia-asm.v1 hepta.hia.program.v8 controls\n",whole=p+raw;return Object.fromEntries(T.parse(whole,false).rows.map(r=>[r.name,T.body(whole,r)]));}
 const P=JSON.parse(patchRaw),bound=M.bindPatch(patchRaw,patchPin),baseline=defs(R.f64_candidates),typed=JSON.parse(R.typed_unit_derivation);
 baseline.optimizer_state60202_command=typed.body_derivation.after;
 for(const r of P.replacements)baseline[r.name]=r.unified_before;
 const component=JSON.parse(R.cumsum_component),untouched=component.complete_original_definitions.find(r=>r.name==="publiccumsum3595_float_tensor");
 need(!!untouched,"real unlisted original forward function supplied");baseline[untouched.name]=untouched.raw;
 const baselineRaw=JSON.stringify(baseline);
 const plus=bound.apply(baseline),minus=bound.reverse(plus.functions),again=bound.apply(minus.functions);
 need(JSON.stringify(baseline)===baselineRaw,"forward merge does not mutate supplied map");
 need(JSON.stringify(minus.functions)===baselineRaw,"complete inverse restores all 42 selected original definitions");
 need(JSON.stringify(again.functions)===JSON.stringify(plus.functions),"explicit inverse followed by fresh pure composition is deterministic");
 need(plus.functions[untouched.name]===untouched.raw,"real unlisted cumsum forward body remains byte exact");
 need(plus.proof.input_definitions===42&&plus.proof.output_definitions===46,"42 bounded actual functions plus four helpers; no full-image count");
 for(const r of P.protected_functions)need(plus.functions[r.name]===baseline[r.name],"whole protected body not overwritten "+r.name);
 function reject(label,mutation,invoke,extra) {
  let threw=false,error,returned;
  try{returned=invoke();}catch(e){threw=true;error=e;}
  const complete={label,scope:"EXPLICIT_NON_NATIVE_SOURCE_ONLY",mutation,returned_present:!threw,complete_original_return:threw?null:returned,thrown_present:threw,complete_original_throw:threw?{name:error?.name,message:error?.message,stack:error?.stack}:null,extra:extra?extra():null};
  cases.push(complete);captureOriginal(complete);
  need(threw&&error instanceof Error,label+" rejects with original Error");
  need(JSON.stringify(baseline)===baselineRaw,label+" leaves the complete baseline unchanged");
  return complete;
 }
 function change(name,replacement){return Object.assign({},baseline,{[name]:replacement});}
 const partial=P.replacements.find(r=>r.name==="partial_check_node");
 reject("stale-three-way-beforeimage",{name:partial.name,before:baseline[partial.name],after:baseline[partial.name].replace('"value":63270','"value":63271')},()=>bound.apply(change(partial.name,baseline[partial.name].replace('"value":63270','"value":63271'))));
 const chain="f64ad_chain_check",wrongChain=baseline[chain].replace('"value":63291','"value":63290');
 reject("preserved-Linear63291-branch-mutation",{name:chain,before:baseline[chain],after:wrongChain},()=>bound.apply(change(chain,wrongChain)));
 const oldF64=defs(R.f64_before),view="rankn_views_tensor";
 reject("old-whole-view-body-overwrite",{name:view,before:baseline[view],after:oldF64[view]},()=>bound.apply(change(view,oldF64[view])));
 reject("old-typed60202-body-overwrite",{name:"optimizer_state60202_command",before:baseline.optimizer_state60202_command,after:typed.body_derivation.before},()=>bound.apply(change("optimizer_state60202_command",typed.body_derivation.before)));
 const helper=P.additions[0];
 reject("already-present-helper-even-if-identical",{name:helper.name,after:helper.complete_body},()=>bound.apply(change(helper.name,helper.complete_body)));
 const missing=Object.assign({},baseline);delete missing.partial_apply_node;
 reject("missing-original-dispatcher",{name:"partial_apply_node",delete:true},()=>bound.apply(missing));
 reject("already-applied-map-cannot-be-silently-reapplied",{prior_source_application:plus.proof},()=>bound.apply(plus.functions));
 const malformed=Object.assign({},plus.functions,{[helper.name]:helper.complete_body+"\n"});
 reject("reverse-refuses-modified-helper",{name:helper.name,before:helper.complete_body,after:helper.complete_body+"\n"},()=>bound.reverse(malformed));
 const absent=Object.assign({},plus.functions);delete absent[P.additions[1].name];
 reject("reverse-refuses-missing-helper",{name:P.additions[1].name,delete:true},()=>bound.reverse(absent));
 reject("patch-byte-identity-mismatch",{original_identity:patchPin,append:" "},()=>M.bindPatch(patchRaw+" ",patchPin));
 let getterCalls=0;const accessor=Object.assign({},baseline);
 Object.defineProperty(accessor,"partial_apply_node",{enumerable:true,configurable:true,get(){getterCalls++;return baseline.partial_apply_node;}});
 reject("function-map-accessor-rejected-before-read",{name:"partial_apply_node",property_kind:"getter"},()=>bound.apply(accessor),()=>({getter_calls:getterCalls}));
 need(getterCalls===0,"untrusted function-map accessor is never evaluated");
 const stable={schema:"heptatorch.typed-view-cumsum.merge-control-stable-result.v1",status:"PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS",case_count:cases.length,checks:checks.length,complete_checks:checks,complete_rejections:cases.map(c=>({label:c.label,thrown_present:c.thrown_present,error_name:c.complete_original_throw?.name,error_message:c.complete_original_throw?.message,extra:c.extra})),bounded_positive_forward:plus.proof,bounded_positive_reverse:minus.proof,actual_native:false,actual_Torch:false,actual_compiler:false};
 return{schema:"heptatorch.typed-view-cumsum.complete-merge-control-return.v1",scope:"Actual SOURCE merger with complete fixed HIA function texts; no HIA, Python, native or Torch execution",complete_original_cases:cases,stable_result:stable};
}
