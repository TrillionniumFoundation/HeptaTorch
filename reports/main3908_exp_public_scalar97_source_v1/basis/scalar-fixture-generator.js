function buildExpProductionScalarFixtures(input, evaluateSource, U) {
"use strict";
const checks=[],check=(label,value)=>{checks.push({label,pass:!!value});if(!value)throw new Error(label);};
check("complete original70 word roster",Array.isArray(input.complete_forward_rows)&&input.complete_forward_rows.length===70);
const old=new Map(input.complete_forward_rows.map(x=>[x.input_word,x]));
check("70 unique original input encodings",old.size===70);
function ratio(word){
 check("positive finite rational binary32 word",Number.isInteger(word)&&word>=0&&word<0x7f800000);
 const e=word>>>23,m=(word&0x7fffff)+(e?0x800000:0),p=e?e-150:-149;
 return p>=0?[BigInt(m)<<BigInt(p),1n]:[BigInt(m),1n<<BigInt(-p)];
}
function compare(n,d,w){const [a,b]=ratio(w);const t=n*b-a*d;return t<0n?-1:t>0n?1:0;}
function round(n,d){
 check("bounded nonnegative exact rational",n>=0n&&d>0n&&compare(n,d,0x40000000)<=0);
 if(n===0n)return 0;
 let l=0,h=0x40000000;
 while(l<h){const m=l+Math.floor((h-l)/2);if(compare(n,d,m)>0)l=m+1;else h=m;}
 if(compare(n,d,l)===0)return l;
 const a=l-1,[an,ad]=ratio(a),[bn,bd]=ratio(l),left=2n*n*ad*bd,right=d*(an*bd+bn*ad);
 return left<right?a:left>right?l:((a&1)===0?a:l);
}
const rows=[],proof=[];
for(const before of input.complete_forward_rows){
 const got=evaluateSource("expf",[BigInt(before.input_word)]);
 check("whole current expf word "+before.input_hex,got.word===before.candidate_source.word);
 const interval=before.exact_mathematical_interval;
 check("original exact interval or explicit special policy "+before.input_hex,interval===null||before.candidate_agrees_mathematical_rounding===true&&interval.word===got.word);
 rows.push({index:rows.length,name:"wire14/exp/"+before.input_hex,wire_opcode:14,scalar_operation:9,
  input_word:before.input_word,input_hex:before.input_hex,right_word:0,expected_word:got.word,
  expected_source:"complete current HIA arithmetic plus original exact interval when present",
  exact_mathematical_interval:interval,old_word:before.old_source.word,source_branch:"scalar/b19 -> expf",
  actual_native:false,actual_Torch:false});
 proof.push({name:rows.at(-1).name,complete_source_evaluation:got,complete_prior_forward_row:before});
}
const magnitudes=[0,1,0x007fffff,0x00800000,0x3e800000,0x3f000000,0x3f800000,0x40000000,0x40800000,0x42800000,0x7f7fffff,0x7f800000];
const words=magnitudes.flatMap(m=>[m,(m+0x80000000)>>>0]).concat([0x7fa12345,0x7fc00000,0xff812345]);
check("explicit27 unique sigmoid sign/special encodings",words.length===27&&new Set(words).size===27);
const branches={negative:0,nonnegative:0,nan:0};
for(const word of words){
 const mag=word&0x7fffffff,nan=mag>0x7f800000,negative=!nan&&mag!==0&&word>=0x80000000;
 const arg=negative?word:(word^0x80000000)>>>0,got=evaluateSource("sigmoidf",[BigInt(word)]);
 let independent,roundedDenominator=null,expword=null,prior=null;
 const branch=nan?"nan":negative?"negative":"nonnegative";branches[branch]++;
 if(nan)independent=0x7fc00000;
 else{
  prior=old.get(arg);check("full prior exp operand proof "+word.toString(16),!!prior);
  expword=prior.candidate_source.word;
  const [en,ed]=ratio(expword);
  roundedDenominator=round(ed+en,ed);
  const [dn,dd]=ratio(roundedDenominator),[nn,nd]=negative?[en,ed]:[1n,1n];
  independent=round(nn*dd,nd*dn);
 }
 check("source sigmoid and independent exact add/div "+word.toString(16),got.word===independent);
 check("complete sigmoid branch path "+word.toString(16),
  nan?got.complete_block_entries["sigmoidf/b1"]===1&&got.complete_calls.expf===undefined:
  negative?got.complete_block_entries["sigmoidf/b3"]===1&&got.complete_block_entries["sigmoidf/b4"]===undefined&&got.complete_calls.expf===1:
  got.complete_block_entries["sigmoidf/b4"]===1&&got.complete_block_entries["sigmoidf/b3"]===undefined&&got.complete_calls.expf===1);
 rows.push({index:rows.length,name:"wire14/sigmoid/"+word.toString(16).padStart(8,"0"),wire_opcode:14,scalar_operation:11,
  input_word:word,input_hex:word.toString(16).padStart(8,"0"),right_word:0,expected_word:got.word,
  expected_source:"complete current HIA sigmoid/exp/add/div and independent exact dyadic binary32 add/div",
  source_branch:branch,actual_native:false,actual_Torch:false});
 proof.push({name:rows.at(-1).name,complete_source_evaluation:got,exp_argument_word:nan?null:arg,exp_output_word:expword,
  rounded_denominator_word:roundedDenominator,independent_output_word:independent,complete_prior_exp_row:prior});
}
check("97 complete production scalar cases",rows.length===97&&rows.every((r,i)=>r.index===i&&r.wire_opcode===14&&[9,11].includes(r.scalar_operation)));
check("both complete sigmoid signs and NaN path",branches.negative===11&&branches.nonnegative===13&&branches.nan===3);
const fixture={schema:"heptatorch.exp.production-scalar-word-fixture.v1",source:input.source,case_count:97,exp_cases:70,sigmoid_cases:27,
 sigmoid_source_branches:branches,cases:rows,current_native_qualification:false,actual_native:false,actual_Torch:false,overall:"HOLD"};
return {schema:"heptatorch.exp.production-scalar-word-fixture-source-proof.v1",status:"PASS_BOUNDED_SOURCE_AND_EXACT_DYADIC_CONSTRUCTION_ONLY",
 checks:checks.length,complete_checks:checks,fixture,complete97_source_proofs:proof,
 exact70_word_input_order_preserved:true,original_three_failed_expectations:input.original_three_failed_expectations,
 old_failures_not_overwritten:true,Math_exp_used:false,CPython_executed:false,native_executed:false,Torch_executed:false,
 full_binary32_correct_rounding_proved:false,production_entry_dynamically_observed:false,overall:"HOLD"};
}