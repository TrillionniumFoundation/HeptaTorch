function checkMain3908ExpHigherPrecisionSource(A,Original,M,prior){
"use strict";
const checks=[],rows=[],gradients=[],bridges=[];
function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
need(prior.schema==="heptatorch.public.tensor-main3908.exp-word-source-controls.v1"&&prior.complete_forward_rows.length===50,"entire original50 word controls");
const anchors=[{name:"negative-midpoint-near-one",word:3003121664},{name:"binary32-overflow-transition",word:1118925336},{name:"binary32-zero-transition",word:3268407733},{name:"binary32-normal-subnormal-transition",word:3266227280}];
const extra=anchors.flatMap(a=>[-2,-1,0,1,2].map(delta=>({anchor:a.name,delta,word:a.word+delta})));
const words=[...new Set([...prior.complete_forward_rows.map(r=>r.input_word),...extra.map(x=>x.word)])].sort((a,b)=>a-b);
need(words.length===70,"original50 and twenty explicit conversion/rounding-neighborhood words");
for(const w of words){
 const before=Original.evaluate("expf",[BigInt(w)]),after=A.evaluate("expf",[BigInt(w)]),v=M.value(w);
 need(before.word===M.expWord(w),"unchanged original source observation "+w);
 need(Number.isSafeInteger(after.word)&&after.word>=0&&after.word<=0xffffffff&&BigInt(after.word)===BigInt(after.word_decimal),"complete candidate binary32 word "+w);
 need(after.complete_steps<=20000&&after.word_hex==="0x"+BigInt(after.word).toString(16).padStart(16,"0"),"lossless bounded source trace "+w);
 const exact=Number.isFinite(v)&&Math.abs(v)<=110?M.exactExpReference(w):null;
 if(exact===null)need(after.word===before.word,"original nonfinite/outside-cutoff result unchanged "+w);
 rows.push({input_word:w,input_hex:w.toString(16).padStart(8,"0"),old_source:before,candidate_source:after,exact_mathematical_interval:exact,candidate_agrees_mathematical_rounding:exact===null?null:after.word===exact.word,original_agrees_mathematical_rounding:exact===null?null:before.word===exact.word,actual_native:false,actual_Torch:false});
 if(Number.isFinite(v)){
  const widened=A.evaluate("widen32",[BigInt(w)]),view=new DataView(new ArrayBuffer(8));view.setFloat64(0,v,true);const exact64=view.getBigUint64(0,true);
  need(BigInt(widened.word_decimal)===exact64,"original widen32 exact finite representation "+w);
  const narrowed=A.evaluate("narrow64",[exact64]);need(narrowed.word===w,"original narrow64 exact widened roundtrip "+w);
  bridges.push({input_word:w,widened_source:widened,independent_exact_binary64_word_decimal:exact64.toString(),narrowed_source:narrowed});
 }
}
for(const [input,word] of [[864026624,1065353217],[1082130432,1113220225],[1115684864,1839279297]]){
 const r=rows.find(x=>x.input_word===input);
 need(r&&r.old_source.word!==word&&r.candidate_source.word===word&&r.exact_mathematical_interval.word===word,"preserved original discrepancy and candidate repair "+input);
}
for(const w of [1119092735,1119092736,1119092737,3269197823,3269197824,3269197825])need(rows.some(r=>r.input_word===w),"both original cutoff neighborhoods explicit "+w);
for(const [w,out]of [[0,1065353216],[2147483648,1065353216],[2139095040,2139095040],[4286578688,0],[2143289344,2143289344],[2141266757,2143289344],[4286653253,2143289344]])need(rows.find(r=>r.input_word===w).candidate_source.word===out,"original zero/infinity/NaN guard preserved "+w);
for(const r of rows.filter(r=>r.exact_mathematical_interval!==null&&(r.candidate_source.word&0x7fffffff)<0x7f800000)){
 for(const seed of [0,0x80000000,0x3f800000,0xbf800000,0x0d800000]){
  const out=r.candidate_source.word,direct=Original.evaluate("mulf",[BigInt(seed),BigInt(out)]),exact=M.exactMulReference(seed,out),model=M.mulWord(seed,out);
  need(direct.word===exact&&exact===model,"unchanged kind12 product uses new rounded output "+r.input_word+"/"+seed);
  gradients.push({input_word:r.input_word,saved_rounded_output_word:out,upstream_word:seed,original_mulf_source:direct,independent_exact_dyadic_word:exact,first_write_signed_zero_preserved:true,native_lifecycle_executed:false});
 }
}
const misses=rows.filter(r=>r.candidate_agrees_mathematical_rounding===false),changed=rows.filter(r=>r.old_source.word!==r.candidate_source.word).map(r=>({input_word:r.input_word,before_word:r.old_source.word,after_word:r.candidate_source.word,mathematical_word:r.exact_mathematical_interval?r.exact_mathematical_interval.word:null}));
return{schema:"heptatorch.main3908.exp-higher-precision-source-controls.v1",status:misses.length===0?"PASS_BOUNDED70_SOURCE_WORDS_ACTUAL_QUALIFICATION_HOLD":"FAIL_BOUNDED_SOURCE_WORDS_ACTUAL_QUALIFICATION_HOLD",complete_checks:checks,complete_forward_rows:rows,complete_conversion_rows:bridges,complete_gradient_rows:gradients,complete_changed_words:changed,complete_mathematical_misses:misses,complete_extra_neighborhoods:extra,all_bounded_mathematical_words_agree:misses.length===0,full_binary32_domain_proved:false,source_double_rounding_risk_eliminated_for_all_inputs:false,scope:{NON_NATIVE:true,HIA_compiler_invoked:false,native_image_invoked:false,Torch_invoked:false,actual_reference_equivalence_qualified:false,actual_lifecycle_qualified:false,comparison_tolerance_changed:false,full_frontend_qualified:false}};
}