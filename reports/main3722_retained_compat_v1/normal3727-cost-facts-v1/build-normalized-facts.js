async function buildNormal3727NormalizedFacts(files,fetchBlob,identity,checkpoint) {
 "use strict";
 const fixed={
  "identity.js":{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},
  "scoped-parser.js":{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
  "original-planner.js":{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
  "original-packing-config.json":{bytes:1350,sha256:"65cb3c244ea08cd6ce81bc3ac6c0a8102e2fbfba39b77c3e611491d70d71c296"},
  "old-normalized-facts.json":{bytes:1912337,sha256:"2864fc6f35759bb51b375cb901e6ee306dfb466ab8ee53c35ca83b190d0e1660"},
  "normal-source-index.json":{bytes:2942,sha256:"936183b5a818cb813a52af013d95ce5512dc579d9ef3d261cbacefe28646ffe8"},
  "normal-retained-source-review.json":{bytes:1085941,sha256:"90b7652cae678f1b314cb6b5feb2072e29af8274ab987e670ac7faa6d87b8136"},
  "rng03.hepta":{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
  "owners.hepta":{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"}
 };
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,label,details)=>{checks.push({label,pass:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error("normal3727 exact cost facts: "+label);};
 const tick=async data=>{if(typeof checkpoint==="function")await checkpoint(data);};
 need(files&&same(Object.keys(files).sort(),Object.keys(fixed).sort()),"exact nine complete fixed input files");
 for(const [name,pin]of Object.entries(fixed))need(typeof files[name]==="string"&&same(identity(files[name]),pin),"complete input bytes "+name);
 need(typeof fetchBlob==="function","explicit immutable full-blob source reader");
 const oldConfig=JSON.parse(files["original-packing-config.json"]),oldFacts=JSON.parse(files["old-normalized-facts.json"]),
  index=JSON.parse(files["normal-source-index.json"]),stage=JSON.parse(files["normal-retained-source-review.json"]);
 const scoped=new Function(files["scoped-parser.js"]+"\nreturn createScopedSupportReview;")()(identity),
  planner=new Function(files["original-planner.js"]+"\nreturn makeDeterministicMainPartition;")()(identity);
 need(oldFacts.schema==="heptatorch.complete-module-qualified-call-cost-facts.v1"&&same(oldFacts.source,oldConfig.source)&&oldFacts.core.length===3722,"original full3722 normalized schema and source");
 planner.prepare(oldFacts,oldConfig);
 need(index.functions===3727&&index.parts.length===4&&index.replacements===30&&index.additions===5&&index.unchanged_original_functions===3692,"published normal3727 exact population");
 need(same(index.parent,oldFacts.source)&&same(stage.source,oldFacts.source),"same exact original3722 parent for source and body derivations");
 need(same(index.source,{bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"}),"exact published complete3727 source");
 need(stage.replacement_count===30&&stage.addition_count===5&&stage.complete_derivations.length===35,"all thirty replacements and five additions supplied");
 const config=JSON.parse(JSON.stringify(oldConfig)),configEdits=[];
 const set=(field,value)=>{configEdits.push({field,before:config[field],after:value});config[field]=value;};
 set("schema","heptatorch.main-normal-retained3727.fixed-budget-packing-configuration.v1");
 set("source",index.source);set("core_functions",3727);set("prefix","main_normal_retained3727_v1");set("profile","main-normal-retained3727-complete-v1");
 const restored=JSON.parse(JSON.stringify(config));
 for(const edit of [...configEdits].reverse()){need(same(restored[edit.field],edit.after),"exact config inverse input "+edit.field);restored[edit.field]=edit.before;}
 need(same(restored,oldConfig),"complete original config restored by all five exact edits");
 need(same(config.hard_limits,oldConfig.hard_limits)&&same(config.packing_limits,oldConfig.packing_limits)&&same(config.support,oldConfig.support)&&config.allow_local_clones===false&&config.source_call_prediction_cap===32768,"all hard packing support and no-copy constraints unchanged");
 const parts=[],partReceipts=[];let offset=0;
 for(let ordinal=0;ordinal<4;ordinal++){
  const part=index.parts[ordinal];
  need(part.ordinal===ordinal&&part.offset===offset,"complete source part order and offset "+ordinal);
  const raw=await fetchBlob(part.blob_sha);
  need(typeof raw==="string"&&/^[\x00-\x7f]*$/.test(raw)&&same(identity(raw),{bytes:part.bytes,sha256:part.sha256}),"complete exact physical source part "+ordinal);
  parts.push(raw);offset+=raw.length;partReceipts.push({ordinal,source_offset:part.offset,blob_sha:part.blob_sha,identity:{bytes:part.bytes,sha256:part.sha256},complete_bytes_received:true});
  await tick({phase:"source-parts",ordinal,bytes_received:offset});
 }
 let source=parts.join("");parts.length=0;
 need(offset===index.source.bytes&&same(identity(source),index.source),"complete four-part whole source length and SHA256");
 await tick({phase:"whole-source-bound",source:index.source});
 const facts=planner.collectFacts(source,{rng03:files["rng03.hepta"],owners:files["owners.hepta"]},scoped,config);
 need(same(Object.keys(facts),Object.keys(oldFacts))&&facts.schema===oldFacts.schema,"exact original top-level normalizedFacts schema and key order");
 need(same(facts.exact_original_scoped_parser,oldFacts.exact_original_scoped_parser)&&same(facts.support,oldFacts.support),"unchanged original full parser and two complete module-qualified support fact objects");
 need(same(facts.aggregate,{functions:3727,blocks:39639,instructions:168497}),"actual complete source function block and assignment census");
 const namePattern="[A-Za-z_][A-Za-z_0-9]*",header=new RegExp("^fn ("+namePattern+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) entry\\("+namePattern+"\\)\\n"),
  first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+namePattern+"\\n").exec(source);
 need(first&&!source.startsWith("exports(",first[0].length),"whole aggregate original header and no exports");
 const oldByName=new Map(oldFacts.core.map(r=>[r.name,r])),derivations=new Map();
 for(const d of stage.complete_derivations){
  need(!derivations.has(d.name)&&(d.kind==="replacement"||d.kind==="addition"),"unique complete named body derivation "+d.name);
  need(same(identity(d.complete_original),d.original)&&same(identity(d.complete_derived),d.derived),"both complete declared derivation body identities "+d.name);
  derivations.set(d.name,d);
 }
 let cursor=first[0].length,parentOffset=cursor,blocks=0,instructions=0,calls=0;
 const inversePieces=[first[0]],mapping=[],changeRows=[],callMultiplicity=new Map();let unchanged=0,replaced=0,added=0;
 for(let ordinal=0;ordinal<facts.core.length;ordinal++){
  const row=facts.core[ordinal],end=source.indexOf("\nend\n",cursor);
  need(end>=cursor,"complete independent function terminator "+row.name);
  const body=source.slice(cursor,end+5),m=header.exec(body);
  need(m&&m[1]===row.name&&row.ordinal===ordinal,"complete original function order and direct header "+row.name);
  const ABI=[m[2]?m[2].split(",").map(v=>v.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  let blockCount=0,instructionCount=0,callCount=0;const targets=new Map();
  for(const line of body.split("\n")){
   if(line.startsWith("block "))blockCount++;
   if(line.startsWith("  ")&&line.includes(" = ")){
    instructionCount++;
    if(line.includes(" = call(")){
     const call=/^  (?:[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*)(?:,[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*)* = call\([^)]*\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(line);
     if(!call)need(false,"whole independent call instruction grammar "+row.name+"#"+callCount);
     const target=call[1];targets.set(target,(targets.get(target)||0)+1);callCount++;
    }
   }
  }
  const independent={name:row.name,ordinal,body:identity(body),header:m[0],ABI,instructions:instructionCount,blocks:blockCount,calls:[...targets].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),call_sites:callCount};
  need(same(independent,row),"every body header ABI count and callee multiplicity independently equal "+row.name);
  blocks+=blockCount;instructions+=instructionCount;calls+=callCount;
  for(const [callee,count]of targets)callMultiplicity.set(callee,(callMultiplicity.get(callee)||0)+count);
  const original=oldByName.get(row.name),d=derivations.get(row.name);
  let kind,before=null,originalOffset=null;
  if(ordinal<3722){
   need(original&&oldFacts.core[ordinal].name===row.name,"all original3722 function positions retained "+row.name);
   need(same(row.ABI,original.ABI),"complete original parameter result effect ABI "+row.name);
   originalOffset=parentOffset;parentOffset+=original.body.bytes;before=original.body;
   if(d){
    need(d.kind==="replacement"&&body===d.complete_derived&&same(d.original,original.body)&&same(d.ABI,row.ABI),"exact complete approved replacement "+row.name);
    inversePieces.push(d.complete_original);kind="replacement";replaced++;changeRows.push({name:row.name,kind,original,derived:row});
   }else{
    need(same(row,original),"every original normalized field unchanged "+row.name);
    inversePieces.push(body);kind="unchanged";unchanged++;
   }
  }else{
   need(!original&&d&&d.kind==="addition"&&stage.complete_addition_names[ordinal-3722]===row.name&&body===d.complete_derived&&same(d.derived,row.body)&&same(d.ABI,row.ABI),"exact appended original-order addition "+row.name);
   kind="addition";added++;changeRows.push({name:row.name,kind,original:null,derived:row});
  }
  mapping.push({name:row.name,ordinal,kind,source_offset:cursor,original_source_offset:originalOffset,original:before,derived:row.body});
  cursor=end+5;
  if((ordinal+1)%512===0)await tick({phase:"independent-source-lines",functions:ordinal+1,bytes_consumed:cursor});
 }
 need(cursor===source.length&&mapping.length===3727,"complete independent aggregate byte consumption");
 need(unchanged===3692&&replaced===30&&added===5&&derivations.size===35,"exact 3692 unchanged 30 replaced 5 appended full-function mapping");
 need(same(changeRows.filter(r=>r.kind==="replacement").map(r=>r.name).sort(),stage.complete_replacement_names.slice().sort())&&same(changeRows.filter(r=>r.kind==="addition").map(r=>r.name),stage.complete_addition_names),"complete exact approved change population");
 need(parentOffset===oldFacts.source.bytes,"every original body interval covers the complete parent");
 let restoredParent=inversePieces.join("");inversePieces.length=0;
 const restoredIdentity=identity(restoredParent);
 need(same(restoredIdentity,oldFacts.source),"full parent-source reconstruction hash from exact replacement inverses and removed five additions");
 restoredParent=null;
 need(blocks===facts.aggregate.blocks&&instructions===facts.aggregate.instructions&&calls===41428&&calls===facts.core.reduce((sum,row)=>sum+row.call_sites,0),"all independently counted source instructions blocks and calls");
 const context=planner.prepare(facts,config);
 need(context.core.size===3727&&context.support.length===2&&context.ordered.length===3727,"unchanged original planner accepts complete exact normalized facts");
 need(context.supportCalls===97&&context.supportInstructions===689&&context.supportBlocks===145,"complete original support occurrence and instruction census");
 const factsRaw=JSON.stringify(facts),configRaw=JSON.stringify(config,null,2)+"\n";
 const report={
  schema:"heptatorch.normal3727.complete-normalized-facts-source-review.v1",
  status:"PASS_COMPLETE_SOURCE_NORMALIZED_FACTS_ONLY",
  source_publication:"2a8d400f76156e0bb9035dd3ad5f6bef1388740f",source:index.source,parent:oldFacts.source,
  complete_input_identities:fixed,complete_source_part_receipts:partReceipts,
  exact_original_planner_unchanged:fixed["original-planner.js"],exact_original_scoped_parser_unchanged:fixed["scoped-parser.js"],
  normalized_facts:identity(factsRaw),normalized_facts_schema:facts.schema,normalized_facts_serialization:"JSON.stringify(facts), no final newline",
  derived_config:identity(configRaw),complete_config_edits:configEdits,complete_config_inverse_equal:true,
  source_metrics:{functions:3727,blocks,instructions,core_call_sites:calls,total_support_functions:28,support_blocks:context.supportBlocks,support_instructions:context.supportInstructions,support_call_sites:context.supportCalls,all_module_qualified_call_sites:calls+context.supportCalls},
  metric_definitions:{instructions:"Number of literal source assignment delimiters ' = ', independently checked against complete indented assignment lines; branch/jump/ret are not added.",blocks:"Number of complete source lines beginning 'block '.",calls:"Every complete ' = call(' assignment with its exact function annotation; multiplicities retained and targets lexicographically sorted.",ABI:"Full ordered parameter types, ordered result types and sorted effect set from the complete original function header.",body:"All bytes from the fn header through the final end newline.",source_bytes:"Complete ASCII aggregate header plus all complete function bodies without separators."},
  complete_core_function_mapping:mapping,complete_changed_function_facts:changeRows,
  change_census:{unchanged_original_bodies:unchanged,replacements:replaced,additions:added,all_original_ABIs_preserved:true,original_order_retained:true},
  inverse_parent:restoredIdentity,complete_parent_reconstruction_equal:true,
  complete_callee_multiplicity_totals:[...callMultiplicity].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),
  complete_original_support_facts_equal:true,complete_support_pins:config.support,
  all_original_hard_limits:config.hard_limits,all_original_packing_limits:config.packing_limits,source_call_prediction_cap:config.source_call_prediction_cap,
  support_Owner_bytes_unchanged:19708,new_Owner_or_error_helpers_installed:false,local_clones_allowed:false,
  complete_topological_function_order:context.ordered,checks:checks.length,complete_checks:checks,
  grouping_executed:false,unit_emission_executed:false,source_schema_runtime_qualification_transferred:false,
  Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,actual_ELF_relocation_rows_received:false,qualification:"HOLD"
 };
 source=null;
 await tick({phase:"complete",checks:checks.length,source:index.source,facts:report.normalized_facts});
 return{factsRaw,configRaw,reportRaw:JSON.stringify(report,null,2)+"\n"};
}
