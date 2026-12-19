function deriveWideAdam3870CostFacts(input, identity) {
"use strict";
const need=(x,m)=>{if(!x)throw Error("wide3870 complete cost facts: "+m);};
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const text=x=>JSON.stringify(canon(x),null,2)+"\n";
const pins={
 parentFactsRaw:{bytes:3744977,sha256:"8149341040db912dfc111f417afc4257e206e6de0ab2df23375f4e66f5d5958a"},
 componentRaw:{bytes:1389315,sha256:"ea20f698cb14184433319a9f8295a88bdc773aa4ff5da55a889595c14c31a1e6"},
 checkpointRaw:{bytes:14642,sha256:"1eddd29c893659d037d670b013c6e680aacea42bc4fd9e3deeca5253ba982395"},
 wholeReviewRaw:{bytes:2375029,sha256:"d626a78b83e5b8dcd8863c63d83bcdb2bdbb31b00cc036c0abc86621e4fcdde1"},
 parserRaw:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 plannerRaw:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 baseConfigRaw:{bytes:1346,sha256:"4767417b733d9d5e03d4b3487f6e11b25cf4c8c8a81ac38afc23c5670ddf512e"}
};
for(const[n,p]of Object.entries(pins))need(typeof input[n]==="string"&&same(identity(input[n]),p),"entire fixed input "+n);
const F=JSON.parse(input.parentFactsRaw),C=JSON.parse(input.componentRaw),K=JSON.parse(input.checkpointRaw),R=JSON.parse(input.wholeReviewRaw);
need(R.status==="PASS_COMPLETE_3870_WIDE_ADAM_SOURCE_ONLY"&&R.functions===3870&&R.checks===307860&&same(R.source,K.source)&&same(R.parent,F.source),"complete actual whole-body review");
need(R.unchanged_parent_functions===3757&&same(R.added_functions,C.added_functions)&&same([...R.changed_parent_functions].sort(),[...C.changed_parent_functions].sort()),"full original and changed population");
const P=new Function(input.parserRaw+"\nreturn createScopedSupportReview;")()(identity);
const modified={...C.complete_final_replacements,...C.complete_final_additions};
const parsed=P.parse("hia-asm.v1 hepta.hia.program.v8 wide3870_cost_subset\n"+Object.values(modified).join(""));
need(parsed.functions===113,"only twenty changed and ninety-three additional whole bodies");
function one(name,body,ABI,ordinal){
 const entries=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)],targets=new Map();
 need(entries.length===body.split(" = call(").length-1,"all exact call occurrences "+name);
 for(const m of entries)targets.set(m[1],(targets.get(m[1])||0)+1);
 return{name,ordinal,body:identity(body),header:body.slice(0,body.indexOf("\n")+1),ABI,
  instructions:body.split(" = ").length-1,blocks:(body.match(/^block /gm)||[]).length,
  calls:[...targets].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),call_sites:entries.length};
}
const rows=new Map(R.complete_body_ABI_CFG_SSA_call_rows.map(r=>[r.scope+"::"+r.name,r]));
need(rows.size===3898,"entire reviewed core and support population");
const core=F.core.map((r,i)=>Object.hasOwn(modified,r.name)?one(r.name,modified[r.name],parsed.signatures[r.name],i):{...r});
for(const name of C.added_functions)core.push(one(name,modified[name],parsed.signatures[name],core.length));
need(core.length===3870&&new Set(core.map(x=>x.name)).size===3870,"complete new function ordering");
for(const[i,r]of core.entries()){
 const reviewed=rows.get("aggregate::"+r.name);
 need(r.ordinal===i&&reviewed&&same(r.body,reviewed.body)&&same(r.ABI,reviewed.signature)&&r.blocks===reviewed.blocks&&r.instructions===reviewed.instructions&&r.call_sites===reviewed.call_sites,"all whole-reviewed facts "+r.name);
}
const facts={schema:"heptatorch.complete-module-qualified-call-cost-facts.v1",source:K.source,core,
 aggregate:{functions:3870,blocks:core.reduce((a,r)=>a+r.blocks,0),instructions:core.reduce((a,r)=>a+r.instructions,0)},
 support:F.support,exact_original_scoped_parser:F.exact_original_scoped_parser,complete_body_bytes_preserved:true,native_executed:false,actual_ELF_relocation_rows_received:false};
const config=JSON.parse(input.baseConfigRaw);
Object.assign(config,{schema:"heptatorch.main3870-wide-adam.fixed-budget-packing-configuration.v1",source:K.source,core_functions:3870,prefix:"main_wide_adam3870_v1",profile:"main-wide-adam3870-complete-v1"});
const planner=new Function("return ("+input.plannerRaw+");")()(identity);
const e=planner.prepare(facts,config);
need(e.core.size===3870&&same(config.hard_limits,C.original_native_limits)&&same(config.packing_limits,C.original_packing_limits),"all unchanged compiler and packing bounds");
const sums={functions:core.length,instructions:facts.aggregate.instructions,blocks:facts.aggregate.blocks};
const lower={functions:Math.ceil(sums.functions/config.packing_limits.functions),instructions:Math.ceil(sums.instructions/config.packing_limits.instructions),blocks:Math.ceil(sums.blocks/config.packing_limits.blocks)};
const report={schema:"heptatorch.main3870-wide-adam.complete-cost-facts-derivation.v1",status:"PASS_WHOLE_SOURCE_BOUND_COMPLETE_COST_FACTS_ONLY",complete_input_identities:pins,
 parent_source:F.source,source:K.source,parent_functions:3777,functions:3870,changed_parent_functions:C.changed_parent_functions,added_functions:C.added_functions,unchanged_parent_functions:3757,
 source_body_scope:"all 3870 facts bound to the full actual source review; 113 changed/new facts computed from complete frozen bodies; all3757 unchanged facts and both whole support records retained",
 complete_parent_facts:identity(input.parentFactsRaw),facts:identity(text(facts)),config:identity(text(config)),
 aggregate:facts.aggregate,core_call_sites:core.reduce((a,r)=>a+r.call_sites,0),support_call_sites:e.supportCalls,whole_call_sites:core.reduce((a,r)=>a+r.call_sites,0)+e.supportCalls,
 support_exports: facts.support.reduce((a,s)=>a+s.exports.length,0),support_functions:facts.support.reduce((a,s)=>a+s.functions,0),Owner_imports:Object.keys(facts.support[1].imports).length,
 complete_original_DFS_order:e.ordered,lower_bounds:lower,provable_minimum_objects:Math.max(...Object.values(lower))+2,maximum_objects:64,
 actual_emitted_units_reparsed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
return{facts_raw:text(facts),config_raw:text(config),report};
}
