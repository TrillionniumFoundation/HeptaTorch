function create3908DptrInlineUnitTransformer(U, scopedParserSource, factsRaw, planRaw, dptrRaw) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),lex=(a,b)=>a<b?-1:a>b?1:0;
const pinned={facts:{bytes:3886216,sha256:"0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"},plan:{bytes:2410378,sha256:"8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"},parser:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},dptr:{bytes:475,sha256:"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"}};
for(const[k,r]of [["facts",factsRaw],["plan",planRaw],["parser",scopedParserSource],["dptr",dptrRaw]])need(same(U.identity(r),pinned[k]),"whole fixed "+k);
const F=JSON.parse(factsRaw),P=JSON.parse(planRaw),byName=new Map(F.core.map(r=>[r.name,r]));
const S=new Function(scopedParserSource+"\nreturn createScopedSupportReview;")()(U.identity);
need(F.core.length===3908&&byName.size===3908&&P.unit_roster.length===64&&P.total_call_sites===43583&&P.predicted_external_call_sites===32732,"fixed complete3908/64/43583/32732 parent");
need(same(P.source,F.source)&&F.source.bytes===12839315&&F.source.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165","complete unchanged parent source identity");
const packing=P.unchanged_original_packing_limits,caps=P.unchanged_original_builder_limits;
need(packing.functions===65&&packing.blocks===1000&&packing.instructions===3600&&caps.objects===64&&caps.functions===256&&caps.blocks===2560&&caps.instructions===8192,"all original packing and hard bounds");
const dptr=byName.get("dptr"),lines=dptrRaw.split("\n"),template=lines.filter(l=>l.startsWith("  ")&&!l.startsWith("  ret("));
need(lines[0]===dptr.header.trimEnd()&&lines[1]==="block b0(v0:mutbuf,v1:u64)"&&lines.at(-3)==="  ret(v12)"&&lines.at(-2)==="end","exact complete single-block dptr envelope");
need(template.length===11&&template.every((l,i)=>l.startsWith("  v"+(i+2)+":u64 = "))&&same(dptr.calls,[["getw",1]])&&dptr.blocks===1&&dptr.instructions===11,"all eleven original ordered instructions and one original getw");
need(template[2]==='  v4:u64 = int.shr.checked(v1,v3)'&&template[5]==='  v7:u64 = call(v0,v6) {"function":"getw"}'&&template[10]==='  v12:u64 = int.add.wrap(v7,v11)',"original checked shift, memory read position, and final arithmetic");
const NAME="[A-Za-z_][A-Za-z_0-9]*",CALL=new RegExp("^  ("+NAME+"):u64 = call\\(("+NAME+"),("+NAME+")\\) \\{\\\"function\\\"\\s*:\\s*\\\"dptr\\\"\\}\\n","gm");
const reserved="dptrinline3908_v1_";
function calls(body){const out=new Map();for(const m of body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g))out.set(m[1],(out.get(m[1])||0)+1);return Array.from(out).sort((a,b)=>lex(a[0],b[0]));}
function blockLines(body){return body.split("\n").filter(l=>l.startsWith("fn ")||l.startsWith("block ")||l.startsWith("  branch ")||l.startsWith("  jump ")||l.startsWith("  ret(")||l==="end");}
function transform(raw,unitName) {
 const u=P.unit_roster.find(x=>x.name===unitName);need(u&&unitName.startsWith(P.prefix+"_"),"exact original core unit only");
 need(same(U.identity(raw),u.source)&&!raw.includes(reserved),"entire original unit identity and fresh SSA namespace");
 const parsed=S.parse(raw,true),order=Object.keys(parsed.definitions);
 need(same(order,u.complete_defined_function_order)&&same(parsed.exports,order)&&same(parsed.imports,u.imports),"whole original unit definition/export/import order");
 need(order.length===u.functions&&parsed.blocks===u.blocks&&parsed.instructions===u.instructions&&Object.keys(parsed.signatures).length===u.signatures,"whole original unit metrics");
 const wrappers=order.filter(n=>/^main3884calls_getw_[0-9]{2}$/.test(n));need(wrappers.length===1,"one existing local getw forwarder");
 const wrapper=wrappers[0],wrapperRaw=parsed.definitions[wrapper],expectedWrapper="fn "+wrapper+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n";
 need(wrapperRaw===expectedWrapper&&same(parsed.signatures[wrapper],dptr.ABI),"complete one-call/return existing forwarder and exact ABI");
 const quota=Math.floor((packing.instructions-parsed.instructions)/(template.length-1));
 need(Number.isSafeInteger(quota)&&quota>=0,"original instruction budget governs selection");
 const firstStart=raw.indexOf(parsed.definitions[order[0]]),prefix=raw.slice(0,firstStart);
 need(prefix+order.map(n=>parsed.definitions[n]).join("")===raw,"whole original unit envelope plus ordered complete bodies");
 const changed=new Map(),bodyEdits=[],skipped=[],metrics=[],allCallsBefore=order.reduce((n,k)=>n+byName.get(k).call_sites,0);
 let count=0,originalOffset=firstStart;
 for(const name of order) {
  const before=parsed.definitions[name],fact=byName.get(name),types=S.signatureTypes(before);
  need(fact&&same(U.identity(before),fact.body)&&same(parsed.signatures[name],fact.ABI)&&same(calls(before),fact.calls),"every original complete body, ABI and multiset "+name);
  need(before.startsWith(fact.header)&&before.split(" = ").length-1===fact.instructions&&(before.match(/^block /gm)||[]).length===fact.blocks,"all original body metrics "+name);
  const allMatches=Array.from(before.matchAll(CALL)),declaredDptr=(fact.calls.find(x=>x[0]==="dptr")||["dptr",0])[1];
  need(allMatches.length===declaredDptr,"all complete typed dptr assignments recognized "+name);
  const edits=[];let after=before,shift=0,newSlots=Object.keys(types).length;
  for(let j=0;j<allMatches.length;j++){
   const m=allMatches[j];need(types[m[1]]==="u64"&&types[m[2]]==="mutbuf"&&types[m[3]]==="u64","exact old caller operand/result types");
   if(count>=quota){skipped.push({name,call_ordinal:j,reason:"unchanged_unit_instruction_budget"});continue;}
   if(newSlots+10>2047){skipped.push({name,call_ordinal:j,reason:"unchanged_SSA_value_slot_budget_2047"});continue;}
   const map={v0:m[2],v1:m[3],v12:m[1]},base=reserved+String(j).padStart(4,"0")+"_";
   for(let k=2;k<=11;k++){map["v"+k]=base+"v"+k;need(!Object.hasOwn(types,map["v"+k]),"fresh noncapturing SSA name");}
   const replacement=template.map(l=>l.replace(/\bv[0-9]+\b/g,n=>{need(Object.hasOwn(map,n),"complete operand substitution");return map[n];}).replace('{"function":"getw"}','{"function":"'+wrapper+'"}')).join("\n")+"\n";
   need((replacement.match(/ = /g)||[]).length===11&&(replacement.match(/ = call\(/g)||[]).length===1,"exact eleven statements and unchanged call population");
   const afterOffset=m.index+shift;need(after.slice(afterOffset,afterOffset+m[0].length)===m[0],"whole exact old call before each source edit");
   after=after.slice(0,afterOffset)+replacement+after.slice(afterOffset+m[0].length);
   edits.push({call_ordinal:j,before_offset:m.index,after_offset:afterOffset,before:m[0],after:replacement,arguments:[m[2],m[3]],result:m[1],complete_substitution:map});
   shift+=replacement.length-m[0].length;newSlots+=10;count++;
  }
  if(edits.length){
   let coordinate=after;for(const e of [...edits].reverse()){need(coordinate.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"entire inline coordinate inverse");coordinate=coordinate.slice(0,e.after_offset)+e.before+coordinate.slice(e.after_offset+e.after.length);}
   let literal=after;for(const e of edits){need(literal.split(e.after).length===2,"unique complete inline literal inverse");literal=literal.replace(e.after,e.before);}
   need(coordinate===before&&literal===before&&same(blockLines(after),blockLines(before)),"both whole-body inverses and exact original CFG/header/returns");
   const actualTypes=S.signatureTypes(after);need(Object.keys(actualTypes).length===newSlots&&newSlots<=2047,"all original plus ten fresh SSA values per selected call");
   for(const[k,v]of Object.entries(types))need(actualTypes[k]===v,"every original SSA value/type retained");
   const expected=new Map(fact.calls);expected.set("dptr",declaredDptr-edits.length);expected.set(wrapper,(expected.get(wrapper)||0)+edits.length);
   const expectedCalls=Array.from(expected).filter(x=>x[1]>0).sort((a,b)=>lex(a[0],b[0]));
   need(same(calls(after),expectedCalls)&&after.split(" = ").length-1===fact.instructions+10*edits.length,"complete actual callee multiset and instruction increment");
   bodyEdits.push({name,ordinal:fact.ordinal,original_unit_offset:originalOffset,before:U.identity(before),after:U.identity(after),original_ABI:fact.ABI,original_value_slots:Object.keys(types).length,new_value_slots:newSlots,complete_edits:edits,whole_literal_inverse:true,whole_coordinate_inverse:true,complete_original_CFG_unchanged:true});
  }
  changed.set(name,after);metrics.push({name,inlined_calls:edits.length,body:U.identity(after),instructions:fact.instructions+10*edits.length,blocks:fact.blocks,ABI:fact.ABI,calls:calls(after),value_slots:Object.keys(S.signatureTypes(after)).length});
  originalOffset+=before.length;
 }
 need(originalOffset===raw.length&&count===bodyEdits.reduce((n,r)=>n+r.complete_edits.length,0),"all exact original bytes and selected sites covered");
 let candidatePrefix=prefix,removedImport=null;
 const remainingDptr=metrics.reduce((n,r)=>n+(r.calls.find(x=>x[0]==="dptr")||["dptr",0])[1],0);
 if(remainingDptr===0&&Object.hasOwn(parsed.imports,"dptr")){
  const line=dptr.header.replace(/ entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/," external()\n");
  need(candidatePrefix.split(line).length===2,"unique original now-unused dptr import");removedImport={offset:candidatePrefix.indexOf(line),complete_source:line};candidatePrefix=candidatePrefix.replace(line,"");
 }
 const candidate=candidatePrefix+order.map(n=>changed.get(n)).join(""),now=S.parse(candidate,true);
 need(same(now.exports,parsed.exports)&&same(Object.keys(now.definitions),order)&&now.functions===parsed.functions&&now.blocks===parsed.blocks&&now.instructions===parsed.instructions+10*count,"actual transformed complete unit population and cost");
 need(now.functions<=packing.functions&&now.instructions<=packing.instructions&&now.blocks<=packing.blocks&&Object.keys(now.signatures).length<=caps.functions,"all unchanged packing/signature bounds");
 need(Object.entries(now.imports).every(([n,a])=>same(parsed.imports[n],a))&&Object.keys(now.imports).length===Object.keys(parsed.imports).length-(removedImport?1:0),"only provably unused dptr import can disappear");
 for(const n of order)need(same(now.signatures[n],parsed.signatures[n]),"every complete original public ABI retained");
 need(now.definitions[wrapper]===wrapperRaw,"existing local getw forwarder unchanged");
 let restoredPrefix=candidatePrefix;if(removedImport)restoredPrefix=restoredPrefix.slice(0,removedImport.offset)+removedImport.complete_source+restoredPrefix.slice(removedImport.offset);
 need(restoredPrefix===prefix&&restoredPrefix+order.map(n=>parsed.definitions[n]).join("")===raw,"whole original unit inverse including only deleted external declaration");
 const allCallsAfter=metrics.reduce((n,r)=>n+r.calls.reduce((s,x)=>s+x[1],0),0),externalBefore=order.reduce((n,k)=>n+byName.get(k).calls.filter(x=>!Object.hasOwn(parsed.definitions,x[0])).reduce((s,x)=>s+x[1],0),0),externalAfter=metrics.reduce((n,r)=>n+r.calls.filter(x=>!Object.hasOwn(now.definitions,x[0])).reduce((s,x)=>s+x[1],0),0);
 need(allCallsAfter===allCallsBefore&&externalAfter===externalBefore-count,"real unchanged total source calls and exact external reduction");
 return{complete_candidate_source:candidate,complete_actual_facts:metrics,report:{schema:"heptatorch.main3908.dptr-inline.complete-unit-transform.v1",status:"PASS_SOURCE_ONLY",unit:unitName,complete_original_source:U.identity(raw),complete_candidate_source:U.identity(candidate),original_core_function_order:order,selected_dptr_calls:count,original_instruction_quota:quota,complete_body_edits:bodyEdits,complete_skipped_calls:skipped,removed_unused_import:removedImport,functions:now.functions,blocks:now.blocks,instructions_before:parsed.instructions,instructions_after:now.instructions,signatures_before:Object.keys(parsed.signatures).length,signatures_after:Object.keys(now.signatures).length,all_call_sites_before:allCallsBefore,all_call_sites_after:allCallsAfter,external_call_sites_before:externalBefore,external_call_sites_after:externalAfter,complete_dptr_source:dptrRaw,complete_existing_forwarder_source:wrapperRaw,new_core_functions:0,new_objects:0,existing_forwarder_changed:false,original_ABIs_changed:0,whole_body_inverse_modes:2,original_CFGs_changed:0,actual_native_executed:false,actual_ELF_or_stack_qualified:false,actual_performance_qualified:false,qualification:"HOLD"}};
}
return Object.freeze({transform,complete_fixed_inputs:pinned});
}