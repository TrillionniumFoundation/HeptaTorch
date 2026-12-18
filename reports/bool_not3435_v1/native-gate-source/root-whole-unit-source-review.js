function checkBoolNativeAllUnitsRoot(source,parsedCore,plan,rng,owners,identity){
 const checks=[];const need=(v,m)=>{if(!v)throw Error("root whole Bool native source: "+m);checks.push(m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const calls=body=>[...body.matchAll(/\{"function"\s*:\s*"(\w+)"\}/g)].map(m=>m[1]);
 const pin=(raw,wanted,label)=>need(equal(identity(raw),wanted),label);
 function splitUnit(raw){
  need(!/[^\x00-\x7f]/.test(raw),"complete unit ASCII");
  const header=/^hia-asm\.v1 hepta\.hia\.program\.v8 (\w+)\nexports\(([\w,]+)\)\n/.exec(raw);need(header,"complete unit preamble");
  const definitions={},imports={},signatures={};let at=header[0].length;
  while(at<raw.length){const end=raw.indexOf("\n",at);need(end>=at,"complete declaration EOF");
   const line=raw.slice(at,end),m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(\w+\))$/.exec(line);need(m,"full unit function declaration");
   need(!Object.hasOwn(signatures,m[1]),"unique unit symbol "+m[1]);const sig=[m[2]?m[2].split(",").map(v=>v.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];signatures[m[1]]=sig;
   if(m[5]==="external()"){imports[m[1]]=sig;at=end+1;}else{const stop=raw.indexOf("\nend\n",end+1);need(stop>=end,"complete whole unit body");definitions[m[1]]=raw.slice(at,stop+5);at=stop+5;}
  }
  need(at===raw.length,"full unit EOF consumed");const ex=header[2].split(",");
  need(new Set(ex).size===ex.length&&ex.every(n=>Object.hasOwn(definitions,n)),"all exported definitions exist once");
  let all=0,external=0;for(const [name,body]of Object.entries(definitions)){const cs=calls(body);need(cs.length===(body.match(/ = call\(/g)||[]).length,"every direct source call parsed "+name);for(const n of cs)need(Object.hasOwn(signatures,n),"full declared ABI for "+name+" -> "+n);all+=cs.length;external+=cs.filter(n=>!Object.hasOwn(definitions,n)).length;}
  return {definitions,signatures,imports,exports:ex,name:header[1],all,external,blocks:(raw.match(/^block /gm)||[]).length,instructions:(raw.match(/ = /g)||[]).length};
 }
 pin(source,plan.source,"entire root-executed Bool3435 aggregate");
 need(parsedCore.order.length===3435&&Object.keys(parsedCore.definitions).length===3435,"complete3435 core census");
 const support=splitUnit(rng),supportNames=new Set(support.exports);
 need(equal([...supportNames].sort(),["cg_putw","rng_next","rng_next64","rng_restore","rng_seed","rng_unit32","rng_unit64","round_bf16","round_f16"]),"same original nine external support symbols");
 const order=[],active=new Set(),done=new Set(),core=parsedCore.definitions;
 function visit(n){if(supportNames.has(n))return;need(Object.hasOwn(core,n)&&!active.has(n),"acyclic complete core function "+n);if(done.has(n))return;active.add(n);for(const dep of [...new Set(calls(core[n]))].sort())visit(dep);active.delete(n);done.add(n);order.push(n);}
 for(const n of parsedCore.order)visit(n);
 need(equal(order,plan.whole_original_topological_function_order),"entire original algorithm topology of new3435 source matches proposed plan");
 const groups=plan.dependency_constrained_regrouping.complete_groups,assigned={};need(groups.length===60,"sixty core groups");
 for(let i=0;i<groups.length;i++){const names=groups[i];need(names.length>0&&names.length<=65,"original group function budget "+i);for(const n of names){need(Object.hasOwn(core,n)&&!Object.hasOwn(assigned,n),"each whole core body assigned once "+n);assigned[n]=i;}}
 need(Object.keys(assigned).length===3435,"all core functions assigned");
 const rawUnits=[{name:"rng03",raw:rng}];
 for(let i=0;i<groups.length;i++){const names=groups[i],local=new Set(names),cs=new Set(names.flatMap(n=>calls(core[n]))),declarations=[];
  for(const n of [...cs].filter(n=>!local.has(n)).sort()){need(supportNames.has(n)||assigned[n]<=i,"original earlier-module dependency "+n);const body=supportNames.has(n)?support.definitions[n]:core[n];need(typeof body==="string","whole external callee header "+n);declarations.push(body.slice(0,body.indexOf("\n")).replace(/ entry\(\w+\)$/," external()")+"\n");}
  const name=plan.prefix+"_"+String(i).padStart(2,"0"),raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>core[n]).join("");rawUnits.push({name,raw});
 }
 rawUnits.push({name:"owners",raw:owners});need(rawUnits.length===62,"whole62 source units emitted from actual body bytes");
 const roster=[],providers={},deps={};let totalCalls=0,totalExternal=0,totalDefs=0;
 for(let i=0;i<rawUnits.length;i++){const {name,raw}=rawUnits[i],u=splitUnit(raw),got={name,path:"units/"+name+".hepta",source:identity(raw),functions:Object.keys(u.definitions).length,signatures:Object.keys(u.signatures).length,blocks:u.blocks,instructions:u.instructions,exports:u.exports,imports:u.imports,complete_defined_function_order:Object.keys(u.definitions)};
  need(equal(got,plan.unit_roster[i]),"complete real emitted unit identity ABI order and cost "+name);
  const lim=plan.unchanged_original_builder_limits;need(got.source.bytes<=lim.source_bytes&&got.signatures<=lim.functions&&got.blocks<=lim.blocks&&got.instructions<=lim.instructions,"unchanged complete unit source limits "+name);
  if(i>0&&i<61)need(got.functions<=65&&got.blocks<=1000&&got.instructions<=3600,"unchanged core packing bounds "+name);
  for(const n of got.exports){need(!Object.hasOwn(providers,n),"unique real exported provider "+n);providers[n]=name;}
  totalCalls+=u.all;totalExternal+=u.external;totalDefs+=got.functions;roster.push(got);
 }
 need(totalDefs===3463&&Object.keys(providers).length===3446,"complete real global definition and export population");
 need(totalCalls===38629&&totalExternal===32060&&totalExternal<32768,"complete measured source call census within original linker prediction bound");
 for(const r of roster){const set=new Set();for(const n of Object.keys(r.imports)){need(providers[n]&&providers[n]!==r.name,"real separate provider "+n);set.add(providers[n]);}deps[r.name]=[...set].sort();}
 need(equal(deps,plan.module_dependencies),"complete module dependencies from actual unit import/export bodies");
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:"bool-not3435-v1",runtime:{path:"runtime.hepta",sha256:identity(source).sha256,functions:3435,blocks:(source.match(/^block /gm)||[]).length,instructions:(source.match(/ = /g)||[]).length},units:roster.map(r=>({name:r.name,path:r.path,sha256:r.source.sha256}))};
 need(equal(manifest,plan.manifest),"complete independent manifest from actual aggregate and62 unit bytes");
 return{schema:"HEPTATORCH_BOOL3435_ROOT_COMPLETE_UNIT_EMISSION_REVIEW_V1",status:"PASS_COMPLETE_HOSTED_SOURCE_EMISSION_ONLY",source:plan.source,full_source_received:true,whole_unit_sources_emitted_and_all62_identities_matched:true,units:roster,complete_core_functions:3435,complete_native_unit_definitions:totalDefs,complete_source_calls:totalCalls,complete_cross_unit_source_calls:totalExternal,global_exports:Object.keys(providers).length,manifest,check_count:checks.length,checks,qualification:{original_hia_source_VM_already_passed_separately:true,new_HIA_execution_in_this_review:false,Python_execution:false,native_compile:false,native_application:false,Torch_execution:false,ELF_relocation_count_received:false,all_original_source_native_process_budgets_unchanged:true}};
}
