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
function reviewScoped3379SupportRelease(packet, identity, pythonDefinitions, wholeEditHelpers) {
  const need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
  const N="tools/current_runtime/private_training3379_v1",old=packet.original_files,now=packet.new_files,orig=packet.original_support_sources;
  const v=createScopedSupportReview(identity),edits=wholeEditHelpers(identity),transactions={};
  for(const [path,row]of Object.entries(packet.complete_source_inverses)){
    need(row.original_source===old[path]&&row.current_source===now[path],"complete source inverse endpoints "+path);
    transactions[path]=edits.whole(old[path],now[path],row);
  }
  need(Object.keys(transactions).length===6&&Object.keys(now).length===6,"exact complete six-file source correction");
  const plan=JSON.parse(now[N+"/merge-plan.json"]),before=JSON.parse(old[N+"/merge-plan.json"]),spec=plan.original_native_support;
  for(const k of Object.keys(before))if(!["complete_original_dependency_pins","complete_constructor_requirements"].includes(k))need(eq(before[k],plan[k]),"all original merge plan fields unchanged "+k);
  for(const map of ["complete_original_dependency_pins","complete_constructor_requirements"])for(const [k,value]of Object.entries(before[map]))need(eq(value,plan[map][k]),"all original plan map predicates unchanged");
  need(Object.keys(plan.complete_original_dependency_pins).length===17&&Object.keys(before.complete_original_dependency_pins).length===12,"exact five already-locked provider provenance sources");
  const lock=JSON.parse(old[N+"/inputs-lock.json"]),receipt=JSON.parse(old[N+"/original-input-receipt.json"]);
  need(Object.keys(lock.files).length===960&&eq(identity(old[N+"/inputs-lock.json"]),plan.complete_original_input_lock),"same complete960 immutable input lock");
  for(const [path,expected]of Object.entries(plan.complete_original_dependency_pins))need(eq(lock.files[path],expected),"complete original support input remains within unchanged960");
  for(const [path,raw]of Object.entries(orig))if(lock.files[path])need(eq(identity(raw),lock.files[path]),"complete original fixed137 support source "+path);
  const raw=orig[spec.source_path],support=v.validateSupport(raw,spec.source_identity,spec);
  need(support.functions===18&&support.blocks===78&&support.instructions===472,"all eighteen whole original support bodies");
  const supportNodes=Object.fromEntries(Object.keys(support.definitions).map(name=>[name,v.node("rng03",name,{rng03:support},{})]));
  const supportCalls=Object.values(supportNodes).reduce((n,x)=>n+x.complete_direct_call_instructions.length,0);
  const ssa=[];
  for(const [name,body]of Object.entries(support.definitions)){
    const headers=[...body.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];need(headers.length===1&&headers[0][1]===name,"one whole support function");
    const defs=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(m=>m[1]),bs=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)],blocks=Object.fromEntries(bs.map(m=>[m[1],m[2]?m[2].split(","):[]]));
    need(Object.keys(blocks).length===bs.length,"unique support blocks");
    const params=Object.values(blocks).flat().map(t=>t.split(":")[0]);need(new Set([...defs,...params]).size===defs.length+params.length,"all original support SSA declarations unique");
    for(const parts of Object.values(blocks))need(parts.length<=16,"all original block argument limits");
    let edges=0;for(const line of body.split("\n")){let expected;if(line.startsWith("  jump "))expected=1;else if(line.startsWith("  branch "))expected=2;else continue;
      const targets=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];need(targets.length===expected,"whole branch syntax");for(const t of targets)need(Object.hasOwn(blocks,t[1])&&blocks[t[1]].length===(t[2]?t[2].split(",").length:0),"complete original block target and arity");edges+=targets.length;}
    ssa.push({name,whole_body:identity(body),blocks:bs.length,edges,all_original_SSA_predicates_replayed_in_hosted_JS:true});
  }
  const expectedExternals=JSON.parse(orig["tools/current_runtime/joint3335_r136_v1/component-admission.json"]).external_calls;
  need(eq(expectedExternals,spec.expected_external_call_arities)&&eq(Object.keys(expectedExternals).sort(),[...support.exports].sort()),"all nine original fixed external names");
  for(const [name,counts]of Object.entries(expectedExternals))need(eq(counts,[support.signatures[name][0].length]),"each complete original export ABI arity");
  const manifests={};for(const path of [spec.private3335_manifest_path,spec.private3335_canonical_manifest_path]){
    const m=JSON.parse(orig[path]);need(m.runtime.functions===3335&&m.runtime.sha256===plan.parents.private3335.sha256&&m.units[0].name==="rng03"&&m.units[0].path==="units/rng03.hepta"&&m.units[0].sha256===spec.source_identity.sha256,"complete fixed3335 native provider binding");manifests[path]=identity(orig[path]);}
  const coldPrefix="tools/current_runtime/f64_training_joint3368_cold_v1/",cold=JSON.parse(orig[coldPrefix+"builder-lock.json"]),config=JSON.parse(orig[coldPrefix+"actual-config.json"]),coldFiles=JSON.parse(orig[coldPrefix+"build-inputs-lock.json"]);
  need(eq(cold.builder_pins,config.builder_pins)&&eq(config.source_pin,plan.parents.training3368)&&eq(cold.builder_pins[spec.source_path],spec.source_identity),"complete fixed3368 native provider binding");
  need(eq(cold.builder_pins["tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"],identity(orig[spec.original_dense_partitioner_path])),"identical fixed dense partitioner");
  for(const [path,expected]of Object.entries(coldFiles.files))need(eq(identity(orig[path]),expected),"all complete frozen3368 cold sources");
  need(orig[coldPrefix+"run.py"].includes("'--rng',part/'rng03.hepta'")&&orig[spec.private3335_source_constructor_path].includes('"--rng",part/"rng03.hepta"'),"both original producers wire the separate rng provider");
  const og=pythonDefinitions(old[N+"/graft.py"]),ng=pythonDefinitions(now[N+"/graft.py"]),changed=Object.keys(og).filter(n=>og[n].body!==ng[n]?.body);
  need(eq(changed,["closure","transitive_sources","compose"]),"only intended complete constructor functions changed");
  need(og.whole_construct.body===ng.whole_construct.body&&og.replacement.body===ng.replacement.body,"both source construction and full inverse implementations unchanged");
  const oc=pythonDefinitions(old[N+"/coordinator.py"]),nc=pythonDefinitions(now[N+"/coordinator.py"]);need(Object.keys(oc).length===10&&eq(Object.keys(oc),Object.keys(nc))&&Object.keys(oc).every(n=>oc[n].body===nc[n].body),"all ten original coordinator function bodies unchanged");
  for(const [symbol,path]of [["GRAFT_ID",N+"/graft.py"],["PLAN_ID",N+"/merge-plan.json"]]){const m=new RegExp("^"+symbol+" = (\\{[^\\n]+\\})$","m").exec(now[N+"/coordinator.py"]);need(m&&eq(JSON.parse(m[1]),identity(now[path])),"complete coordinator consumption pin");}
  const wf=JSON.parse(now[".github/workflows/hia-private-training3379-source.yml"]),owf=JSON.parse(old[".github/workflows/hia-private-training3379-source.yml"]),s=wf.jobs.source.steps,os=owf.jobs.source.steps;
  need(s.length===7&&wf.jobs.source["timeout-minutes"]===60&&eq(wf.permissions,owf.permissions)&&eq(wf.on,owf.on),"unchanged source workflow schedule, permissions and budget");
  for(let i=0;i<7;i++)if(i!==1)need(eq(s[i],os[i]),"complete original workflow step "+i);
  const extract=run=>{const a=run.indexOf("pins = ")+7,b=run.indexOf("\nroot=Path.cwd()",a);need(a>=7&&b>a,"complete pin population");return{head:run.slice(0,a),tail:run.slice(b),pins:JSON.parse(run.slice(a,b))};};
  const boot=extract(s[1].run),oboot=extract(os[1].run);need(boot.head===oboot.head&&boot.tail===oboot.tail&&eq(Object.keys(boot.pins),Object.keys(oboot.pins)),"all complete bootstrap behavior unchanged");
  const led=JSON.parse(now[N+"/source-edits.json"]),oldLed=JSON.parse(old[N+"/source-edits.json"]);
  for(const [path,expected]of Object.entries(boot.pins))need(eq(expected,identity(now[path]||old[path]||packet.original_transport)),"all eight bootstrap pins bind full bytes");
  for(const [path,expected]of Object.entries(led.current_sources))need(eq(expected,identity(now[path]||old[path]||packet.original_transport)),"all seven current-source consumption pins bind full bytes");
  need(eq(led.unchanged_original_limits,oldLed.unchanged_original_limits)&&eq(led.new_coordinator_constraints,oldLed.new_coordinator_constraints),"every complete original time, memory, disk and export limit unchanged");
  const positives=[],negative=[];
  const record=(label,fn)=>{const value=fn();positives.push({label,result:value});return value;};
  const reject=(label,pattern,fn)=>{let caught;try{fn();}catch(e){caught=String(e);}need(caught&&pattern.test(caught),"expected concrete rejection "+label);negative.push({label,error:caught});};
  const providers=Object.fromEntries(support.exports.map(name=>[name,"rng03"]));
  const fakeCoreBody=support.definitions.putw.replace('{"value":8}','{"value":4}');
  need(fakeCoreBody!==support.definitions.putw,"distinct full duplicate-name source fixture");
  const core=v.parse("hia-asm.v1 hepta.hia.program.v8 support_scope_fixture\n"+fakeCoreBody),mods={aggregate:core,rng03:support};
  record("complete_original_support",()=>({identity:identity(raw),functions:support.functions,exports:support.exports,call_sites:supportCalls}));
  record("same_name_stays_in_its_actual_module",()=>{need(eq(v.resolve("aggregate","putw",mods,providers),["aggregate","putw"])&&eq(v.resolve("rng03","putw",mods,providers),["rng03","putw"]),"scoped duplicate");const n=v.node("rng03","cg_putw",mods,providers);need(n.complete_direct_call_instructions[0].qualified_target==="rng03::putw"&&eq(n.complete_direct_call_instructions[0].complete_callee_body,identity(support.definitions.putw)),"support call cannot bind aggregate helper");return{fixture_kind:"synthetic source-only aggregate with distinct putw body; no HIA execution",aggregate:identity(fakeCoreBody),support:identity(support.definitions.putw),call:n.complete_direct_call_instructions[0]};});
  record("both_round_exports_are_complete_leaf_sources",()=>{const reached=["round_f16","round_bf16"].map(name=>v.closure([["rng03",name]],mods,providers));need(eq(reached,[["rng03::round_f16"],["rng03::round_bf16"]]),"full round leaf closure");return reached;});
  record("all_nine_export_resolutions",()=>support.exports.map(name=>{const r=v.resolve("aggregate",name,mods,providers);need(eq(r,["rng03",name]),"export provider");return{name,target:r,signature:support.signatures[name]};}));
  record("entire_support_DAG_without_core",()=>v.dag({rng03:support},{}));
  reject("altered_whole_support_bytes",/complete immutable native support source/,()=>v.validateSupport(raw+"\n",spec.source_identity,spec));
  reject("unknown_core_external",/unprovided scoped callee/,()=>v.resolve("aggregate","unknown_native_support_symbol",mods,providers));
  reject("private_support_helper_not_exported",/unprovided scoped callee/,()=>v.resolve("aggregate","rng_error",mods,providers));
  reject("support_cannot_fall_back_to_aggregate_putw",/unprovided scoped callee/,()=>{const x=clone(mods);delete x.rng03.definitions.putw;return v.resolve("rng03","putw",x,providers);});
  reject("fabricated_private_export_binding",/complete exported support provider/,()=>v.resolve("aggregate","rng_error",mods,{...providers,rng_error:"rng03"}));
  reject("missing_actual_exported_body",/complete exported support provider/,()=>{const x=clone(mods);delete x.rng03.definitions.round_f16;return v.resolve("aggregate","round_f16",x,providers);});
  reject("external_provider_missing",/complete exported support provider/,()=>v.resolve("aggregate","round_f16",mods,{...providers,round_f16:"absent"}));
  reject("full_call_argument_type_mismatch",/complete scoped parameter\/result ABI/,()=>{const x=clone(mods);x.rng03.definitions.cg_putw=x.rng03.definitions.cg_putw.replaceAll("raw0:mutbuf","raw0:readbuf");return v.node("rng03","cg_putw",x,providers);});
  reject("full_call_result_type_mismatch",/complete scoped parameter\/result ABI/,()=>{const x=clone(mods);x.rng03.definitions.cg_putw=x.rng03.definitions.cg_putw.replace("result0:u64","result0:u32");return v.node("rng03","cg_putw",x,providers);});
  reject("full_call_argument_arity_mismatch",/complete scoped parameter\/result ABI/,()=>{const x=clone(mods);x.rng03.definitions.cg_putw=x.rng03.definitions.cg_putw.replace("call(raw0,at0,value0)","call(raw0,at0)");return v.node("rng03","cg_putw",x,providers);});
  reject("strict_top_level_gap",/unparsed HIA top-level bytes/,()=>v.parse(raw.replace("\nfn rng_seed(","\n\nfn rng_seed("),true));
  reject("changed_declared_export_ABI",/all original support export ABIs/,()=>{const x=clone(spec);x.export_signatures.round_f16[0]=["u32"];return v.validateSupport(raw,spec.source_identity,x);});
  reject("cyclic_support_dependency",/scoped source DAG/,()=>{const x=clone(support);x.calls.rng_next=["rng_next64"];return v.dag({rng03:x},{});});
  return {schema:"heptatorch.private-training3379.independent-scoped-source-replay.v1",status:"PASS_COMPLETE_SCOPED_NATIVE_SUPPORT_SOURCE_AND_CONTROLS_ONLY",transactions,complete_original_support:{identity:identity(raw),functions:18,exports:9,blocks:78,instructions:472,call_sites:supportCalls,all18_nodes:supportNodes,all18_SSA_checks:ssa},fixed3335_manifests:manifests,fixed3368_builder_lock:identity(orig[coldPrefix+"builder-lock.json"]),all960_runtime_inputs_unchanged:true,constructor_changed_definitions:changed,all10_coordinator_functions_unchanged:true,all7_workflow_steps_preserved_except_exact_bootstrap_pin_values:true,positive_controls:positives,rejection_controls:negative,Python_executed:false,HIA_executed:false,source_current3379_generated:false,whole_parent_aggregate_received:false,native_or_numerical_qualification:false,public_qualification:"HOLD"};
}
