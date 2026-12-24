async function runUnifiedEmptyPageSourceReview(IO, H) {
  const DERIVATION = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/complete-derivation.json","blob_sha":"7f60dce1088a653f0dfe1e2dc01e698d3384b657","bytes":102314,"sha256":"0378397ae5c3bc94f63a74a0f2554931e778703c1f2356da5ab67a3416cb0c35"};
  let checks = 0;
  const facts = new Map(), cache = new Map();
  function need(ok, message) { checks++; if (!ok) throw Error(message); }
  function canonical(v) {
    if (Array.isArray(v)) return v.map(canonical);
    if (v && typeof v === "object")
      return Object.fromEntries(Object.keys(v).sort().map(k => [k, canonical(v[k])]));
    return v;
  }
  const eq = (a,b) => JSON.stringify(canonical(a)) === JSON.stringify(canonical(b));
  const enc = v => JSON.stringify(canonical(v), null, 2) + "\n";
  const id = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  async function read(p) {
    const key = p.path + "\0" + p.blob_sha;
    if (cache.has(key)) return cache.get(key);
    const raw = await IO.read(p), actual = H.identity(raw);
    need(eq(actual,id(p)), "whole immutable input " + p.path);
    facts.set(key,{path:p.path,...actual}); cache.set(key,raw); return raw;
  }
  function py(raw,name,kind="def") {
    const start = raw.indexOf(kind + " " + name + (kind==="def"?"(":""));
    need(start>=0, "complete Python declaration " + name);
    const next = raw.slice(start+1).search(/\n(?:def |class )/);
    return (next<0?raw.slice(start):raw.slice(start,start+1+next)).trimEnd()+"\n";
  }
  function parse(raw,unit=false) {
    const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);
    need(first!==null,"whole HIA header");
    let pos=first[0].length, exports=[];
    if(raw.startsWith("exports(",pos)){const end=raw.indexOf(")\n",pos);need(end>=0,"exports close");exports=raw.slice(pos+8,end).split(",");pos=end+2;}
    need(Boolean(exports.length)===unit,"exact aggregate/unit envelope");
    const header=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
    const defs={},imports={},headers={};let blocks=0,ins=0;
    while(pos<raw.length){
      header.lastIndex=pos;const m=header.exec(raw);need(m!==null,"complete declaration cursor");
      const name=m[1];need(!(name in headers),"unique declaration "+name);headers[name]=m[0];
      if(m[5]==="external()"){imports[name]=m[0];pos=header.lastIndex;continue;}
      const end=raw.indexOf("\nend\n",header.lastIndex);need(end>=0,"whole function end "+name);
      const body=raw.slice(pos,end+5);defs[name]=body;
      const n=(body.match(/^block /gm)||[]).length;need(n>0&&n<=256,"original per-function block limit "+name);
      blocks+=n;ins+=body.split(" = ").length-1;pos=end+5;
    }
    need(!unit||Object.keys(headers).length<=256,"original256 declarations");
    return{defs,imports,headers,exports,functions:Object.keys(defs).length,blocks,instructions:ins};
  }
  const calls=raw=>[...raw.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
  const D=JSON.parse(await read(DERIVATION)), I=JSON.parse(await read(D.input));
  need(D.actual_CPython===false&&D.actual_HIA_compilation===false&&D.native_numeric_qualification===false
       &&D.new_protocol_or_memory_tests_added===false,"SOURCE-only construction scope");
  const raws={};
  for(let i=0;i<I.files.length;i+=6){
    const rows=I.files.slice(i,i+6), done=await Promise.allSettled(rows.map(read));
    const errors=[];
    for(let n=0;n<rows.length;n++){if(done[n].status==="fulfilled")raws[rows[n].path]=done[n].value;else errors.push(rows[n].path+": "+String(done[n].reason));}
    need(errors.length===0,errors.join("\n"));
  }
  need(I.files.length===334&&Object.keys(raws).length===334&&I.python_count===169
       &&I.files.filter(p=>p.path.endsWith(".py")).length===169
       &&I.full_file_bytes===20739198&&I.files.reduce((n,p)=>n+p.bytes,0)===20739198,
       "entire334/169 fixed input population");
  need(eq(I.files.map(p=>p.path),I.files.map(p=>p.path).sort())
       &&new Set(I.files.map(p=>p.path)).size===334,"ordered unique paths");
  const P=raws[D.program.path], old=raws[D.unchanged_old70_program.path];
  need(P===D.producer_recomposition.full_after&&old===D.producer_recomposition.full_before
       &&eq(I.programs.apply,D.program),"whole original/final production recomposition");
  for(const row of D.producer_recomposition.unchanged_complete_functions)
    need(py(P,row.name)===py(old,row.name)&&eq(H.identity(py(P,row.name)),row.identity),
         "whole unchanged ordinary utility "+row.name);
  need(py(P,"Custody","class")===py(old,"Custody","class"),"complete original Custody class");
  const W=JSON.parse(raws[I.fixed.parent_source_workflow_input.path]),
        CW=JSON.parse(raws[I.fixed.parent_cold_workflow_input.path]),
        L=JSON.parse(raws[I.fixed.legacy_input.path]),
        K=JSON.parse(raws[I.fixed.parent_input.path]),
        C=JSON.parse(raws[I.fixed.original_contract.path]),
        J=JSON.parse(raws[L.fixed.parent_input.path]),
        packet=JSON.parse(raws[I.fixed.function_packet.path]),
        composition=JSON.parse(raws[I.fixed.composition_derivation.path]);
  const reg={};
  for(const p of [...W.files,...L.fixed_dependencies,L.programs.apply,I.fixed.legacy_input,...Object.values(I.fixed),I.programs.apply]){
    need(!reg[p.path]||eq(reg[p.path],p),"exact retained dependency "+p.path);reg[p.path]=p;
  }
  need(eq(I.files,Object.keys(reg).sort().map(k=>reg[k]))&&W.file_count===322&&W.python_count===167
       &&W.full_file_bytes===19116867,"no original322 path or identity replaced");
  need(eq(W.core_input,I.fixed.parent_input)&&eq(W.core_program,I.fixed.parent_program)
       &&eq(CW.source_workflow_input,I.fixed.parent_source_workflow_input)
       &&eq(CW.core_input,W.core_input)&&eq(CW.core_program,W.core_program),
       "both existing actual parent layouts bind the same exact producer");
  const contracts=[W,CW].map(w=>Object.fromEntries(["architecture","job","current_checkout","retained_checkout","scope_basename"].map(k=>[k,w.execution[k]])));
  need(eq(contracts,I.parent_context_contracts)&&eq(contracts,D.parent_context_contracts)
       &&contracts[0].job==="operator-inputs-union-fixture-source"
       &&contracts[1].job==="operator-inputs-union-cold","two explicit original job identities");
  for(const literal of [
    'same(parent, observed)', 'custody.read(repository / ".git/HEAD")',
    'custody.read(retained / ".git/HEAD")', 'parent_scope.name == selected["scope_basename"]',
    'output.parent == parent_scope.parent','output.name == parent_scope.name + "-empty-page-source"',
    'R.stopped(A, parent_custody, S, directory, argv, 2040, value, {0})',
    'U.read_stage(A, parent_custody, repository, parent_scope, W, "run", phases["apply"])',
    'U.read_stage(A, parent_custody, repository, parent_scope, W, "read", phases["read"])',
    'U.read_source(A, parent_custody, R, repository, parent_scope, W, K)',
    'read_parent_source(repository, I, parent_scope)',
    'old.source_contract(repository, L, custody)',
    'raw == encode(reread)', 'REPORT_LIMIT = 64 << 20'])
    need(P.includes(literal),"concrete production interface: "+literal);
  need(!/os\.environ\s*\[.*?\]\s*=|os\.putenv|Q\.source_state/.test(P),
       "no environment rewriting or old fixed-job cold admission");
  const source=JSON.parse(await read(D.original_source_parts));
  need(source.parts_count===21&&source.parts.length===21,"all original aggregate parts");
  let base="",offset=0;
  for(let n=0;n<source.parts.length;n++){
    const row=source.parts[n],raw=await read(row.pin);
    need(row.ordinal===n&&row.byte_offset===offset&&raw.length===row.pin.bytes
         &&/^[\x00-\x7f]*$/.test(raw),"exact byte offset and whole ASCII HIA part");
    base+=raw;offset+=row.pin.bytes;
  }
  need(eq(H.identity(base),id(source.logical_original))&&offset===14593108,
       "complete original6fa aggregate reassembled, not just part markers");
  let inputs=base;
  for(const row of packet.changed_functions){
    need(inputs.split(row.before_body).length===2,"one original backward preimage "+row.name);
    need(eq(H.identity(row.before_body),row.before_identity)&&eq(H.identity(row.body),row.identity),
         "whole backward function identities "+row.name);
    inputs=inputs.replace(row.before_body,row.body);
  }
  for(const row of packet.new_functions){need(eq(H.identity(row.body),row.identity),"complete new function "+row.name);inputs+=row.body;}
  need(eq(H.identity(inputs),composition.inputs_runtime),"complete reachable inputs aggregate");
  let parent=inputs;
  for(const row of composition.operator_three_complete_routes){
    need(parent.split(row.before.body).length===2,"one operator full preimage "+row.name);
    need(eq(H.identity(row.before.body),id(row.before))&&eq(H.identity(row.after.body),id(row.after)),
         "whole operator body identities "+row.name);
    parent=parent.replace(row.before.body,row.after.body);
  }
  need(eq(H.identity(parent),I.before_runtime)&&eq(I.before_runtime,K.final_runtime),
       "complete reconstructed acb9 parent");
  let inverse=parent;
  for(const row of [...composition.operator_three_complete_routes].reverse())inverse=inverse.replace(row.after.body,row.before.body);
  for(const row of [...packet.new_functions].reverse()){
    need(inverse.endsWith(row.body),"exact original appended function order");inverse=inverse.slice(0,-row.body.length);
  }
  for(const row of [...packet.changed_functions].reverse())inverse=inverse.replace(row.body,row.before_body);
  need(inverse===base,"entire4230 construction inverses to every original6fa byte");
  const before=raws[I.fixed.before_function.path],after=raws[I.fixed.after_function.path],
        unitBefore=raws[I.fixed.before_unit.path],unitAfter=raws[I.fixed.after_unit.path];
  need(parent.split(before).length===2&&!parent.includes(after)&&unitBefore.split(before).length===2,
       "same single full original ua2019_entry in acb9 and whole unit28");
  const candidate=parent.replace(before,after);
  need(candidate.split(after).length===2&&candidate.replace(after,before)===parent
       &&eq(H.identity(candidate),I.after_runtime),"complete new aggregate and exact inverse");
  need(unitBefore.replace(before,after)===unitAfter&&unitAfter.replace(after,before)===unitBefore,
       "complete unit28 forward and inverse");
  const a=parse(parent),b=parse(candidate),u=parse(unitBefore,true),v=parse(unitAfter,true);
  need(a.functions===4230&&b.functions===4230
       &&eq(Object.keys(a.defs),Object.keys(b.defs))
       &&eq(Object.keys(a.defs).filter(n=>a.defs[n]!==b.defs[n]),["ua2019_entry"]),
       "exactly one changed function and all other4229 complete bodies identical");
  need(eq(a.headers,b.headers)&&eq(u.headers,v.headers)&&eq(u.imports,v.imports)
       &&eq(u.exports,v.exports),"all complete declaration/ABI headers retained");
  need(eq({functions:a.functions,blocks:a.blocks,instructions:a.instructions},I.before_counts)
       &&eq({functions:b.functions,blocks:b.blocks,instructions:b.instructions},I.after_counts)
       &&u.functions===94&&v.functions===94&&Object.keys(v.headers).length===256
       &&u.blocks===1424&&v.blocks===1462&&u.instructions===6671&&v.instructions===7010,
       "complete aggregate/unit counts under unchanged limits");
  for(const n of Object.keys(u.defs))need(u.defs[n]===a.defs[n]&&v.defs[n]===b.defs[n],"entire unit28 body belongs to both aggregates "+n);
  const own=packet.complete_function_ownership;
  need(Object.keys(own).length===4230&&eq(Object.keys(own).sort(),Object.keys(a.defs).sort()),
       "complete4230 ownership matches whole parsed aggregate");
  for(const row of packet.new_functions.concat(packet.changed_functions))
    need(a.defs[row.name]===row.body&&b.defs[row.name]===row.body,"complete original backward body retained "+row.name);
  for(const row of composition.operator_three_complete_routes)
    need(a.defs[row.name]===row.after.body&&b.defs[row.name]===row.after.body,"complete operator repair retained "+row.name);
  const rng=await read(D.original_rng),r=parse(rng,true),ownerRaw=raws[composition.replacement_support.owner.path],
        o=parse(ownerRaw,true),providers=new Set(Object.keys(own).concat(r.exports));
  need(r.functions===18&&r.exports.length===9&&Object.keys(r.imports).length===0
       &&calls(rng).length===54&&calls(rng).every(n=>n in r.defs),"whole original rng support has only local calls");
  let e0=0,e1=0;
  for(const [n,body] of Object.entries(a.defs)){
    for(const target of calls(body)){need(providers.has(target),"whole target provider "+target);if(own[target]!==own[n])e0++;}
    for(const target of calls(b.defs[n])){need(providers.has(target),"whole final target provider "+target);if(own[target]!==own[n])e1++;}
  }
  const ownerExternal=calls(ownerRaw).filter(n=>n in o.imports).length;
  const x0=calls(unitBefore).filter(n=>n in u.imports).length,x1=calls(unitAfter).filter(n=>n in v.imports).length;
  need(e0===22340&&e1===22405&&ownerExternal===58&&x0===1285&&x1===1350
       &&e0+ownerExternal===22398&&e1+ownerExternal===22463,
       "complete external source-call recount; no physical RELA claim");
  const oldManifest=JSON.parse(raws[I.fixed.before_manifest.path]),
        expected=JSON.parse(raws[I.fixed.before_manifest.path]);
  expected.name+="-empty-page-reclaim-experimental-v1";
  Object.assign(expected.runtime,I.after_counts,{sha256:I.after_runtime.sha256});
  expected.units.find(row=>row.name==="scan3920v1_28").sha256=I.fixed.after_unit.sha256;
  need(enc(expected)===raws[I.fixed.after_manifest.path]&&expected.units.length===53,
       "complete53 manifest reconstruction");
  const back=JSON.parse(raws[I.fixed.after_manifest.path]);
  back.name=oldManifest.name;back.runtime=oldManifest.runtime;
  back.units.find(row=>row.name==="scan3920v1_28").sha256=I.fixed.before_unit.sha256;
  need(enc(back)===raws[I.fixed.before_manifest.path],"every original manifest byte restored");
  const legacy=JSON.parse(JSON.stringify(C.after_source70));
  Object.assign(legacy,J.expected_support_files);
  legacy["tools/current_runtime/source/manifest.json"]=J.expected_composed_manifest;
  legacy["tools/current_runtime/source/runtime.hepta"]=J.expected_composed_runtime;
  for(const[n,p]of Object.entries(J.expected_composed_runtime_units))legacy["tools/current_runtime/source/units/"+n+".hepta"]=p;
  need(eq(legacy,L.parent_source70)&&Object.keys(legacy).length===70,"whole original70 logical registry");
  const p71=JSON.parse(JSON.stringify(legacy));
  p71["tools/current_runtime/build.py"]=id(composition.replacement_support.builder);
  p71["tools/current_runtime/source/manifest.json"]=id(I.fixed.before_manifest);
  p71["tools/current_runtime/source/runtime.hepta"]=I.before_runtime;
  for(const[n,p]of Object.entries(composition.final_units))p71["tools/current_runtime/source/units/"+n+".hepta"]=id(p);
  need(eq(p71,I.parent_source71)&&Object.keys(p71).length===71
       &&oldManifest.units.every(row=>p71["tools/current_runtime/source/"+row.path].sha256===row.sha256),
       "complete parent71 identity registry and every53 manifest binding");
  const final=JSON.parse(JSON.stringify(p71));
  final["tools/current_runtime/source/runtime.hepta"]=I.after_runtime;
  final["tools/current_runtime/source/manifest.json"]=id(I.fixed.after_manifest);
  final["tools/current_runtime/source/units/scan3920v1_28.hepta"]=id(I.fixed.after_unit);
  need(eq(final,I.candidate_source71)
       &&eq(Object.keys(p71).filter(n=>!eq(p71[n],final[n])).sort(),I.changed_source_files),
       "only three complete source files change");
  const objects=JSON.parse(JSON.stringify(K.future_original46_objects));
  need(Object.keys(objects).length===46&&objects["scan3920v1_28.o"],"original46 object domain");
  delete objects["scan3920v1_28.o"];
  need(Object.keys(objects).length===45&&eq(objects,I.future_unchanged_original_objects)
       &&Object.entries(objects).every(([n,p])=>eq(p,C.products[n])),"exact surviving45 original object expectations");
  need(eq(K.final_client14,I.parent_client14)&&eq(I.parent_client14,I.candidate_client14)
       &&Object.keys(I.parent_client14).length===14,"unchanged complete final9bf client14");
  const carriers={};
  for(const[n,p]of Object.entries(I.parent_client14)){
    const row=I.files.find(x=>eq(id(x),p));need(row&&eq(H.identity(raws[row.path]),p),"complete final client carrier "+n);
    carriers[n]=row;
  }
  need(eq(I.complete_preservation.all14_limits,C.limits)&&Object.keys(C.limits).length===14
       &&I.authority.compatibility_qualification===false&&I.authority.native_numeric_qualification===false,
       "all original limits and explicit unqualified experimental scope");
  return {
    schema:"heptatorch.operator-inputs-empty-page-reclaim.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_SOURCE_DERIVATION_ONLY",checks,
    complete_whole_inputs:[...facts.values()].sort((a,b)=>a.path.localeCompare(b.path)),
    complete_input_count:facts.size,complete_input_bytes:[...facts.values()].reduce((n,p)=>n+p.bytes,0),
    program:D.program,input:D.input,full_runtime_before:I.before_runtime,full_runtime_after:I.after_runtime,
    counts_before:I.before_counts,counts_after:I.after_counts,
    unchanged_complete_functions:4229,complete_units:53,unchanged_complete_unit_sources:52,
    changed_source_files:I.changed_source_files,unchanged_source_files:68,
    whole_unit28_before:id(I.fixed.before_unit),whole_unit28_after:id(I.fixed.after_unit),
    source_external_calls:{runtime_before:e0,runtime_after:e1,owners:ownerExternal,rng03:0,
                           before:e0+ownerExternal,after:e1+ownerExternal,unit_before:x0,unit_after:x1},
    complete_original45_object_expectations:objects,complete_final14_carriers:carriers,
    exact_parent_context_contracts:contracts,new_output_parent:"parent_scope.parent",
    new_output_basename:'parent_scope.name + "-empty-page-source"',
    full_forward_inverse_runtime_unit_and_manifest:true,
    original70_P_and_original53_parent506_programs_unchanged:true,
    hosted_read_of_all334_fixed_inputs:true,actual_parent71_physical_tree_read:false,
    actual_candidate86_output_files_created:false,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,
    native_numeric_qualification:false,compatibility_qualification:false,
    new_protocol_or_memory_tests_added:false,branch_refs_changed:false
  };
}
