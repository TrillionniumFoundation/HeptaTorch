function collectExactMain3777Facts(input,identity) {
"use strict";
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(v,m)=>{if(!v)throw Error("main3777 complete source facts: "+m);};
const pins={
 planner:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 parser:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 config:{bytes:1346,sha256:"4767417b733d9d5e03d4b3487f6e11b25cf4c8c8a81ac38afc23c5670ddf512e"},
 source:{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},
 owners:{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},
 rng03:{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"}
};
for(const [n,p]of Object.entries(pins))need(typeof input[n]==="string"&&same(identity(input[n]),p),"whole immutable input "+n);
const config=JSON.parse(input.config);
const planner=new Function("return ("+input.planner+");")()(identity);
const scoped=new Function(input.parser+"\nreturn createScopedSupportReview;")()(identity);
const facts=planner.collectFacts(input.source,{rng03:input.rng03,owners:input.owners},scoped,config);
need(facts.core.length===3777&&facts.aggregate.functions===3777&&facts.aggregate.blocks===40065&&facts.aggregate.instructions===171456,"complete actual core costs");
need(facts.core.reduce((n,r)=>n+r.call_sites,0)===42145,"every actual core call counted");
need(facts.support.length===2&&facts.support[0].name==="rng03"&&facts.support[1].name==="owners","complete independent support order");
need(facts.support[0].functions===18&&facts.support[1].functions===10&&Object.keys(facts.support[1].imports).length===21,"actual complete support definitions and Owner imports");
const definitions=facts.core.length+facts.support.reduce((n,s)=>n+s.functions,0);
const exports=facts.core.length+facts.support.reduce((n,s)=>n+s.exports.length,0);
const calls=facts.core.reduce((n,r)=>n+r.call_sites,0)+facts.support.reduce((n,s)=>n+s.definitions.reduce((a,r)=>a+r.call_sites,0),0);
need(definitions===3805&&exports===3788&&calls===42250,"complete actual module-qualified population");
return {facts,report:{
 schema:"heptatorch.main3777.complete-cost-collection-receipt.v1",
 status:"PASS_COMPLETE_ACTUAL_SOURCE_COST_COLLECTION_ONLY",complete_inputs:pins,
 original_planner_unchanged:true,original_scoped_parser_unchanged:true,
 source:pins.source,Owner:pins.owners,RNG:pins.rng03,
 actual_core_functions:3777,actual_core_blocks:40065,actual_core_instructions:171456,
 actual_core_call_sites:42145,actual_total_definitions:definitions,
 actual_unique_global_exports:exports,actual_total_call_sites:calls,
 original_original_budget_prepare_completed:true,
 first_fit_executed:false,grouping_proven:false,units_emitted:false,
 compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 HIA_VM_executed:false,qualification:"HOLD"}};
}
return collectExactMain3777Facts;