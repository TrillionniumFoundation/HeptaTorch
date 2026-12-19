function reviewMain3722PackingDraft(originalRaw,revisionRaw,identity){
 const checks=[],need=(v,m)=>{if(!v)throw Error(m);checks.push(m)},canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 need(same(identity(originalRaw),{bytes:150304,sha256:"dcc7fe8fbb7c36ce4f9468a5209a9b9a6256c35640fbf573893ef82da9cc4004"}),"whole original development packet");
 need(same(identity(revisionRaw),{bytes:107754,sha256:"4f1e5500379b476c2b87bf287bf917c90a0ee0adb6251d41b6aeb01ee2282bc4"}),"whole incremental revision packet");
 const original=JSON.parse(originalRaw),revision=JSON.parse(revisionRaw),d=revision.complete_source_derivation;
 need(d.complete_original===original.complete_program&&d.complete_current===revision.complete_program,"whole revision endpoints");
 need(d.edits.length===3,"exact three complete append-cost edits");
 let forward=d.complete_original,global=d.complete_current,coordinate=d.complete_current;
 for(const [i,e]of d.edits.entries()){
  need(same(identity(forward),e.before_source),"complete stage before "+i);
  need(forward.split(e.before).length===2&&forward.indexOf(e.before)===e.offset,"unique exact stage interval "+i);
  forward=forward.replace(e.before,e.after);need(same(identity(forward),e.after_source),"complete stage after "+i);
 }
 for(let i=d.edits.length-1;i>=0;i--){
  const e=d.edits[i];need(global.split(e.after).length===2,"unique global reverse interval "+i);
  need(coordinate.slice(e.offset,e.offset+e.after.length)===e.after,"exact coordinate reverse interval "+i);
  global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);
  need(same(identity(global),e.before_source)&&global===coordinate,"complete two inverses "+i);
 }
 need(forward===d.complete_current&&global===d.complete_original&&coordinate===d.complete_original,"whole three-edit forward/global/coordinate equality");
 const builder=original.complete_original_builder;
 need(same(identity(builder),{bytes:18770,sha256:"06bb7b0bda41dae02b7160ec22f933914f45fb64bf1b487e4a7cfe7fec8acd60"}),"complete original builder");
 const match=/LIMITS = (\{[\s\S]*?\})\nNAME = /.exec(builder);need(!!match,"complete literal original limits");
 const limits=JSON.parse(match[1]),config=revision.complete_configuration_template,api=new Function("return ("+revision.complete_program+");")()(identity);
 need(same(api.HARD,limits)&&same(config.hard_limits,limits),"every original hard limit exact");
 need(same(api.PACK,{functions:65,instructions:3600,blocks:1000})&&same(config.packing_limits,api.PACK),"original packing thresholds");
 for(const term of ["len(names) <= 65","ni <= 3600 and nb <= 1000","external_calls < 32768"])need(original.complete_original_affinity_partitioner.includes(term),"fixed old threshold "+term);
 for(const term of ['set(unit["exports"]) == unit["definitions"].keys()','function not in core','runtime["definitions"].get(function) == body','actual == sig and provider != entry["name"]'])need(builder.includes(term),"original check_sources predicate "+term);
 need(config.allow_local_clones===false&&config.source===null&&config.source_identity_pending===true,"pending exact source and no local copies");
 need(config.max_improvements===512&&config.max_swap_candidates_per_unit===8&&config.source_call_prediction_cap===32768,"explicit finite optimizer work and original prediction bound");
 need(same(identity(original.complete_original_scoped_parser),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"whole original scoped parser");
 const scoped=new Function(original.complete_original_scoped_parser+"\nreturn createScopedSupportReview;")()(identity),support={};
 for(const name of ["rng03","owners"]){
  const raw=original.complete_support[name];need(same(identity(raw),config.support[name]),"whole pinned independent support "+name);
  const p=scoped.parse(raw,true);
  need(Object.keys(p.signatures).length<=limits.functions&&p.blocks<=limits.blocks&&p.instructions<=limits.instructions&&identity(raw).bytes<=limits.source_bytes,"actual support source parse and limits "+name);
  support[name]={source:identity(raw),functions:p.functions,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports,signatures:Object.keys(p.signatures).length};
 }
 need(support.rng03.functions===18&&support.rng03.exports.length===9&&Object.keys(support.rng03.imports).length===0,"original RNG");
 need(support.owners.functions===10&&same(support.owners.exports,["step","close"])&&Object.keys(support.owners.imports).length===19,"original nineteen-import Owner");
 need(!Object.hasOwn(support.owners.imports,"retainedfreed57_v1_prepare"),"ordinary Owner does not import absent prepare");
 return{schema:"heptatorch.main-ordinary3722.packing-source-review.v1",status:"PASS_COMPLETE_DRAFT_DERIVATION_AND_ORIGINAL_SUPPORT_PARSE_ONLY",
  checks:checks.length,complete_checks:checks,program:identity(revision.complete_program),original_builder:identity(builder),
  original_scoped_parser:identity(original.complete_original_scoped_parser),complete_support:support,hard_limits:limits,packing_limits:api.PACK,
  builder_support_pin_adaptation_required:true,new_frozen_partitioner_required:true,main_cost_graph_executed:false,actual_unit_emission:false,
  no_toy_graphs_executed:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
