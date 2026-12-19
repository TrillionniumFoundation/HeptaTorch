function createScopedSupportReview(identity) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const NAME="[A-Za-z_][A-Za-z_0-9]*";
  function parse(raw,unit=false){
    need(typeof raw==="string"&&/^[\x00-\x7f]*$/.test(raw),"complete ASCII source");
    const first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+NAME+"\\n").exec(raw);
    need(first,"invalid HIA source header");let cursor=first[0].length,exports=[];
    if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"unterminated exports");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(n=>new RegExp("^"+NAME+"$").test(n)),"invalid exports");cursor=end+2;}
    need(Boolean(exports.length)===unit,"unit exports required; aggregate runtime must have none");
    const definitions={},imports={},signatures={},calls={},header=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
    while(cursor<raw.length){header.lastIndex=cursor;const m=header.exec(raw);need(m,"unparsed HIA top-level bytes at "+cursor);const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate function");
      const params=m[2]?m[2].split(","):[],res=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
      need(params.every(p=>new RegExp("^"+NAME+":"+NAME+"$").test(p))&&params.length<=16&&res.length<=3&&new Set(effects).size===effects.length,"complete signature limits");
      signatures[name]=[params.map(p=>p.split(":")[1]),res,[...effects].sort()];
      if(m[5]==="external()"){imports[name]=signatures[name];cursor=header.lastIndex;continue;}
      const end=raw.indexOf("\nend\n",header.lastIndex);need(end>=0,"unterminated function");const body=raw.slice(cursor,end+5);
      const blocks=[...body.matchAll(new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$","gm"))];need(blocks.length>0&&blocks.length<=256&&blocks.every(b=>!b[1]||b[1].split(",").length<=16),"block count/parameter limits");
      const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);need(targets.length===body.split(" = call(").length-1,"unparsed call");
      definitions[name]=body;calls[name]=[...new Set(targets)].sort();cursor=end+5;
    }
    need(Object.keys(definitions).length>0&&exports.every(x=>Object.hasOwn(definitions,x)),"nonempty locally defined exports");
    const blocks=(raw.match(/^block /gm)||[]).length,instructions=raw.split(" = ").length-1;
    if(unit){need(raw.length<=1048576&&Object.keys(signatures).length<=256&&blocks<=2560&&instructions<=8192,"original pinned unit limits");for(const [name,targets]of Object.entries(calls))need(targets.every(t=>Object.hasOwn(signatures,t)),"undeclared callee in "+name);}
    else need(!Object.keys(imports).length,"aggregate contains imports");
    return {definitions,imports,signatures,calls,exports,functions:Object.keys(definitions).length,blocks,instructions};
  }
  function resolve(scope,name,modules,providers){
    need(Object.hasOwn(modules,scope),"known source module");
    if(Object.hasOwn(modules[scope].definitions,name))return [scope,name];
    need(scope==="aggregate"&&Object.hasOwn(providers,name),"unprovided scoped callee "+scope+"::"+name);
    const provider=providers[name];need(Object.hasOwn(modules,provider)&&modules[provider].exports.includes(name)&&Object.hasOwn(modules[provider].definitions,name),"complete exported support provider");
    return [provider,name];
  }
  function signatureTypes(body){
    const values={};
    const declare=(text)=>{if(!text||text==="_")return;for(const item of text.split(",")){need(new RegExp("^"+NAME+":"+NAME+"$").test(item),"entire typed source declaration");const [name,type]=item.split(":");need(!Object.hasOwn(values,name)||values[name]===type,"consistent complete source value type");values[name]=type;}};
    for(const line of body.split("\n")){if(line.startsWith("fn ")||line.startsWith("block ")){const m=/^[^(]+\(([^)]*)\)/.exec(line);need(m,"typed function or block header");declare(m[1]);}else if(line.startsWith("  ")&&line.includes(" = "))declare(line.slice(2,line.indexOf(" = ")));}
    return values;
  }
  function node(scope,name,modules,providers){
    const body=modules[scope].definitions[name],types=signatureTypes(body),calls=[],noncalls=[];
    body.split("\n").forEach((line,i)=>{if(line.includes(" = call(")){const m=/^  ((?:[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)(?:,[A-Za-z_][A-Za-z0-9_]*:[A-Za-z_][A-Za-z0-9_]*)*) = call\(([^)]*)\) \{"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(line);
      need(m,"every complete scoped call instruction");const [targetScope,target]=resolve(scope,m[3],modules,providers),signature=modules[targetScope].signatures[target],args=m[2]?m[2].split(","):[];
      need(args.every(a=>Object.hasOwn(types,a)),"all call argument types received");const actualArgs=args.map(a=>types[a]),results=m[1].split(",").map(a=>a.split(":")[1]);need(same(actualArgs,signature[0])&&same(results,signature[1]),"complete scoped parameter/result ABI "+scope+"::"+name+" -> "+targetScope+"::"+target);
      calls.push({line:i+1,instruction:line,target:m[3],qualified_target:targetScope+"::"+target,complete_callee_body:identity(modules[targetScope].definitions[target]),callee_signature:signature,argument_types:actualArgs,result_types:results});
    }else if(line.startsWith("  ")&&line.includes(" = "))noncalls.push({line:i+1,instruction:line});});
    need(same([...new Set(calls.map(c=>c.target))].sort(),modules[scope].calls[name])&&calls.length===body.split(" = call(").length-1,"every complete call site");
    return {scope,name,whole_body:identity(body),complete_body:body,signature:modules[scope].signatures[name],complete_direct_call_instructions:calls,complete_non_call_intrinsic_instructions:noncalls};
  }
  function closure(roots,modules,providers){
    const todo=roots.map(x=>[...x]),seen=new Set(),paths=[];
    while(todo.length){const [scope,name]=todo.pop(),key=scope+"::"+name;if(seen.has(key))continue;need(Object.hasOwn(modules[scope].definitions,name),"complete scoped root exists");seen.add(key);paths.push(key);for(const target of modules[scope].calls[name])todo.push(resolve(scope,target,modules,providers));}
    return paths.sort();
  }
  function dag(modules,providers){
    const active=new Set(),done=new Set();
    function visit(scope,name){const key=scope+"::"+name;need(!active.has(key),"scoped source DAG");if(done.has(key))return;active.add(key);for(const t of modules[scope].calls[name]){const to=resolve(scope,t,modules,providers);visit(...to);}active.delete(key);done.add(key);}
    for(const [scope,module]of Object.entries(modules))for(const name of Object.keys(module.definitions))visit(scope,name);return done.size;
  }
  function validateSupport(raw,expected,plan){
    need(same(identity(raw),expected),"complete immutable native support source");
    const parsed=parse(raw,true);need(Object.keys(parsed.imports).length===0&&same(parsed.exports,plan.exports)&&same(Object.keys(parsed.definitions),plan.function_order),"exact self-contained original support population");
    need(same(Object.fromEntries(parsed.exports.map(n=>[n,parsed.signatures[n]])),plan.export_signatures),"all original support export ABIs");
    const modules={rng03:parsed};dag(modules,{});for(const name of Object.keys(parsed.definitions))node("rng03",name,modules,{});
    return parsed;
  }
  return {parse,resolve,node,closure,dag,validateSupport,signatureTypes};
}
function createPrivateTraining3379SourceSemantics(host,config,producerSources,fixedSources) {
  "use strict";
  const identity=host.identity,need=(v,m)=>{if(!v)throw Error(m);},own=(v,k)=>Object.prototype.hasOwnProperty.call(v,k);
  function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&equal(a[k],b[k]));}
  const same=(a,b,m)=>need(equal(a,b),m),setEq=(a,b,m)=>same([...new Set(a)].sort(),[...new Set(b)].sort(),m);
  function parse(raw){const p=host.parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"complete strict source evidence JSON");return p.value;}
  const N="tools/current_runtime/private_training3379_v1",HEADER="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n",
    plan=parse(producerSources[N+"/merge-plan.json"]),v=createScopedSupportReview(identity),cached={};
  const supportRaw=fixedSources[config.scoped_support_spec.source_path],
    support=v.validateSupport(supportRaw,config.scoped_support_spec.source_identity,config.scoped_support_spec),
    deltaRaw=fixedSources["tools/current_runtime/joint3335_r136_v1/component-delta.hepta"],delta=v.parse(HEADER+deltaRaw).definitions;
  function checkFixedParent(name,raw){
    need(own(config.parents,name)&&typeof raw==="string","one fixed original parent source");same(identity(raw),config.parents[name],"whole exact original parent source "+name);
    if(cached[name]?.raw===raw)return cached[name].parsed;
    const parsed=v.parse(raw);need(raw.startsWith(HEADER)&&parsed.functions===config.fixed_parent_counts[name]&&!parsed.exports.length&&!Object.keys(parsed.imports).length,"full strict original parent envelope "+name);
    cached[name]={raw,parsed};return parsed;
  }
  function replacement(source,name,before,after){
    need(before&&after&&before!==after&&source.split(before).length===2,"one entire source replacement");return{name,operation:"replace",original_offset:source.indexOf(before),before,after};
  }
  function construct(source,records){
    const ordered=[...records].sort((a,b)=>a.original_offset-b.original_offset),exact=[],pieces=[];let cursor=0,added=0;
    for(const r of ordered){const at=r.original_offset;need(at>=cursor&&source.slice(at,at+r.before.length)===r.before,"entire nonoverlapping original intervals");
      if(r.operation==="append")need(at===source.length&&r.before===""&&r.after,"entire terminal append");else need(r.operation==="replace"&&r.before&&r.after,"whole replacement");
      pieces.push(source.slice(cursor,at),r.after);exact.push({...r,derived_offset:at+added});added+=r.after.length-r.before.length;cursor=at+r.before.length;}
    const candidate=pieces.join("")+source.slice(cursor);let global=source;
    for(const r of exact)if(r.operation==="append"){need(!global.includes(r.after),"fresh entire terminal suffix");global+=r.after;}else{need(global.split(r.before).length===2,"whole global forward cardinality");global=global.replace(r.before,r.after);}
    need(global===candidate,"two entire source forwards agree");let positional=candidate;global=candidate;
    for(const r of [...exact].reverse()){const at=r.derived_offset;need(positional.slice(at,at+r.after.length)===r.after,"complete inverse interval");positional=positional.slice(0,at)+r.before+positional.slice(at+r.after.length);
      if(r.operation==="append"){need(global.endsWith(r.after)&&global.split(r.after).length===2,"unique entire inverse suffix");global=global.slice(0,-r.after.length);}
      else{need(global.split(r.after).length===2,"whole global inverse cardinality");global=global.replace(r.after,r.before);}}
    need(global===source&&positional===source,"both complete original byte inverses");
    return{candidate,proof:{original:identity(source),derived:identity(candidate),complete_global_forward:true,complete_coordinate_forward:true,complete_global_inverse:true,complete_coordinate_inverse:true,
      records:exact.map(r=>({name:r.name,operation:r.operation,original_offset:r.original_offset,derived_offset:r.derived_offset,original_identity:identity(r.before),replacement_identity:identity(r.after),before:r.before,after:r.after}))}};
  }
  function buildFromFixedParents(parents){
    setEq(Object.keys(parents),Object.keys(config.parents),"exact five whole parent sources");
    const maps=Object.fromEntries(Object.entries(parents).map(([name,raw])=>[name,checkFixedParent(name,raw)])),
      p=maps.private3335.definitions,t=maps.training3368.definitions,j=maps.joint3324.definitions,
      changed=plan.private_changed,added=plan.private_added,helper=plan.unchanged_diagnostic_helper;
    need(changed.length===4&&added.length===11&&new Set([...changed,...added]).size===15,"exact fifteen private names");
    setEq(Object.keys(delta),[...changed,...added],"all complete fixed private delta bodies");
    setEq(Object.keys(p),[...Object.keys(j),...added],"complete3335 population");setEq(Object.keys(j).filter(n=>p[n]!==j[n]),changed,"all four original private changes");
    setEq(Object.keys(t),[...Object.keys(j),...plan.training_added],"complete3368 population");setEq(Object.keys(j).filter(n=>t[n]!==j[n]),plan.training_changed,"all eleven original training changes");
    need(![...changed,...added].some(n=>[...plan.training_changed,...plan.training_added].includes(n)),"no competing private/training body");
    need([...changed,...added].every(n=>p[n]===delta[n]),"all fifteen exact complete original private bodies");
    need(p[helper]===j[helper]&&p[helper]===t[helper]&&parents.private3335.endsWith(p[helper])&&parents.joint3324.endsWith(j[helper]),"whole unchanged final diagnostic helper");
    same(identity(p[helper]),plan.diagnostic_helper,"exact diagnostic helper identity");
    const privateSuffix=added.map(n=>p[n]).join(""),trainingOrder=Object.keys(maps.training3271.definitions).filter(n=>plan.training_added.includes(n)),
      trainingSuffix=trainingOrder.map(n=>t[n]).join("");
    need(trainingOrder.length===44&&parents.training3368.endsWith(trainingSuffix),"all44 original training suffix bodies in original order");
    const a=changed.map(n=>replacement(parents.training3368,n,t[n],p[n]));
    a.push(replacement(parents.training3368,"insert-private-before-diagnostic-helper",t[helper],privateSuffix+t[helper]));
    const b=plan.training_changed.map(n=>replacement(parents.private3335,n,p[n],t[n]));
    b.push({name:"original-complete44-training-suffix",operation:"append",original_offset:parents.private3335.length,before:"",after:trainingSuffix});
    const left=construct(parents.training3368,a),right=construct(parents.private3335,b);need(left.candidate===right.candidate,"both entire independent candidate sources agree");
    const candidate=left.candidate,parsed=v.parse(candidate),current=parsed.definitions;
    need(candidate.length===config.candidate_bytes&&parsed.functions===3379&&!parsed.exports.length&&!Object.keys(parsed.imports).length,"whole strict3379 aggregate envelope");
    const order=[];for(const n of Object.keys(t)){if(n===helper)order.push(...added);order.push(n);}same(Object.keys(current),order,"all original source order retained");
    need(Object.keys(t).filter(n=>!changed.includes(n)).every(n=>current[n]===t[n])&&[...changed,...added].every(n=>current[n]===p[n]),"all3364 unchanged current and15 exact private bodies");
    need(Object.keys(maps.training3271.definitions).every(n=>!changed.includes(n)&&!added.includes(n)&&current[n]===t[n]),"all3271 training-named current bodies preserved");
    need(Object.keys(p).filter(n=>!plan.training_changed.includes(n)).every(n=>current[n]===p[n]),"all other3324 private bodies preserved");
    for(const [n,pin]of Object.entries(plan.protected_original_function_pins)){same(identity(current[n]),pin,"whole protected source "+n);need(current[n]===p[n]&&current[n]===t[n],"original protected body preservation");}
    for(const parent of ["private3335","training3368"])for(const n of Object.keys(maps[parent].definitions))same(parsed.signatures[n],maps[parent].signatures[n],"complete original parameter/result/effect signature");
    return{candidate,parsed,maps,inverses:{schema:"heptatorch.private-training3379.complete-two-parent-inverse.v1",source:identity(candidate),from_training3368:left.proof,from_private3335:right.proof,
      all_original_training_suffix_bytes:identity(trainingSuffix),all_original_private_suffix_bytes:identity(privateSuffix),two_independent_complete_forward_sources_equal:true}};
  }

  function sourceClosure(built){
    const parsed=built.parsed,current=parsed.definitions,p=built.maps.private3335.definitions,t=built.maps.training3368.definitions,
      modules={aggregate:parsed,rng03:support},providers=Object.fromEntries(support.exports.map(n=>[n,"rng03"]));
    need(!support.exports.some(n=>own(current,n)),"no duplicate global support export");
    const roots=[...plan.private_changed,...plan.private_added],paths=Object.fromEntries(roots.map(n=>[n,v.closure([["aggregate",n]],modules,providers)])),
      all=[...new Set(Object.values(paths).flat())].sort(),trainingSet=new Set([...plan.training_changed,...plan.training_added]),nodes={};
    for(const key of all){const [scope,name]=key.split("::"),node=v.node(scope,name,modules,providers),body=modules[scope].definitions[name];
      nodes[key]={...node,same_complete_private3335_body:scope==="aggregate"&&own(p,name)&&body===p[name],
        same_complete_training3368_body:scope==="aggregate"&&own(t,name)&&body===t[name],is_original_training_delta:scope==="aggregate"&&trainingSet.has(name)};}
    const supportNodes=Object.fromEntries(Object.keys(support.definitions).map(name=>["rng03::"+name,v.node("rng03",name,modules,providers)])),externalSites={},external={};
    let allCallSites=0;
    for(const [name,targets]of Object.entries(parsed.calls)){
      let counted=0;for(const match of current[name].matchAll(/\bcall\(([^\n)]*)\) \{"function"\s*:\s*"(\w+)"\}/g)){
        const count=match[1]?match[1].split(",").length:0,target=match[2];counted++;
        if(own(current,target))need(parsed.signatures[target][0].length===count,"every complete original internal call arity");
        else{need(own(providers,target),"no unknown whole-core external");(external[target]??=new Set()).add(count);}}
      need(counted===current[name].split(" = call(").length-1,"every whole-core call site counted");allCallSites+=counted;
      if(targets.some(n=>support.exports.includes(n))){const node=v.node("aggregate",name,modules,providers);externalSites[name]={whole_body:identity(current[name]),complete_external_call_instructions:node.complete_direct_call_instructions.filter(c=>c.qualified_target.startsWith("rng03::"))};}}
    const externalABI=Object.fromEntries(Object.entries(external).map(([n,s])=>[n,[...s].sort((a,b)=>a-b)]));
    same(externalABI,config.scoped_support_spec.expected_external_call_arities,"all nine exact original external ABIs");
    need(v.dag(modules,providers)===3397,"entire3379 core and18 separate support DAG");
    const duplicates=Object.fromEntries(Object.keys(current).filter(n=>own(support.definitions,n)).sort().map(name=>[name,{aggregate:identity(current[name]),rng03:identity(support.definitions[name]),same_complete_bytes:current[name]===support.definitions[name],aggregate_resolves_to:"aggregate::"+name,support_resolves_to:"rng03::"+name}]));
    const spec=config.scoped_support_spec,supportProof={module_name:"rng03",whole_source:identity(supportRaw),complete_source:supportRaw,source_path:spec.source_path,
      original_manifests:Object.fromEntries([spec.private3335_manifest_path,spec.private3335_canonical_manifest_path].map(path=>[path,identity(fixedSources[path])])),
      original_partition_source_pins:Object.fromEntries([spec.private3335_source_constructor_path,spec.original_dense_partitioner_path,spec.original_strict_parser_path].map(path=>[path,identity(fixedSources[path])])),
      exports:support.exports,export_signatures:spec.export_signatures,functions:18,strict_original_parser:{functions:18,blocks:support.blocks,instructions:support.instructions},
      all18_original_SSA_checks_completed:true,complete_support_call_arity_and_DAG_checked:true,no_support_imports_or_unreceived_callees:true,separate_from_core:true};
    return {externalABI,allCallSites,report:{schema:"heptatorch.private-training3379.complete-transitive-source-closure.v2",source_scope:"All15 private roots through every provider-qualified callee and terminal intrinsic",
      complete_root_closures:paths,complete_nodes:nodes,node_count:all.length,core_function_count:3379,separate_native_support_function_count:18,
      reached_core_nodes:all.filter(k=>k.startsWith("aggregate::")).length,reached_support_nodes:all.filter(k=>k.startsWith("rng03::")).length,
      complete_native_support:supportProof,complete_all18_support_nodes:supportNodes,complete_external_call_sites:externalSites,duplicate_module_local_names:duplicates,
      complete_training_interactions:Object.fromEntries(Object.entries(paths).map(([root,names])=>[root,names.filter(k=>k.startsWith("aggregate::")&&trainingSet.has(k.split("::")[1])).map(k=>k.split("::")[1])])),
      all_reachable_function_bodies_received:true,all_direct_calls_and_terminal_non_call_instructions_retained:true,all_support_private_calls_resolve_within_support_module:true,
      every_external_call_parameter_result_and_provider_signature_checked:true,buffer_writes_and_error_or_owner_side_effects_not_inferred_from_effects_declarations:true,
      support_appended_to_aggregate:false,unknown_external_calls_allowed:false,no_external_body_omitted:true,native_executed:false,numerical_or_atomicity_qualification:false}};
  }
  function processProof(constructed,phases){
    need(Array.isArray(constructed.complete_processes)&&constructed.complete_processes.length===11,"all11 complete source process receipts");
    for(let i=0;i<11;i++){const row=constructed.complete_processes[i],want=config.phase_plan[i],t=row.terminal;
      need(row.name===want.name&&t&&t.started===true&&t.exit_code===0&&t.stdout_EOF===true&&t.stderr_EOF===true&&t.stderr_bytes===0&&t.timeout_seconds===want.timeout_seconds,"all original source process outcome and timeout predicates");
      need(!["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"].some(k=>Array.isArray(t[k])?t[k].length:!!t[k]),"all original source process cleanup predicates");
      need(Array.isArray(t.argv)&&t.argv.slice(1,4).join(",")==="-I,-S,-B","all original isolated source-only child arguments");
      same(row.complete_source,phases[i].source,"complete process source agrees with phase record");same(row.complete_report,phases[i].complete_report,"complete process report agrees with phase record");}
  }

  function verifyCompleteCandidate(parents,decoded,receipts,phases){
    const built=buildFromFixedParents(parents);need(decoded["candidate3379/aggregate.hepta"]===built.candidate,"actual candidate equals both independent complete constructions");
    const reports={admission:parse(decoded["candidate3379/source-admission.json"]),inverses:parse(decoded["candidate3379/complete-two-parent-source-inverses.json"]),
      closure:parse(decoded["candidate3379/complete-transitive-source-closure.json"]),construction:parse(decoded["complete-source-construction.json"]),inventory:parse(decoded["complete-source-export-inventory.json"])};
    same(reports.inverses,built.inverses,"entire original inverse report, including every body and byte coordinate");
    const closure=sourceClosure(built);same(reports.closure,closure.report,"entire provider-scoped closure report, including every whole body, call and terminal intrinsic");
    const a=reports.admission,source=identity(built.candidate);
    need(a.schema==="heptatorch.private-training3379.complete-source-admission.v1"&&a.status==="PASS_COMPLETE_PRIVATE_VERSION_AND_TRAINING3379_SOURCE_ONLY"&&a.functions===3379,"complete new source admission envelope");
    same(a.source,source,"whole admitted candidate identity");same(a.complete_original_parents,config.parents,"all five admitted complete original parent identities");
    same(a.exact_private_changed,plan.private_changed,"all four private changes");same(a.exact_private_added,plan.private_added,"all eleven private additions");
    for(const k of ["all15_private_bodies_equal_exact3335","all3271_training_named3368_bodies_unchanged","all44_training_additions_unchanged","all11_training_replacements_unchanged","whole_source_reconstructed_independently_from_both_parents","whole_global_and_coordinate_inverses_to_both_parents","all3379_function_SSA_checks_completed","complete_original_call_arities_and_DAG_checked","every_common_complete_signature_unchanged","original_public_routes_and_readonly_closures_unchanged","all_original_fixed_dependency_bytes_unchanged","all_complete_parent_bytes_unchanged","all_original_external_providers_verified"])need(a[k]===true,"complete original source admission predicate "+k);
    for(const k of ["compiler_executed","native_executed","Torch_executed","previous_parent_numerical_or_atomicity_qualification_transferred","native_Owner_Version_behavior_of_this_new_union_verified","default_runtime_changed","full_pytorch_rewrite_complete","original_support_added_to_core"])need(a[k]===false,"complete source-only admission limitation "+k);
    need(a.public_qualification==="HOLD"&&a.separate_original_native_support_functions===18,"separate support and unchanged source qualification");
    same(a.separate_original_native_support,identity(supportRaw),"whole admitted original support source");
    same(a.complete_source_inverses,identity(decoded["candidate3379/complete-two-parent-source-inverses.json"]),"entire original inverse stream admission pin");
    same(a.complete_private_transitive_source_closure,identity(decoded["candidate3379/complete-transitive-source-closure.json"]),"entire original closure stream admission pin");
    same(a.complete_external_call_ABI,closure.externalABI,"entire actual external ABI report");
    same(a.strict_original_parser,{functions:3379,blocks:built.parsed.blocks,instructions:built.parsed.instructions},"complete actual strict parser census");
    same(a.protected_whole_function_pins,plan.protected_original_function_pins,"all protected complete source identities");
    need(a.transitive_private_nodes===closure.report.node_count,"all actual transitive nodes");
    same(a.complete_transitive_training_interactions,closure.report.complete_training_interactions,"all actual transitive training interactions");
    need(a.original_complete_structural_gate&&typeof a.original_complete_structural_gate==="object"
      &&a.complete_original_training_graft_proof&&typeof a.complete_original_training_graft_proof==="object","entire original structural and predecessor source-gate reports retained");
    const c=reports.construction;
    need(c.schema==="heptatorch.private-training3379.complete-source-only-construction.v1"&&c.status==="PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_ONLY"
      &&c.fixed_original_commit===config.fixed_original_commit&&c.whole_original_inputs===960&&c.original_input_bytes===31409200&&c.functions===3379,"entire complete construction receipt");
    same(c.parents,config.parents,"every complete construction parent");same(c.source,source,"entire construction source");
    same(c.complete_new_source_admission,identity(decoded["candidate3379/source-admission.json"]),"entire construction admission pin");
    same(c.complete_source_export_before_final_inventory,receipts.slice(0,9),"all nine complete stream receipts before construction export");
    for(const k of ["all_complete_current_and_original_inputs_unchanged","all_five_original_parent_sources_exported_before_new_check","all600_and2400_second_child_limits_unchanged","original3150_resource_profile_unchanged"])need(c[k]===true,"complete original construction predicate "+k);
    for(const k of ["compiler_executed","native_executed","Torch_executed","existing3368_native_F64SGD56_reference108_replayed","previous_numerical_or_atomicity_qualification_transferred","default_runtime_changed","full_pytorch_rewrite_complete"])need(c[k]===false,"complete construction source-only scope "+k);
    need(c.public_qualification==="HOLD","unchanged construction qualification");processProof(c,phases);
    const inv=reports.inventory;
    need(inv.schema==="heptatorch.private-training3379.complete-source-export-inventory.v1"&&inv.complete_stream_count_including_this_inventory===11&&inv.fixed_inline_limit===16777216
      &&inv.any_raw_stream_truncated===false&&inv.original_parent_sources_reconstructed_and_exported===true&&inv.current_source_generated_and_exported===true
      &&inv.native_or_numerical_qualification_claimed===false&&inv.public_qualification==="HOLD","entire original eleven-stream inventory");
    same(inv.complete_streams_before_this_inventory,receipts.slice(0,10),"all ten complete streams before inventory");
    return{source,reports,proof:{source,parents:config.parents,complete_independent_two_parent_source_construction:true,
      complete_all_recorded_global_and_coordinate_inverses:true,complete_provider_scoped_report_rederived:true,
      all_whole_core_call_arities_and_scoped_DAG_verified:true,whole_core_call_sites:closure.allCallSites,
      source_metrics:{functions:3379,blocks:built.parsed.blocks,instructions:built.parsed.instructions},
      original_Python_gate_reports_received:true,original_Python_SSA_structural_or_predecessor_gate_reexecuted_by_receiver:false,
      original_process_raw_stdout_and_stderr_files_received:false,full_terminal_metadata_retained:true,
      all11_complete_streams_bound:true,native_or_numerical_qualification:false,public_qualification:"HOLD"}};
  }
  function verifyExecution(execution,semantic,receipts,totalEncoded){
    need(execution.schema==="heptatorch.private-training3379.source-only-reconstruction.execution.v1"&&execution.status==="PASS_COMPLETE_FIXED_PARENTS_AND_NEW3379_SOURCE_EXPORT_ONLY"
      &&execution.current_run===config.run&&execution.current_head===config.head&&execution.fixed_original_commit===config.fixed_original_commit
      &&execution.complete_encoded_characters===totalEncoded&&execution.complete_fixed_parents_reconstructed===true
      &&execution.complete_fixed_parent_streams_exported===true&&execution.complete3379_source_constructed===true,"entire actual source execution receipt");
    same(execution.complete3379_source,semantic.source,"complete actual new source execution pin");
    same(execution.complete_exported_streams,receipts,"all eleven complete execution stream receipts");
    same(execution.stages,semantic.reports.construction.complete_processes,"all complete original process values");
    for(const k of ["compiler_executed","native_executed","Torch_executed","existing3368_native_F64SGD56_reference108_replayed","previous_parent_qualification_transferred","original_source_producers_modified","original600_and2400_second_child_limits_changed","original3150_memory_disk_output_reserves_changed","default_runtime_changed","full_pytorch_rewrite_complete"])need(execution[k]===false,"complete actual source-only execution boundary "+k);
    need(execution.public_qualification==="HOLD","execution qualification remains HOLD");
  }
  return Object.freeze({checkFixedParent,buildFromFixedParents,verifyCompleteCandidate,verifyExecution,
    all_operators_source_only:true,native_execution_available:false});
}
