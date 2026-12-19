function reviewMain3884Step64Whole(source, checkpointRaw, componentRaw, factsRaw, parserRaw, rngRaw, ownerRaw, identity) {
  let checks=0;
  const need=(v,m)=>{checks++;if(!v)throw Error("main3884 complete source review: "+m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>identity(raw);
  need(same(pin(checkpointRaw),{bytes:2706228,sha256:"83d56a92787e283a48418587f099e3020865c005d254d1e1ee0a0cd3ddd55f7e"}),"complete original composition report");
  need(same(pin(componentRaw),{bytes:477385,sha256:"593acf9679854b60b679a2cb0cbd19b288fcbf56390f432ca3393e8bef1a6e9a"}),"complete exact component");
  need(same(pin(factsRaw),{bytes:3838139,sha256:"39c1ac14a8b5ec2d773cfdcd39bfc16d95dcf6ee29cbe9f4e3e2dcca84030659"}),"complete original3870 fact table");
  need(same(pin(parserRaw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"entire unchanged scoped parser");
  const checkpoint=JSON.parse(checkpointRaw),C=JSON.parse(componentRaw),facts=JSON.parse(factsRaw);
  need(same(pin(source),{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"})&&same(pin(source),checkpoint.source),"complete constructed3884 source");
  need(same(checkpoint.parent,C.parent)&&same(facts.source,C.parent),"complete same original parent");
  need(same(pin(ownerRaw),C.Owner_source)&&same(pin(rngRaw),C.RNG_source),"unchanged complete Owner/RNG");
  const fragment=C.append_order.map(n=>C.complete_additions[n]).join("");
  need(same(pin(fragment),C.append_identity)&&source.endsWith(fragment)&&source.length-fragment.length===checkpoint.suffix_offset,"complete exact appended suffix and byte range");
  let global=source.slice(0,checkpoint.suffix_offset);
  for(const e of [...checkpoint.complete_dispatch_body_coordinates].reverse()){
    need(global.split(e.after).length-1===1,"one complete inverse public body "+e.name);
    global=global.replace(e.after,e.before);
  }
  const core=source.slice(0,checkpoint.suffix_offset),parts=[];let cursor=0;
  for(const e of checkpoint.complete_dispatch_body_coordinates){
    need(e.after_offset>=cursor&&core.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"complete actual changed coordinate "+e.name);
    parts.push(core.slice(cursor,e.after_offset),e.before);cursor=e.after_offset+e.after.length;
  }
  parts.push(core.slice(cursor));const parentRaw=parts.join("");
  need(parentRaw===global&&same(pin(parentRaw),C.parent),"entire global and coordinate parent inverse");
  const P=new Function(parserRaw+"\nreturn createScopedSupportReview;")()(identity);
  const before=P.parse(parentRaw),after=P.parse(source),rng=P.parse(rngRaw,true),owners=P.parse(ownerRaw,true);
  need(before.functions===3870&&after.functions===3884&&same(Object.keys(before.definitions),facts.core.map(f=>f.name)),"complete original and new populations");
  const factMap=Object.fromEntries(facts.core.map(f=>[f.name,f]));
  const changed=Object.keys(before.definitions).filter(n=>before.definitions[n]!==after.definitions[n]),added=Object.keys(after.definitions).filter(n=>!before.definitions[n]);
  need(same(changed,["entry","frame_valid"])&&same(added,C.append_order),"only2 complete original replacements and14 additions");
  for(const [n,b]of Object.entries(before.definitions)){
    need(same(pin(b),factMap[n].body)&&same(before.signatures[n],factMap[n].ABI),"complete original body/ABI "+n);
    need(same(before.signatures[n],after.signatures[n]),"all3870 original ABIs unchanged "+n);
    if(!changed.includes(n))need(after.definitions[n]===b,"all3868 complete old bodies unchanged "+n);
  }
  for(const [n,b]of Object.entries(C.complete_replacements))need(after.definitions[n]===b,"complete public replacement "+n);
  for(const [n,b]of Object.entries(C.complete_additions))need(after.definitions[n]===b,"entire original donor addition "+n);
  for(const n of ["entry","frame_valid"])need(after.definitions["adam_scalar67_previous_"+n].replace("fn adam_scalar67_previous_"+n+"(","fn "+n+"(")===before.definitions[n],"complete original public alias "+n);
  for(const row of checkpoint.complete_current_direct_dependency_bodies)need(after.definitions[row.name]===row.complete_current_body&&same(pin(after.definitions[row.name]),row.body)&&same(after.signatures[row.name],row.ABI),"all68 full direct bodies/ABI "+row.name);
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
  need(done.size===3912,"all3884+18+10 scoped functions checked");
  const complete_Owner_import_bindings=[];
  for(const[n,sig]of Object.entries(owners.imports)){
    const scope=providers[n];need(scope&&same(modules[scope].signatures[n],sig),"all21 complete Owner imports resolve exactly "+n);
    complete_Owner_import_bindings.push({name:n,provider:scope,ABI:sig,complete_actual_body:pin(modules[scope].definitions[n]),original_parent_ABI_preserved:scope==="aggregate"?same(before.signatures[n],sig):null});
  }
  const directClosure=roots=>{
    const todo=[...roots],seen=new Set();
    while(todo.length){const n=todo.pop();if(seen.has(n))continue;need(Object.hasOwn(allNodes,n),"closure node exists");seen.add(n);for(const c of allNodes[n])todo.push(c);}
    return [...seen].sort();
  };
  const closure=directClosure(C.append_order.map(n=>"aggregate::"+n));
  const rowByName=Object.fromEntries(allRows.map(x=>[x.scope+"::"+x.name,x]));
  const fullClosureRows=closure.map(n=>rowByName[n]);
  const report={schema:"heptatorch.current3884-step64.whole-source-review.v1",status:"PASS_COMPLETE_3884_STEP64_SOURCE_ONLY",
    parent:pin(parentRaw),source:pin(source),parent_functions:3870,functions:3884,unchanged_parent_functions:3868,changed_parent_functions:changed,added_functions:added,
    whole_global_inverse:true,whole_coordinate_inverse:true,original_header_preserved:true,
    complete_body_ABI_CFG_SSA_call_rows:allRows,complete_scoped_DAG_nodes:done.size,complete_new_protocol_transitive_dependency_rows:fullClosureRows,
    aggregate_call_sites:allRows.filter(x=>x.scope==="aggregate").reduce((s,x)=>s+x.call_sites,0),
    highest_SSA_slot:Math.max(...allRows.map(x=>x.highest_ssa_slot)),highest_SSA_limit:ssaLimit,complete_Owner_import_bindings,
    complete_support_binding:{Owner:pin(ownerRaw),RNG:pin(rngRaw),imports:owners.imports,all_existing_21_imports_bound_to_actual_successor:true,Owner_changed:false,RNG_changed:false},
    original_native_limits:C.original_native_limits,original_packing_limits:C.original_packing_limits,
    original_48_8_cases_changed:false,original_Adam16_gates_changed:false,
    previous_four_platform_math_differences_preserved:C.prior_four_platform_math_differences_identity,
    original_Python_checkers_executed:false,compiler_executed:false,linker_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
    physical_native_image:null,partition_64_objects_verified:false,old_numerical_qualification_transferred:false,qualification:"HOLD",
    construction_report:pin(checkpointRaw),validation_scope:"complete source declarations, bodies, ABI, CFG, SSA and transitive call DAG; intrinsic numeric/runtime behavior requires independent execution"};
  report.checks=checks;
  return report;
}
