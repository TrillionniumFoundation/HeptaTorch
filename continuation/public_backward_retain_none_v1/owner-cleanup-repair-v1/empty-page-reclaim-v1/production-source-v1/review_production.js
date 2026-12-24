async function runEmptyPageProductionReview(IO,H) {
  const canon=value=>Array.isArray(value)?value.map(canon):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canon(value[k])])):value;
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  let checks=0;
  function need(ok,message){checks++;if(!ok)throw Error(message);}
  const files=new Map();
  async function read(pin){
    const old=files.get(pin.path);
    if(old){need(same(old.pin,pin),"one exact input identity per path");return old.raw;}
    const raw=await IO.read(pin);
    need(typeof raw==="string"&&same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole immutable input identity");
    files.set(pin.path,{pin,raw});return raw;
  }
  async function batch(pins){
    const results=await Promise.allSettled(pins.map(read));
    for(let i=0;i<results.length;i++)if(results[i].status!=="fulfilled")throw Error(pins[i].path+": "+String(results[i].reason));
    return results.map(x=>x.value);
  }
  const INPUT={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-source-v1/input.json","blob_sha":"b7e199ae7f036d436f31fa2ad926acd468ce1f5d","bytes":44628,"sha256":"fd2da352c5e943943427b433687b84ccb7a5b3ddac27f5502bad0622c886213d"};
  const DERIVATION={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-source-v1/complete-source-derivation.json","blob_sha":"c063f0786356779815dc696579a0478b82605168","bytes":157891,"sha256":"8ac9d6ed4b1f2f5988d11a81278e000cf927686365d38c34eac1523907a42fa2"};
  const I=JSON.parse(await read(INPUT)),D=JSON.parse(await read(DERIVATION));
  const program=await read(I.programs.apply);
  need(same(I.programs.apply,D.program)&&same(INPUT,D.input),"production program and exact input binding");
  await batch(I.fixed_dependencies);
  need(I.fixed_dependencies.length===12&&new Set(I.fixed_dependencies.map(x=>x.path)).size===12,"twelve unique whole direct dependencies");
  need(same(I.fixed_dependencies.map(x=>x.path),I.fixed_dependencies.map(x=>x.path).slice().sort()),"ordered physical dependency closure");
  need(same(I.fixed_dependencies,Object.values(I.fixed).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)),"roles equal complete closure");
  const raw=role=>files.get(I.fixed[role].path).raw;
  const C=JSON.parse(raw("original_contract")),J=JSON.parse(raw("parent_input")),handoff=JSON.parse(raw("handoff"));
  need(same(J.original_contract,I.fixed.original_contract)&&same(J.original_source_proof,I.fixed.original_source_proof)
       &&same(J.programs.apply,I.fixed.parent_helper),"original parent interfaces");
  const parts=JSON.parse(await read(D.original_runtime_parts));
  need(parts.parts_count===21&&parts.parts.length===21,"all original aggregate physical parts");
  const pieces=await batch(parts.parts.map(x=>x.pin));
  let offset=0;
  for(let n=0;n<pieces.length;n++){
    need(parts.parts[n].ordinal===n&&parts.parts[n].byte_offset===offset,"exact original part ordering and byte offset");
    need(pieces[n].length===parts.parts[n].pin.bytes&&/^[\x00-\x7f]*$/.test(pieces[n]),"whole ASCII source part");
    offset+=pieces[n].length;
  }
  const original=pieces.join("");
  const originalIdentity=H.identity(original);
  need(offset===14593108&&same(originalIdentity,D.original_runtime)
       &&same(D.original_runtime,I.before_runtime)&&same(I.before_runtime,J.expected_composed_runtime),"complete original6fa reassembly");
  const before=raw("before_function"),after=raw("after_function");
  const occurrences=(s,t)=>s.split(t).length-1;
  need(before===D.whole_function_route.full_before&&after===D.whole_function_route.full_after,"both complete function bodies retained");
  need(occurrences(original,before)===1&&occurrences(original,after)===0,"one exact complete original function in aggregate");
  const candidate=original.replace(before,after);
  const candidateIdentity=H.identity(candidate);
  need(occurrences(candidate,after)===1&&candidate.replace(after,before)===original,"complete aggregate forward and inverse");
  need(same(candidateIdentity,D.candidate_runtime)&&same(D.candidate_runtime,I.after_runtime),"complete derived aggregate identity");
  const oldUnit=raw("before_unit"),newUnit=raw("after_unit");
  need(occurrences(oldUnit,before)===1&&oldUnit.replace(before,after)===newUnit
       &&occurrences(newUnit,after)===1&&newUnit.replace(after,before)===oldUnit,"whole unit28 forward and inverse");
  need(original.indexOf(before)===D.whole_function_route.aggregate_byte_offset
       &&oldUnit.indexOf(before)===D.whole_function_route.unit_byte_offset,"exact full original byte offsets");
  need(before.slice(0,before.indexOf("\n")+1)===after.slice(0,after.indexOf("\n")+1)
       &&before.startsWith(D.whole_function_route.identical_complete_function_header),"full function header identity");
  function parse(s,unit){
    const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(s);
    need(!!first,"complete HIA source envelope");
    let pos=first[0].length,exports=[];
    if(s.startsWith("exports(",pos)){
      const end=s.indexOf(")\n",pos);need(end>=0,"complete exports row");
      exports=s.slice(pos+8,end).split(",");pos=end+2;
    }
    need((exports.length>0)===unit&&new Set(exports).size===exports.length,"unit or aggregate exports boundary");
    const definitions={},signatures={},imports={},orderedCalls={};
    const header=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
    while(pos<s.length){
      header.lastIndex=pos;const m=header.exec(s);need(!!m,"no unparsed top-level bytes");
      const name=m[1];need(!Object.hasOwn(signatures,name),"unique complete declaration");
      const declarations=m[2]?m[2].split(","):[];
      need(declarations.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x)),"complete parameter types");
      const sig={params:declarations.map(x=>x.split(":")[1]),returns:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[],external:m[5]==="external()"};
      need(sig.params.length<=16&&sig.returns.length<=3&&new Set(sig.effects).size===sig.effects.length,"original parameter/result/effect limits");
      signatures[name]=sig;
      if(sig.external){imports[name]=sig;pos=header.lastIndex;continue;}
      const end=s.indexOf("\nend\n",header.lastIndex);need(end>=0,"complete function end");
      const body=s.slice(pos,end+5);definitions[name]=body;
      const blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
      need(blocks.length>0&&blocks.length<=256&&blocks.every(x=>!x[1]||x[1].split(",").length<=16),"all complete block parameter limits");
      const calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
      need(calls.length===occurrences(body," = call("),"all call sites parsed");
      orderedCalls[name]=calls;pos=end+5;
    }
    need(Object.keys(definitions).length>0&&exports.every(n=>Object.hasOwn(definitions,n)),"complete nonempty local definitions");
    const result={definitions,signatures,imports,exports,orderedCalls,functions:Object.keys(definitions).length,
      blocks:[...s.matchAll(/^block /gm)].length,instructions:occurrences(s," = ")};
    if(unit){
      need(s.length<=1048576&&Object.keys(signatures).length<=256&&result.blocks<=2560&&result.instructions<=8192,"unchanged original source-unit capacities");
      need(Object.values(orderedCalls).flat().every(n=>Object.hasOwn(signatures,n)),"all unit callees declared");
    }else need(Object.keys(imports).length===0,"no aggregate imports");
    return result;
  }
  const oldParsed=parse(original,false),newParsed=parse(candidate,false),oldUnitParsed=parse(oldUnit,true),newUnitParsed=parse(newUnit,true);
  need(same(Object.keys(oldParsed.definitions),Object.keys(newParsed.definitions))
       &&oldParsed.functions===4211&&newParsed.functions===4211,"complete unchanged4211 function roster");
  need(same(oldParsed.signatures,newParsed.signatures),"all complete aggregate signatures/effects unchanged");
  const changed=Object.keys(oldParsed.definitions).filter(n=>oldParsed.definitions[n]!==newParsed.definitions[n]);
  need(same(changed,["ua2019_entry"]),"all4210 other complete bodies remain byte-identical");
  need(oldParsed.definitions.ua2019_entry===before&&newParsed.definitions.ua2019_entry===after,"exact aggregate function identities");
  need(same(oldUnitParsed.signatures,newUnitParsed.signatures)&&same(oldUnitParsed.exports,newUnitParsed.exports)
       &&same(oldUnitParsed.imports,newUnitParsed.imports),"whole unit import/export/signature sets unchanged");
  need(same(Object.keys(oldUnitParsed.definitions),Object.keys(newUnitParsed.definitions))
       &&same(Object.keys(oldUnitParsed.definitions).filter(n=>oldUnitParsed.definitions[n]!==newUnitParsed.definitions[n]),["ua2019_entry"]),"all93 other complete local definitions unchanged");
  const ownership=JSON.parse(raw("original_source_proof")).ownership;
  need(Object.keys(ownership).length===4211&&ownership.ua2019_entry==="scan3920v1_28","complete original owner registry");
  need(Object.keys(oldUnitParsed.definitions).every(n=>ownership[n]==="scan3920v1_28"&&oldParsed.definitions[n]===oldUnitParsed.definitions[n]
       &&newParsed.definitions[n]===newUnitParsed.definitions[n]),"every original/new unit28 function equals its aggregate body");
  function stats(s,p){return {bytes:s.length,functions:p.functions,blocks:p.blocks,instructions:p.instructions,call_sites:occurrences(s," = call(")};}
  const observedCounts={original_identity:originalIdentity,candidate_identity:candidateIdentity,
    runtime_before:stats(original,oldParsed),runtime_after:stats(candidate,newParsed),
    unit_before:stats(oldUnit,oldUnitParsed),unit_after:stats(newUnit,newUnitParsed),
    function_before:{bytes:before.length,functions:1,blocks:[...before.matchAll(/^block /gm)].length,instructions:occurrences(before," = "),call_sites:occurrences(before," = call(")},
    function_after:{bytes:after.length,functions:1,blocks:[...after.matchAll(/^block /gm)].length,instructions:occurrences(after," = "),call_sites:occurrences(after," = call(")},
    complete_unmodified_runtime_functions:4210,changed_functions:changed};
  need(same(observedCounts,D.complete_counts),"all exact complete source counts");
  for(const[k,v]of Object.entries(I.before_counts))need(oldParsed[k]===v,"original complete count "+k);
  for(const[k,v]of Object.entries(I.after_counts))need(newParsed[k]===v,"candidate complete count "+k);
  const external=p=>Object.values(p.orderedCalls).flat().filter(n=>Object.hasOwn(p.imports,n)).length;
  const unitExternal={before:external(oldUnitParsed),after:external(newUnitParsed)};
  need(unitExternal.before===1285&&unitExternal.after===1350&&unitExternal.after-unitExternal.before===65,"all exact changed unit external call-sites");
  need(J.composed_external_call_sites===22177&&I.before_external_source_call_sites===22177
       &&I.after_external_source_call_sites===22177+65,"complete original total plus exact sole unit delta");
  const [generator,checker]=await batch([D.original_production_generator.program,D.typed_source_checker.program]);
  const generated=Function(generator+";return buildEmptyPageReleaseEntry")()(before);
  need(generated.after===after&&generated.before===before&&generated.added_blocks===38,"original production source generator reproduces exact frozen body");
  const typed=Function(checker+";return checkOwnerEntryTypes")()(after,newUnitParsed.signatures);
  need(same(typed,D.typed_source_checker.result)&&same(typed,D.exact_changed_unit_structure.typed_candidate),"original complete typed source checker");
  const oldManifest=JSON.parse(raw("before_manifest")),newManifest=JSON.parse(raw("after_manifest"));
  const encode=x=>JSON.stringify(canon(x),null,2)+"\n";
  need(raw("before_manifest")===D.whole_manifest.full_before&&raw("after_manifest")===D.whole_manifest.full_after
       &&encode(oldManifest)===raw("before_manifest")&&encode(newManifest)===raw("after_manifest"),"whole canonical manifests");
  function applyEdits(value,edits,reverse){
    const result=JSON.parse(JSON.stringify(value));
    for(const e of reverse?edits.slice().reverse():edits){
      let slot=result;for(const part of e.path.slice(0,-1))slot=slot[part];
      const key=e.path.at(-1);need(same(slot[key],reverse?e.after:e.before),"exact complete JSON edit preimage");
      slot[key]=reverse?e.before:e.after;
    }return result;
  }
  need(D.whole_manifest.json_value_edits.length===5
       &&encode(applyEdits(oldManifest,D.whole_manifest.json_value_edits,false))===raw("after_manifest")
       &&encode(applyEdits(newManifest,D.whole_manifest.json_value_edits,true))===raw("before_manifest"),"all five manifest value edits and complete inverse");
  need(oldManifest.units.length===52&&newManifest.units.length===52
       &&oldManifest.units[0].name==="rng03"&&newManifest.units.at(-1).name==="owners","unchanged complete52 unit order/support positions");
  need(same(oldManifest.units.map(x=>x.name),newManifest.units.map(x=>x.name))
       &&same(oldManifest.units.filter(x=>Object.hasOwn(x,"expected_object_sha256")),newManifest.units.filter(x=>Object.hasOwn(x,"expected_object_sha256"))),"all ordered records and original manifest object expectations retained");
  const parent=JSON.parse(JSON.stringify(C.after_source70));
  Object.assign(parent,J.expected_support_files);
  parent["tools/current_runtime/source/manifest.json"]=J.expected_composed_manifest;
  parent["tools/current_runtime/source/runtime.hepta"]=J.expected_composed_runtime;
  for(const[n,pin]of Object.entries(J.expected_composed_runtime_units))parent["tools/current_runtime/source/units/"+n+".hepta"]=pin;
  const final=JSON.parse(JSON.stringify(parent));
  final["tools/current_runtime/source/manifest.json"]=H.identity(raw("after_manifest"));
  final["tools/current_runtime/source/runtime.hepta"]=candidateIdentity;
  final["tools/current_runtime/source/units/scan3920v1_28.hepta"]=H.identity(newUnit);
  need(same(parent,I.parent_source70)&&same(final,I.candidate_source70)
       &&same(parent,D.whole_source70_registry.before)&&same(final,D.whole_source70_registry.after),"complete70 before/after logical registry derivation");
  need(Object.keys(parent).length===70&&Object.keys(final).length===70
       &&same(Object.keys(parent).filter(n=>!same(parent[n],final[n])).sort(),I.changed_source_files),"three changed and67 unchanged source registry entries");
  const future={...J.future_unchanged_object_expectations};delete future["scan3920v1_28.o"];
  need(Object.keys(J.future_unchanged_object_expectations).length===48&&Object.keys(future).length===47
       &&same(future,I.future_unchanged_original_objects)&&same(future,D.future_original_object_expectations)
       &&Object.entries(future).every(([n,pin])=>same(C.products[n],pin)),"all47 future original object expectations from actual fixed contract");
  const utility=raw("parent_helper").slice(raw("parent_helper").indexOf("def need("),raw("parent_helper").indexOf("def bind_input("));
  need(utility===D.copied_original_source_utilities.complete_contiguous_region&&same(H.identity(utility),D.copied_original_source_utilities.identity)
       &&occurrences(program,utility)===1,"all13 original utility functions and complete Custody class byte-identical");
  const beforeBuilder=J.expected_support_files["tools/current_runtime/build.py"];
  need(same(beforeBuilder,H.identity(raw("builder")))&&same(C.limits,I.limits)&&same(C.limits,D.all14_limits),"unchanged complete current62620 builder and all14 limits");
  need(program.includes('builder.check_sources(manifest, root, bind)')
       &&program.includes('actual = whole_tree(custody, candidate, I["candidate_source70"])')
       &&program.includes('same(saved, reread) and raw == encode(reread)')
       &&program.includes('actual_HIA_compilation=False')
       &&program.includes('REPORT_LIMIT = 64 << 20'),"physical full-source, stopped-reader and report contracts are present");
  need(same(handoff.explicit_behavior_changes,I.known_behavior_changes)
       &&same(handoff.explicit_behavior_changes,D.explicit_behavior_changes),"all explicit statistics/reset differences retained");
  need(Object.values(I.authority).every(x=>x===false)&&D.actual_CPython===false
       &&D.actual_HIA_compilation===false&&D.native_numeric_qualification===false
       &&D.compatibility_qualification===false,"no unexecuted process/native/compatibility qualification");
  const allFiles=[...files.values()].map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  return {
    schema:"heptatorch.empty-page-reclaim.hosted-production-review.v1",
    status:"PASS_COMPLETE_HOSTED_SINGLE_FUNCTION_PRODUCTION_DERIVATION_ONLY",
    checks,whole_inputs:allFiles.length,whole_input_bytes:allFiles.reduce((s,x)=>s+x.bytes,0),
    complete_whole_input_pins:allFiles,program:I.programs.apply,input:INPUT,derivation:DERIVATION,
    original_runtime:originalIdentity,candidate_runtime:candidateIdentity,
    complete_counts:observedCounts,unit_external_call_sites:unitExternal,typed_source_result:typed,
    whole_manifests_forward_inverse:true,complete_function_bodies_forward_inverse:true,
    unchanged_functions:4210,unchanged_local_functions:93,unchanged_other_unit_registry_entries:51,
    source70_registry_exact:true,physical_source70_whole_read_in_hosted_review:false,
    production_read_every_physical_source_file_and_original_builder_required:true,
    all14_limits_preserved:true,future_47_object_expectations_retained:true,
    explicit_behavior_changes:handoff.explicit_behavior_changes,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,
    actual_Torch_execution:false,physical_relocation_verification:false,
    native_numeric_qualification:false,compatibility_qualification:false,
    protocol_inputs_or_old_handle_tests_added:false,ref_changes:false,
    original_frozen_suites_unchanged:true
  };
}
