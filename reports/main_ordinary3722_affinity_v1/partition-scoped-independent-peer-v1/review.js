function reviewFrozenMainPackingSource(candidateRaw,dependencyRaw,U){
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);function ck(label,ok,details){checks.push({label,passed:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error(label);}
 function pin(raw,id,label){ck(label,same(U.identity(raw),{bytes:id.bytes,sha256:id.sha256}),U.identity(raw));}
 pin(candidateRaw,{bytes:107754,sha256:"4f1e5500379b476c2b87bf287bf917c90a0ee0adb6251d41b6aeb01ee2282bc4"},"complete current frozen program capsule");
 pin(dependencyRaw,{bytes:150304,sha256:"dcc7fe8fbb7c36ce4f9468a5209a9b9a6256c35640fbf573893ef82da9cc4004"},"complete original fixed dependencies");
 const p=JSON.parse(candidateRaw),d=JSON.parse(dependencyRaw),code=p.complete_program,old=d.complete_program,der=p.complete_source_derivation;
 pin(code,p.program,"complete actual current code");pin(old,d.program,"complete actual previous code");
 ck("derivation has exact full original/current",der.complete_original===old&&der.complete_current===code&&der.edits.length===3);
 let text=old;const editFacts=[];
 for(const[i,e]of der.edits.entries()){
  pin(text,e.before_source,"edit before "+i);ck("one exact coordinate "+i,text.indexOf(e.before)===e.offset&&text.split(e.before).length===2);
  const next=text.replace(e.before,e.after);pin(next,e.after_source,"edit after "+i);
  ck("whole global inverse "+i,next.split(e.after).length===2&&next.replace(e.after,e.before)===text);
  ck("whole coordinate inverse "+i,next.slice(e.offset,e.offset+e.after.length)===e.after&&next.slice(0,e.offset)+e.before+next.slice(e.offset+e.after.length)===text);
  editFacts.push({label:e.label,offset:e.offset,before:e.before_source,after:e.after_source});text=next;
 }
 ck("complete three edits result",text===code);
 function section(s,first,next){const at=s.indexOf(first),end=next?s.indexOf(next,at):s.length;ck("complete function section "+first,at>=0&&end>at);return s.slice(at,end);}
 for(const[first,next]of [["function prepare(","function appendFits("],["function optimize(","function collectFacts("],["function collectFacts(","function plan("],["function plan(","async function emit("],["async function emit(",null]]){
  let current=section(code,first,next),prior=section(old,first,next==="function appendFits("?"function firstFit(":next);
  ck("protected complete algorithm unchanged "+first,current===prior,{bytes:U.identity(current).bytes,sha256:U.identity(current).sha256});
 }
 const maker=new Function(code+"\nreturn makeDeterministicMainPartition;")(),api=maker(U.identity);
 const hard=JSON.parse(/LIMITS = (\{[\s\S]*?\})/.exec(d.complete_original_builder)[1]);
 ck("all original hard compiler/linker limits",same(api.HARD,hard));
 ck("exact65/3600/1000 packing limits",same(api.PACK,{functions:65,instructions:3600,blocks:1000}));
 ck("fixed no clones",p.complete_configuration_template.allow_local_clones===false&&code.includes('need(config.allow_local_clones===false'));
 ck("whole source still unbound",p.complete_configuration_template.source===null&&p.complete_configuration_template.source_identity_pending===true);
 const append=section(code,"function appendFits(","function firstFit(");
 for(const s of [
  'base.signatures+(imported.has(name)?0:1)',
  'base.source_bytes+r.body.bytes+name.length+(group.length?1:0)',
  'if(imported.has(name))bytes-=declaration(name).length;',
  'for(const n of r.targets.keys())if(n!==name&&!local.has(n)&&!imported.has(n)){signatures++;bytes+=declaration(n).length;}',
  'return signatures<=HARD.functions&&bytes<=HARD.source_bytes;',
  'group.length+1>PACK.functions||base.instructions+r.instructions>PACK.instructions||base.blocks+r.blocks>PACK.blocks'
 ])ck("exact append formula "+s,append.includes(s));
 ck("ASCII declarations and names establish byte/length agreement",code.includes('/^[\\x00-\\x7f]*$/.test(r.header)')&&code.includes('const NAME=/^[A-Za-z_][A-Za-z_0-9]*$/;')&&d.complete_original_scoped_parser.includes('need(typeof raw==="string"&&/^[\\x00-\\x7f]*$/.test(raw),"complete ASCII source")'));
 const first=section(code,"function firstFit(","function readyCalleeAffinity("),ready=section(code,"function readyCalleeAffinity(","function initialGroupings("),opt=section(code,"function optimize(","function collectFacts(");
 ck("first-fit exact cached sets refreshed after each chosen group",first.includes('usage[chosen]=e.metric(groups[chosen],chosen);need(usage[chosen].valid')&&first.includes('locals[chosen]=new Set(groups[chosen]);imported[chosen]=new Set(usage[chosen].imports.map(r=>r.name));'));
 ck("ready-callee exact cached sets refreshed after each chosen group",ready.includes('usage=e.metric(group,index);need(usage.valid')&&ready.includes('local=new Set(group);imported=new Set(usage.imports.map(r=>r.name));'));
 ck("first-fit every core callee previously assigned",first.includes('dependencies.every(n=>assigned.has(n))')&&first.includes('Math.max(...dependencies.map(n=>assigned.get(n)))'));
 ck("readiness counts unique callees not weighted occurrence count",ready.includes('[...row.targets.keys()].filter(t=>e.core.has(t)).length')&&ready.includes('for(const caller of e.incoming.get(chosen).keys())'));
 ck("every tested move has live nonempty source group",opt.includes('if(source===destination||groups[source].length<=1)return best;'));
 ck("every moved edge direction checked under simultaneous overrides",opt.includes('where(target)>index')&&opt.includes('where(caller)<index')&&opt.includes('if(!validAt(x,b,overrides)||!validAt(y,a,overrides))continue;'));
 ck("both affected groups completely remeasured",opt.includes('const am=e.metric(an,a),bm=e.metric(bn,b);return am.valid&&bm.valid?{am,bm}:null;'));
 ck("weighted cut counts unique full directed edge with multiplicity",opt.includes('edges.set(name+"\\0"+target,[name,target,n])')&&opt.includes('edges.set(caller+"\\0"+name,[caller,name,n])')&&opt.includes('gain+=n*((assigned.get(caller)!==assigned.get(target)?1:0)-(where(caller)!==where(target)?1:0))'));
 ck("every accepted optimization strictly positive",opt.includes('if(gain<=0||!prefer(candidate,best))return best;')&&opt.includes('if(gain<=0||!prefer(candidate,best))continue;'));
 ck("full weighted cut recomputed after optimization",opt.includes('final.predicted_external_call_sites===cut&&final.total_call_sites===start.total_call_sites'));
 ck("all inverse groups hash-bound before andafter",opt.includes('same(groupPin(restored[a]),step.after_a)')&&opt.includes('same(groupPin(restored[a]),step.before_a)')&&opt.includes('exact(restored,initial.groups)'));
 ck("no global optimum claim",opt.includes('global_optimum_claimed:false'));
 ck("final full object limit includes two support modules",code.includes('groups.length+support.length>HARD.objects')&&code.includes('roster.length<=HARD.objects'));
 ck("source-byte prediction checked against complete emitted raw",code.includes('identity(raw).bytes===measured.source_bytes'));
 ck("all actual raw functions andABIs kept once",code.includes('!covered.has(n)&&p.definitions[n]===runtime.definitions[n]')&&code.includes('same(p.signatures[n],runtime.signatures[n])'));
 ck("entire original support copied byteexact",code.includes('raw===supportSources[name]'));
 ck("actual ABI and module DAG gate retained",code.includes('provider.name!==unit&&same(provider.ABI,ABI)')&&code.includes('ready.length>0,"complete emitted module graph acyclic"'));
 ck("actual ELF and object/resource facts remain future gates",code.includes('actual_object_size_check_required:true')&&code.includes('actual_ELF_relocation_rows_received:false')&&code.includes('actual_stack_budget_check_required:true'));
 return {schema:"heptatorch.main-packing.narrow-independent-source-peer.v1",status:"PASS_SCOPED_SOURCE_FORMULA_AND_MOVE_SWAP_INVARIANTS_ONLY",checks:checks.length,complete_checks:checks,complete_edit_facts:editFacts,formula_reasoning:{
 signatures:"S'=S+1-I[x imported]+|targets(x) outside old locals/imports and x|. Moving x from imports to local replaces one signature rather than adding one.",
 bytes:"B'=B+bodyBytes(x)+ASCII-name-length(x)+I[old group nonempty]-I[x imported]*externalDeclBytes(x)+sum(new external declaration bytes). Existing fixed-index module/header text is unchanged.",
 legality:"Local65/3600/1000 dominate the corresponding hard block/instruction bounds. The complete signature256 and source1MiB tests remain exact. Each accepted candidate is remeasured, and complete emission reparses all raw bodies and compares predicted bytes.",
 weighted_changes:"Every changed directed edge is included once by caller-NUL-callee key, including an edge between both swapped functions. Its original source occurrence count is multiplied by the before/after external indicator difference.",
 inverse:"Groups remain nonempty and preserve canonical source topology. Full before/after group hashes and the final exact initial mapping establish inverse assignment restoration."
 },limitations:["No whole main source, cost graph or plan execution was loaded/run.","No toy graph or synthetic Owner test was constructed.","This is source analysis; actual packing feasibility, emitted units, ELF relocations, object bytes and stack budgets remain unexecuted by this peer.","Source persistence is the caller's onUnit responsibility; this API alone does not establish remote artifact readback."],whole_graph_execution:false,source_emission:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
