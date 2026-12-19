function composeCurrentWideAdamWhole(parentRaw, componentRaw, factsRaw, parserRaw, rngRaw, ownerRaw, identity, stageOnly=false) {
  const need=(x,m)=>{if(!x)throw Error("wide Adam whole source: "+m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>identity(raw);
  need(same(pin(componentRaw),{bytes:1389315,sha256:"ea20f698cb14184433319a9f8295a88bdc773aa4ff5da55a889595c14c31a1e6"}),"fixed entire component");
  need(same(pin(factsRaw),{bytes:3744977,sha256:"8149341040db912dfc111f417afc4257e206e6de0ab2df23375f4e66f5d5958a"}),"fixed entire current facts");
  need(same(pin(parserRaw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"complete original scoped parser");
  const C=JSON.parse(componentRaw),facts=JSON.parse(factsRaw);
  need(same(pin(parentRaw),C.parent)&&same(facts.source,C.parent),"whole c55d parent exact");
  need(same(pin(ownerRaw),C.Owner_source)&&same(pin(rngRaw),C.RNG_source),"entire unchanged Owner and RNG");
  const P=new Function(parserRaw+"\nreturn createScopedSupportReview;")()(identity);
  const before=P.parse(parentRaw),factMap=Object.fromEntries(facts.core.map(f=>[f.name,f]));
  need(before.functions===3777&&same(Object.keys(before.definitions),facts.core.map(f=>f.name)),"complete original source function order");
  for(const[n,b]of Object.entries(before.definitions))need(same(pin(b),factMap[n].body)&&same(before.signatures[n],factMap[n].ABI),"original complete fact "+n);
  const originals={};for(const n of C.changed_parent_functions){need(before.definitions[n]===C.complete_old_originals[n],"entire current body before edit "+n);originals[n]=before.definitions[n];}
  let source=parentRaw;
  const stages=[],coordinates=[];
  function replaceAllWhole(raw,edits,keyFrom,keyTo){
    const rows=edits.map(e=>{const old=e[keyFrom],at=raw.indexOf(old);need(at>=0&&raw.lastIndexOf(old)===at,"one complete whole-body "+keyFrom+" "+e.name);return{...e,at};}).sort((a,b)=>a.at-b.at);
    let cursor=0,out=[],delta=0,coords=[];
    for(const r of rows){need(r.at>=cursor,"disjoint complete replacement ranges");out.push(raw.slice(cursor,r.at),r[keyTo]);coords.push({name:r.name,before_offset:r.at,after_offset:r.at+delta,before_bytes:r[keyFrom].length,after_bytes:r[keyTo].length});cursor=r.at+r[keyFrom].length;delta+=r[keyTo].length-r[keyFrom].length;}
    out.push(raw.slice(cursor));return{raw:out.join(""),coords};
  }
  for(const s of C.stages){
    const prior=pin(source),replacements=s.edits.filter(e=>e.kind==="replace"),additions=s.edits.filter(e=>e.kind==="add");
    for(const e of additions)need(!before.definitions[e.name]&&e.after.startsWith("fn "+e.name+"("),"fresh helper body "+e.name);
    const replaced=replaceAllWhole(source,replacements,"before","after"),suffix=additions.map(e=>e.after).join("");
    const after=replaced.raw+suffix;
    const global=replaceAllWhole(after.slice(0,after.length-suffix.length),replacements,"after","before").raw;
    need(global===source,"whole global inverse "+s.name);
    let restored=after.slice(0,after.length-suffix.length),cursor=0,parts=[];
    for(const c of replaced.coords){const e=replacements.find(x=>x.name===c.name);need(restored.slice(c.after_offset,c.after_offset+c.after_bytes)===e.after,"entire coordinate after body");parts.push(restored.slice(cursor,c.after_offset),e.before);cursor=c.after_offset+c.after_bytes;}
    parts.push(restored.slice(cursor));need(parts.join("")===source,"whole coordinate inverse "+s.name);
    stages.push({name:s.name,before:prior,after:pin(after),replacements:replaced.coords,added_functions:additions.map(e=>e.name),suffix:pin(suffix),suffix_offset:replaced.raw.length,global_inverse:true,coordinate_inverse:true});
    coordinates.push({stage:s.name,replacements:replaced.coords});source=after;
  }
  if (stageOnly===true) return {source,stages,source_identity:pin(source),scope:"COMPLETE_COMPOSITION_BEFORE_SEPARATE_FULL_REVIEW"};
  let inverse=source;
  for(let i=C.stages.length-1;i>=0;i--){
    const s=C.stages[i],suffix=s.edits.filter(e=>e.kind==="add").map(e=>e.after).join("");
    need(inverse.endsWith(suffix),"complete inverse suffix "+s.name);
    inverse=replaceAllWhole(inverse.slice(0,inverse.length-suffix.length),s.edits.filter(e=>e.kind==="replace"),"after","before").raw;
    need(same(pin(inverse),stages[i].before),"each complete staged inverse "+s.name);
  }
  need(inverse===parentRaw,"all six inverse stages recover entire c55d parent");
  inverse=null;
  const after=P.parse(source),rng=P.parse(rngRaw,true),owners=P.parse(ownerRaw,true);
  need(after.functions===3870&&Object.keys(after.definitions).length===3777+93,"complete successor function population");
  const added=Object.keys(after.definitions).filter(n=>!before.definitions[n]),changed=Object.keys(before.definitions).filter(n=>after.definitions[n]!==before.definitions[n]);
  need(same(added,C.added_functions)&&same([...changed].sort(),[...C.changed_parent_functions].sort()),"only exact ninety-three additions and twenty current replacements");
  for(const[n,b]of Object.entries(before.definitions)){need(same(after.signatures[n],before.signatures[n]),"all3777 original ABIs preserved "+n);if(!changed.includes(n))need(after.definitions[n]===b,"all3757 untouched original bodies "+n);}
  for(const[n,b]of Object.entries(C.complete_final_replacements))need(after.definitions[n]===b,"final full replacement "+n);
  for(const[n,b]of Object.entries(C.complete_final_additions))need(after.definitions[n]===b,"final full helper "+n);
  const modules={aggregate:after,rng03:rng,owners},providers={};
  for(const n of Object.keys(after.definitions))providers[n]="aggregate";
  for(const n of rng.exports){need(!providers[n],"unique RNG export "+n);providers[n]="rng03";}
  for(const n of owners.exports){need(!providers[n],"unique Owner export "+n);providers[n]="owners";}
  function resolve(scope,name){
    if(modules[scope].definitions[name])return[scope,name];
    need(providers[name]&&providers[name]!==scope,"complete external provider "+scope+"::"+name);
    const target=providers[name];
    if(scope!=="aggregate")need(modules[scope].imports[name]&&same(modules[scope].imports[name],modules[target].signatures[name]),"exact support import ABI "+scope+"::"+name);
    return[target,name];
  }
  need(Object.keys(owners.imports).length===21&&rng.functions===18&&owners.functions===10,"unchanged original21 imports/18+10 support functions");
  const allRows=[],allNodes={},ssaLimit=2047;
  for(const[scope,mod]of Object.entries(modules))for(const[n,b]of Object.entries(mod.definitions)){
    const types=P.signatureTypes(b),blockMatches=[...b.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)],blocks={},decl=[];
    for(const m of blockMatches){need(!Object.hasOwn(blocks,m[1]),"unique block label "+n);const args=m[2]?m[2].split(",").map(x=>x.split(":")):[];blocks[m[1]]=args.map(x=>x[1]);decl.push(...args.map(x=>x[0]));}
    let assignments=0,calls=0,edges=0,targets=[];
    for(const line of b.split("\n")){
      if(line.startsWith("  ")&&line.includes(" = ")){const lhs=line.slice(2,line.indexOf(" = "));if(lhs!=="_"){decl.push(...lhs.replace(/^\(|\)$/g,"").split(",").map(x=>x.split(":")[0]));}assignments++;}
      if(line.includes(" = call(")){
        const m=/^  (.+) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(line);need(m,"complete call instruction "+n);
        const args=m[2]?m[2].split(","):[],[ts,tn]=resolve(scope,m[3]),sig=modules[ts].signatures[tn];
        need(args.every(x=>Object.hasOwn(types,x))&&same(args.map(x=>types[x]),sig[0])&&same(m[1].split(",").map(x=>x.split(":")[1]),sig[1]),"all actual argument/result types "+scope+"::"+n+" -> "+ts+"::"+tn);
        calls++;targets.push(ts+"::"+tn);
      }
      if(line.startsWith("  jump ")||line.startsWith("  branch ")){
        const isBranch=line.startsWith("  branch "),ts=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];
        need(ts.length===(isBranch?2:1),"entire CFG terminator "+n);
        if(isBranch){const cond=/^  branch ([A-Za-z_][A-Za-z0-9_]*) /.exec(line);need(cond&&types[cond[1]]==="bool","typed branch condition "+n);}
        for(const t of ts){const args=t[2]?t[2].split(","):[];need(Object.hasOwn(blocks,t[1])&&args.every(x=>Object.hasOwn(types,x))&&same(args.map(x=>types[x]),blocks[t[1]]),"complete CFG edge types/arity "+n);edges++;}
      }
      if(line.startsWith("  ret(")){const m=/^  ret\(([^()]*)\)$/.exec(line);need(m,"complete return "+n);const a=m[1]?m[1].split(","):[];need(a.every(x=>Object.hasOwn(types,x))&&same(a.map(x=>types[x]),mod.signatures[n][1]),"all returned result types "+n);}
    }
    need(new Set(decl).size===decl.length,"original unique block/instruction SSA names "+scope+"::"+n);
    const highest=Math.max(0,Object.keys(types).length-1);need(highest<=ssaLimit,"original highest SSA limit "+scope+"::"+n);
    need(blockMatches.length>0&&blockMatches.length<=256&&Object.values(blocks).every(x=>x.length<=16),"original per-function block/argument bounds");
    allRows.push({scope,name:n,body:pin(b),signature:mod.signatures[n],blocks:blockMatches.length,instructions:assignments,call_sites:calls,CFG_edges:edges,highest_ssa_slot:highest,original_body_unchanged:scope!=="aggregate"||(!changed.includes(n)&&!!before.definitions[n])});
    allNodes[scope+"::"+n]=[...new Set(targets)];
  }
  const active=new Set(),done=new Set();
  function visit(n){need(!active.has(n),"whole scoped DAG no recursion");if(done.has(n))return;need(allNodes[n],"whole scoped node exists");active.add(n);for(const t of allNodes[n])visit(t);active.delete(n);done.add(n);}
  for(const n of Object.keys(allNodes))visit(n);
  need(done.size===3898,"all3870+18+10 scoped functions checked");
  const supportCheck={Owner:pin(ownerRaw),RNG:pin(rngRaw),imports:owners.imports,all_existing_21_imports_bound_to_actual_successor:true,Owner_changed:false,RNG_changed:false};
  const report={schema:"heptatorch.current-c55d-wide-adam.whole-source.v1",status:"PASS_COMPLETE_3870_WIDE_ADAM_SOURCE_ONLY",
    parent:pin(parentRaw),source:pin(source),parent_functions:3777,functions:3870,unchanged_parent_functions:3757,changed_parent_functions:changed,added_functions:added,
    entire_six_stage_whole_inverse:true,entire_six_stage_coordinate_inverse:true,stages,
    complete_body_ABI_CFG_SSA_call_rows:allRows,complete_scoped_DAG_nodes:done.size,
    aggregate_call_sites:allRows.filter(x=>x.scope==="aggregate").reduce((a,x)=>a+x.call_sites,0),
    highest_SSA_slot:Math.max(...allRows.map(x=>x.highest_ssa_slot)),highest_SSA_limit:ssaLimit,
    complete_support_binding:supportCheck,original_native_limits:C.original_native_limits,original_packing_limits:C.original_packing_limits,
    published_current_case_objects_changed:false,original_Adam16_gates_changed:false,
    original_Python_checkers_executed:false,compiler_executed:false,linker_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
    physical_native_image:null,partition_64_objects_verified:false,old_numerical_qualification_transferred:false,
    previous_four_platform_math_differences_preserved:C.prior_four_platform_math_differences_identity,qualification:"HOLD"};
  return{source,report};
}
