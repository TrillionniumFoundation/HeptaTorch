function reviewFrozenWideAdam3870BoundaryFixtures(input,identity){
"use strict";
const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true});}
const component=JSON.parse(input.component_raw),standalone=input.options_source;
function body(raw,name){const head="fn "+name+"(",at=raw.indexOf(head);need(at>=0&&raw.indexOf(head,at+1)<0,"unique complete function "+name);const end=raw.indexOf("\nend\n",at);need(end>at,"complete function end "+name);return raw.slice(at,end+5);}
need(component.complete_final_additions.adam_scalar64_option_valid===body(standalone,"adam_scalar64_option_valid"),"new runtime numeric option validator is the entire original standalone body");
need(!component.added_functions.includes("adam_scalar64_defaults_valid"),"standalone defaults ABI is not falsely introduced as runtime export");
const doc=JSON.parse(input.options_raw),pattern=/\{"arguments":\[([0-9,]+)\],"expected":\{"status":"returned","values":\[([01])\]\},"function":"(adam_scalar64_option_valid|adam_scalar64_defaults_valid)"\}/g;
const matches=[...input.options_raw.matchAll(pattern)];
need(matches.length===426&&doc.cases.length===426,"all426 original compact cases covered");
need(input.options_raw==='{"cases":['+matches.map(m=>m[0]).join(",")+'],"repetitions":1,"schema":"hepta.hia.agent.workload.v1","warmup_iterations":0}\n',"complete original workload envelope and all exact raw cases");
const max=(1n<<64n)-1n,sign=1n<<63n,magMask=sign-1n,inf=0x7ff0000000000000n,one=0x3ff0000000000000n;
function option(field,word){
 if(field>4n)return 0;
 const mag=word&magMask,negative=(word&sign)!==0n,exp=(mag>>52n)&2047n,fraction=mag&((1n<<52n)-1n);
 if(exp===2047n&&fraction!==0n)return 0;
 if(negative&&mag!==0n)return 0;
 if((field===1n||field===2n)&&mag>=one)return 0;
 return 1;
}
const rows=[];let optionCount=0,defaultsCount=0;
for(let i=0;i<matches.length;i++){
 const m=matches[i],args=m[1].split(",").map(BigInt),expected=Number(m[2]);
 need(args.every(x=>x>=0n&&x<=max),"exact unsigned64 arguments "+i);
 need(m[3]===doc.cases[i].function,"exact original case ordering "+i);
 let actual;
 if(m[3]==="adam_scalar64_option_valid"){need(args.length===2,"original option ABI "+i);actual=option(args[0],args[1]);optionCount++;}
 else{need(args.length===8,"original standalone defaults ABI "+i);actual=Number(args.slice(0,5).every((w,j)=>option(BigInt(j),w)===1)&&args[5]<=1n&&args[6]<=1n&&args[7]===0n);defaultsCount++;}
 need(actual===expected,"independent binary64 domain equals frozen expected "+i);
 rows.push({ordinal:i,function:m[3],exact_decimal_arguments:args.map(String),exact_word_hex:args.map(x=>x.toString(16).padStart(16,"0")),expected,independent_mathematical_result:actual,complete_original_case:m[0]});
}
need(optionCount===280&&defaultsCount===146,"original280 option plus146 defaults population");
need(option(0n,inf)===1&&option(3n,inf)===1&&option(4n,inf)===1&&option(1n,inf)===0&&option(2n,inf)===0,"original positive infinity option domain retained");
need(option(0n,sign)===1&&option(1n,sign)===1&&option(0n,sign+1n)===0,"exact signed zero and negative subnormal boundaries");
const suites=[];
for(const [key,cases,cycles,snapshots]of[["public48_raw",48,384,9312],["public8_raw",8,64,1552]]){
 const raw=input[key],d=JSON.parse(raw);
 need(d.case_counts_frozen_before_observation===true&&d.expected_case_count===cases&&d.cases.length===cases,"entire original "+key+" cases");
 need(d.expected_cycle_count===cycles&&d.cases.reduce((n,c)=>n+c.cycles.length,0)===cycles,"entire original "+key+" cycles");
 need(d.expected_snapshot_count===snapshots&&d.cases.reduce((n,c)=>n+c.expected_snapshot_count,0)===snapshots,"entire original "+key+" snapshots");
 need(d.public_tensor_fields.length===12&&d.original_tensor_fields.length===14&&same(d.public_tensor_fields,d.native_tensor_fields),"exact12 public and14 reference fields "+key);
 need(d.comparison.f32_tolerance===0&&d.comparison.f64_tolerance===0&&d.comparison.signed_zero_exact===true,"all original numerical and signed-zero predicates "+key);
 need(new Set(d.cases.map(c=>c.name)).size===cases,"unique complete case names "+key);
 for(let i=0;i<cases;i++)need(d.cases[i].cycles.length===8&&d.cases[i].parameters.length===3&&d.cases[i].initial_groups.length>0,"complete original recipe shape "+key+"/"+i);
 suites.push({input:key,whole:identity(raw),cases,cycles,snapshots,complete_original_comparison:d.comparison,public_fields:d.public_tensor_fields,archived_fields:d.original_tensor_fields,known_step_exponent_domain:d.known_step_exponent_domain,current_image_executed:false});
}
const pow=JSON.parse(input.four_differences_raw);
need(pow.length===4&&same(pow.map(r=>r.index),[687,1042,1390,2551]),"four original historical power differences retained");
const diff=pow.map(r=>{const a=BigInt("0x"+r.native_hex),b=BigInt("0x"+r.platform_hex),distance=a>b?a-b:b-a;need(distance===1n,"exact oneULP historical distinction "+r.index);return{index:r.index,exponent:r.exponent,native_hex:r.native_hex,platform_hex:r.platform_hex,word_distance:distance.toString(),difference_preserved:true,not_current_runtime_result:true};});
return{schema:"heptatorch.current3870-wide-adam.frozen-fixture-boundary-review.v1",status:"PASS_EXACT_FROZEN_BOUNDARIES_AND_SOURCE_BINDING_ONLY",checks:checks.length,complete_checks:checks,current_source:input.source,complete_input_identities:{component:identity(input.component_raw),options:identity(input.options_raw),standalone:identity(standalone),public48:identity(input.public48_raw),public8:identity(input.public8_raw),four_differences:identity(input.four_differences_raw)},complete426_case_rows:rows,complete_suite_scopes:suites,complete_historical_pow_difference_hex:diff,mathematical_reference_only:true,standalone_defaults_scope_not_public_runtime_export:true,HIA_executed:false,native_executed:false,Python_executed:false,Torch_executed:false,new_runtime_numerical_qualification:false,qualification:"HOLD"};
}