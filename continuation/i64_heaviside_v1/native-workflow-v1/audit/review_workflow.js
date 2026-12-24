async function reviewHeavisideWorkflow(IO, H, inputPin) {
  const checks=[], reads=[], cache=new Map();
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const need=(value,label)=>{if(!value)throw Error(label);checks.push(label);};
  const key=p=>p.path+"\0"+p.blob_sha;
  async function read(p) {
    if(!p||typeof p.path!=="string")throw Error("complete explicit source pin");
    if(cache.has(key(p)))return cache.get(key(p));
    const raw=await IO.read(p);
    need(same(H.identity(raw),id(p)),"whole UTF8 three identities: "+p.path+" @ "+p.blob_sha);
    cache.set(key(p),raw);reads.push({...p});return raw;
  }
  const config=JSON.parse(await read(inputPin));
  need(config.schema==="heptatorch.i64-heaviside.workflow-review-input.v1","fixed review schema");
  const W=JSON.parse(await read(config.workflow_input)), wf=await read(config.workflow);
  const D=JSON.parse(await read(config.derivation));
  const ownerD=JSON.parse(await read(config.owner_derivation));
  const wheel=config.physical_wheel;
  const wheelManifest=JSON.parse(await read(wheel.manifest));
  need(wheel.parts.length===6&&wheelManifest.parts.length===6,"all six complete wheel physical parts");
  let wheelRaw="",wheelOffset=0;
  for(const row of wheel.parts){need(row.offset_bytes===wheelOffset,"exact wheel part byte offset");const raw=await read(row.pin);wheelRaw+=raw;wheelOffset+=H.utf8(raw).length;}
  need(same(H.identity(wheelRaw),id(wheel.logical_anchor)),"complete original logical wheel anchor reassembled");
  cache.set(key(wheel.logical_anchor),wheelRaw);reads.push({...wheel.logical_anchor,logical_reassembly:true});
  const ordered=W.files.map(p=>p.path);
  need(new Set(ordered).size===ordered.length&&same(ordered,[...ordered].sort()),"unique complete ordered runtime registry");
  need(W.file_count===config.expected_runtime_registry.files&&W.python_count===config.expected_runtime_registry.python
       &&W.full_file_bytes===config.expected_runtime_registry.bytes,"exact current runtime counts");
  need(W.files.length===W.file_count&&W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count
       &&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"counts computed from every full registry row");
  for(let i=0;i<W.files.length;i+=4){
    const settled=await Promise.allSettled(W.files.slice(i,i+4).map(read));
    for(const result of settled)if(result.status!=="fulfilled")throw result.reason;
  }
  const byPath=new Map(W.files.map(p=>[p.path,p]));
  const registry=p=>need(same(byPath.get(p.path),p),"exact runtime closure member: "+p.path);
  for(const p of [W.core_input,W.core_program,W.cold_input,W.execution_input,...Object.values(W.programs)])registry(p);
  const I=JSON.parse(await read(W.core_input)), C=JSON.parse(await read(W.cold_input)), E=JSON.parse(await read(W.execution_input));
  const counts=rows=>({files:rows.length,python:rows.filter(p=>p.path.endsWith(".py")).length,bytes:rows.reduce((n,p)=>n+p.bytes,0)});
  need(same(counts(I.fixed_dependencies),config.expected_source_registry),"exact complete SOURCE127 registry");
  need(same(counts(C.files),config.expected_cold_registry),"exact complete cold129 registry");
  for(const rows of [I.fixed_dependencies,C.files,E.files])for(const p of rows)registry(p);
  need(same(C.source_input,W.core_input)&&same(C.programs.apply,W.core_program)
      &&same(C.programs.cold,W.programs.cold),"actual cold SOURCE and program roles");
  for(const spec of Object.values(I.complete_bases)){
    registry(spec.input);registry(spec.program);
    const value=JSON.parse(await read(spec.input));
    need(same(value.programs.apply,spec.program),"original full source contract names its actual program");
    for(const p of value.fixed_dependencies)registry(p);
  }
  const operations=await read(W.core_program), support=await read(W.programs.support),
    phase=await read(W.programs.phase), runner=await read(W.programs.runner),
    cold=await read(W.programs.cold), emitter=await read(W.programs.emit);
  const replay=(before,after,edits,label,oldKey="before",newKey="after")=>{
    let out=before;
    for(const e of edits){
      need(Number.isInteger(e.count)&&e.count>0&&typeof e[oldKey]==="string"&&e[oldKey]&&typeof e[newKey]==="string"&&e[newKey]&&e[oldKey]!==e[newKey],label+" exact typed complete literal");
      need(out.split(e[oldKey]).length-1===e.count,label+" complete forward occurrence count");
      out=out.split(e[oldKey]).join(e[newKey]);
    }
    need(out===after,label+" complete forward bytes");
    for(const e of [...edits].reverse()){
      need(out.split(e[newKey]).length-1===e.count,label+" complete inverse occurrence count");
      out=out.split(e[newKey]).join(e[oldKey]);
    }
    need(out===before,label+" complete inverse bytes");
  };
  need(D.complete_stages.length===13&&D.complete_stages.reduce((n,s)=>n+s.complete_literal_edits.length,0)===39,"all13 full source routes and39 literal groups");
  for(const route of D.complete_stages)replay(await read(route.before),await read(route.after),route.complete_literal_edits,route.name);
  const py=function fn(raw,name){const s=raw.indexOf("def "+name+"(");if(s<0)throw Error(name);const n=raw.slice(s+1).search(/^def |^if __name__/m);return n<0?raw.slice(s):raw.slice(s,s+1+n);};
  const originalCore=await read(config.original_joint_program);
  for(const row of D.original_joint_python_function_preservation){
    const b=py(originalCore,row.name),a=py(operations,row.name);
    need(same(H.identity(b),row.before)&&same(H.identity(a),row.after)&&(b===a)===row.whole_equal,"complete original Python function: "+row.name);
  }
  need(D.original_joint_python_function_preservation.filter(x=>x.whole_equal).length===18,"all18 unchanged original utility/custody/main-bound helpers");
  for(const row of D.complete_original_helpers){
    const b=py(await read(row.before),row.name),a=py(await read(row.after),row.name);
    need(a===b&&same(H.identity(a),row.whole),"whole original execution helper: "+row.name);
  }
  const originalControl=await read(ownerD.original400.program),selectedControl=await read(I.owner147_extension.program);
  const inheritedControl=originalControl.replace("source_model=model_pin, source_model_functions_unchanged=True,","source_model=model_pin, source_model_functions_unchanged=False,");
  need(selectedControl.startsWith(inheritedControl)&&selectedControl.includes("def verify_owner147("),"every original400 control statement retained with accurate report declaration");
  need(selectedControl.includes("source_model_functions_unchanged=False,")&&!selectedControl.includes("model_functions_unchanged_except_classifier_select=True"),"selected model lineage does not claim unchanged original interpreter");
  const oldOwner=await read(ownerD.owner.before),newOwner=await read(ownerD.owner.after);
  replay(oldOwner,newOwner,ownerD.owner.edits,"exact two successful Owner147 classifiers");
  replay(await read(ownerD.builder.before),await read(ownerD.builder.after),ownerD.builder.edits,"fixed complete builder Owner hash");
  const lazyProof=JSON.parse(await read(ownerD.model.lazy_derivation));
  replay(await read(ownerD.model.original),await read(ownerD.model.lazy),lazyProof.edits,"complete original to proven lazy parser","old","new");
  replay(await read(ownerD.model.lazy),await read(ownerD.model.after),ownerD.model.edits,"explicit typed select model");
  need(same(I.owner147_extension.owner,ownerD.owner.after)&&same(I.owner147_extension.builder,ownerD.builder.after)
     &&same(I.owner147_extension.model,ownerD.model.after)&&same(I.owner147_extension.cases,ownerD.cases),"exact Owner147 input program/data binding");
  function definitions(raw){
    const rows=[...raw.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]* entry\([^\n]*$/gm)],out={};
    for(const m of rows){const e=raw.indexOf("\nend\n",m.index);if(e<0||out[m[1]])throw Error("unique complete HIA function");out[m[1]]=raw.slice(m.index,e+5);}
    return out;
  }
  const oldDefs=definitions(oldOwner),newDefs=definitions(newOwner);
  need(same(Object.keys(oldDefs),Object.keys(newDefs))&&Object.keys(newDefs).length===10,"all ten support functions in original order");
  need(Object.keys(oldDefs).filter(n=>oldDefs[n]!==newDefs[n]).join()==="step_impl","only complete support step_impl changes");
  const countHIA=raw=>({functions:Object.keys(definitions(raw)).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:(raw.match(/ = /g)||[]).length});
  need(same(countHIA(newOwner),config.expected_owner_support),"whole Owner10/82/427 computed");
  const calls=raw=>[...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  need(same(calls(oldOwner),calls(newOwner)),"all original ordered support calls unchanged");
  const aggregateSpec=JSON.parse(await read(config.aggregate_parts));
  let aggregate="",offset=0;
  for(const row of aggregateSpec.parts){need(row.byte_offset===offset,"complete joint aggregate part offset");const body=await read(row.pin);aggregate+=body;offset+=H.utf8(body).length;}
  need(same(H.identity(aggregate),ownerD.complete_provider_closure.source),"complete14.59MB original joint aggregate identity");
  const oldAggregate=aggregate,oldFunctions=definitions(aggregate);
  for(const route of I.incremental_routes){
    const before=await read(route.before),after=await read(route.after);
    replay(before,after,route.edits,"whole Heaviside incremental function "+route.name);
    need(aggregate.split(before).length===2,"one complete current aggregate replacement "+route.name);
    aggregate=aggregate.replace(before,after);
  }
  need(same(H.identity(aggregate),I.expected_composed_runtime)&&same(H.identity(aggregate),ownerD.complete_provider_closure.final_source),"complete final Heaviside aggregate identity");
  need(same(countHIA(aggregate),config.expected_runtime_counts),"actual complete4211/43201/198508 source counts");
  const functions=definitions(aggregate);
  need(same(Object.keys(functions),Object.keys(oldFunctions))&&Object.keys(functions).length===4211,"all complete4211 function names and order retained");
  need(Object.keys(functions).filter(n=>functions[n]!==oldFunctions[n]).length===2,"only two exact incremental runtime functions change from current joint");
  const providers=ownerD.complete_provider_closure,selected=new Set(providers.functions.map(x=>x.name));
  need(providers.functions.length===246&&selected.size===246,"exact complete provider246");
  const stores=[],writers=[],opcodeCounts={};
  for(const row of providers.functions){
    const body=functions[row.name];
    need(typeof body==="string"&&same(H.identity(body),row.identity),"complete actual147 provider: "+row.name);
    const list=calls(body);need(same(list,row.ordered_calls)&&list.every(n=>selected.has(n)),"complete recursive calls: "+row.name);
    if(body.includes("buffer.store("))stores.push(row.name);
    if(body.includes('{"function":"putw"}')||body.includes('{"function":"rankn_copy_buffer_bytes"}'))writers.push(row.name);
    for(const m of body.matchAll(/ = ([A-Za-z0-9_.]+)\(/g))opcodeCounts[m[1]]=(opcodeCounts[m[1]]||0)+1;
  }
  need(same(stores.sort(),[...providers.direct_store_functions].sort())
       &&same(writers.sort(),[...providers.direct_write_callers].sort())&&same(opcodeCounts,providers.opcode_counts),"complete provider operations/store census");
  for(const row of providers.critical_complete_functions)need(functions[row.name]===row.body,"whole actual dispatcher/provider definition: "+row.name);
  const plan=JSON.parse(await read(ownerD.cases)),oldPlan=JSON.parse(await read(config.original_current_plan));
  const modelRaw=await read(config.hosted_model),model=Function("return ("+modelRaw.trim()+")")();
  const stored=JSON.parse(await read(config.hosted_observations));
  need(stored.actual_CPython===false&&stored.actual_HIA===false&&stored.actual_Torch===false,"hosted model is not native or CPython evidence");
  const observations=model(newOwner,plan,plan.cases);
  need(same(observations,stored.complete_new153)&&observations.length===153,"all153 exact-word new decision observations replayed");
  need(observations.filter(x=>x.selected==="preserve").length===19&&observations.filter(x=>x.selected==="commit").length===134,"nineteen preserve and134 original commit outcomes");
  const predecessorCases=plan.cases.map(x=>({...x,expected:"commit"}));
  need(model(oldOwner,plan,predecessorCases).every(x=>x.selected==="commit"),"all153 ancestor decisions remain independently confirmed");
  need(stored.complete_retained254.length===254&&same(stored.complete_retained254.map(x=>x.name),oldPlan.cases.map(x=>x.name))
       &&stored.complete_retained254.filter(x=>x.selected==="preserve").length===80,"full sealed hosted254 population read; original400 remains a required actual SOURCE gate");
  need(stored.complete_original8_and_new11_mutations.length===19,"all original8 and additional11 mutation records retained");
  for(const row of stored.complete_original8_and_new11_mutations){
    need(newOwner.split(row.before).length===2,"one complete semantic mutation "+row.name);
    const mutated=newOwner.replace(row.before,row.after);
    need(mutated.split(row.after).length===2&&mutated.replace(row.after,row.before)===newOwner,"whole semantic mutation inverse "+row.name);
    const chosen=row.domain==="original8"?oldPlan:plan,one=chosen.cases.find(x=>x.name===row.case);
    need(Boolean(one),"complete fixed mutant fixture "+row.name);
    let error=null;try{model(mutated,chosen,[one]);}catch(e){error=String(e.message);}
    need(error===row.rejection,"actual hosted final semantic rejection "+row.name);
  }
  const build=Function("return ("+(await read(config.workflow_builder)).trim()+")")();
  need(build(W,config.workflow_input)===wf,"entire two-job workflow generated exactly from current frozen registry");
  const sparse=[];let active=null;
  for(const line of wf.split("\n")){
    if(line==="          sparse-checkout: |"){active=[];sparse.push(active);continue;}
    if(active){if(line.startsWith("            /"))active.push(line.slice(13));else active=null;}
  }
  const current=[...W.files.map(p=>p.path),config.workflow_input.path,config.workflow.path].sort();
  need(sparse.length===4&&same(sparse[0],current)&&same(sparse[2],current),"both complete current177-path checkouts");
  const retained=W.retained_files.map(p=>p.path);
  need(same(sparse[1],retained)&&same(sparse[3],retained)&&retained.length===68,"both fixed original retained68-path checkouts");
  need(!/\n    env:/.test(wf)&&!wf.includes("schedule:")&&wf.includes("contents: read"),"valid runner context scope, no schedule or write permission");
  need((wf.match(/compression-level: 0/g)||[]).length===2&&(wf.match(/include-hidden-files: true/g)||[]).length===2,"both jobs retain complete failure artifacts without compression loss");
  need(wf.includes("--mode source")&&wf.includes("--mode native")&&wf.includes('run_workflow.py" source')&&wf.includes('run_workflow.py" native'),"actual mode CLI for both controller and emitter");
  need(same(W.console.role_counts,{source:29,native:181})&&W.console.one_shared_budget_bytes===2097152,"one original2MiB budget and exact declared counts");
  for(const mode of ["source","native"]){
    const rows=W.console.roles[mode];need(rows.length===W.console.role_counts[mode]&&new Set(rows.map(x=>x[0])).size===rows.length&&new Set(rows.map(x=>x[1])).size===rows.length,"unique complete console roles "+mode);
  }
  const originalRoles=W.console.original_native_cold_roles;
  let position=-1;
  for(const row of originalRoles){const at=W.console.roles.native.findIndex(x=>same(x,row));need(at>position,"all32 original cold roles retain order");position=at;}
  need(W.console.roles.native.filter(x=>/case-\d+\.json$/.test(x[1])).length===102,"all50 original and52 new complete native case reports retained");
  need(emitter.includes('ROLE_COUNTS = {"source":29,"native":181}')&&emitter.includes("E.LIMIT == 2 * 1024 * 1024")
       &&(emitter.match(/E\.emit_complete_or_index\(/g)||[]).length===1,"one unchanged bounded emitter call with exact actual roster");
  need(same(W.deadlines_seconds,{recovery:2040,apply:600,execution_source:600,cold:2040,prepare:2040,original_reference:2040,heaviside_reference:2040,native_pair:2040}),"all fixed original stage deadlines");
  need(C.builder_seconds===330&&C.cold_count===2&&C.processes_each===53&&C.products_each===56&&C.unchanged_object_count===48&&C.external_source_call_sites===22177,"actual cold53x2/56x2/48original/22177 contract");
  need(W.budgets.compiler_or_linker_seconds===120&&W.budgets.each_original_private_child_seconds===600&&W.budgets.each_original_native_family_seconds===600&&W.budgets.original_children_retries===0&&W.budgets.private_preparations===1,"unchanged child120/600, zero retries and one private preparation");
  const supportOf=raw=>JSON.parse(/^SUPPORT = (\{.*\})$/m.exec(raw)[1]);
  need(same(supportOf(phase),W.programs.support)&&same(supportOf(runner),W.programs.support),"both actual parents bind the exact complete support program");
  need(support.includes('report["complete_original_SOURCE_controls"]')&&support.includes('"owner147"}')
       &&support.includes('owner["additional_case_count"] == 153')&&support.includes('owner["mutation_count"] == 11')
       &&support.includes('controls["readonly_owner"]["source_model_functions_unchanged"] is False'),"whole selected SOURCE report requires every additional Owner147 gate");
  need(phase.includes("N.run_native_pair(")&&phase.includes("N.read_native_pair(")
       &&phase.includes("A.decode(A.encode(N.run_native_pair(")&&phase.includes('returned["original_divrem_comparisons"] == 183')
       &&phase.includes('returned["new_heaviside_comparisons"] == 52'),"unmodified whole native pair API, immediate JSON freeze and finite populations");
  need(runner.includes("base_environment=True")&&support.includes('dict(os.environ) == E["execution"]["original_reference_SOURCE_environment"]'),"original BASE3 SOURCE boundary");
  need(runner.includes('go("prepare", argv, 2040, shell=True)')&&(runner.match(/go\("prepare"/g)||[]).length===1,"one actual fixed private preparation");
  need(support.includes("max(32 << 20, fact")&&support.includes("whole actual composed source counts")&&runner.includes("all106 stopped tool processes,112 full products"),"complete physical reads and full process/product verification retained");
  need(phase.includes("B.native_admission(")&&runner.includes("B.read_source(")&&runner.includes("B.read_cold(")&&support.includes('complete_SOURCE_controls_rerun_inside_native_phase"] is False'),"explicit child admission with independent parent full SOURCE/build repetition");
  need(support.includes("REPORT_LIMIT_BYTES = 64 << 20")&&runner.includes("B.put_report(")&&phase.includes("B.put_report("),"selected complete report writer64MiB; original generic custody unchanged");
  need(runner.includes("native_numeric_qualification=False")&&runner.includes('status="FAIL_ACTUAL_JOINT_HEAVISIDE_CUSTODY_PRESERVED"'),"both primary and retention failure withhold numeric qualification");
  need(W.qualification.original_divrem_actions===183&&W.qualification.additional_heaviside_actions===52
       &&W.qualification.complete_reference_action_population===370&&W.qualification.bool_clone_numeric_qualification===false
       &&W.qualification.public_heaviside_API_qualification===false&&W.qualification.full_PyTorch_qualification===false,
       "original183/new52 scope and explicit unavailable qualifications");
  return {schema:"heptatorch.i64-heaviside.workflow-complete-hosted-review.v1",
    status:"PASS_COMPLETE_FIXED_WORKFLOW_SOURCE_INTERFACE_REVIEW_ONLY",
    review_input:inputPin,workflow_input:config.workflow_input,workflow:config.workflow,
    derivation:config.derivation,check_count:checks.length,checks:[...checks].sort(),
    complete_whole_reads:[...reads].sort((a,b)=>(a.path+"@"+a.blob_sha).localeCompare(b.path+"@"+b.blob_sha,"en")),whole_logical_read_count:reads.length,
    whole_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),
    runtime_registry:{files:W.file_count,python:W.python_count,bytes:W.full_file_bytes},
    complete_owner147_new153:observations,
    complete_hosted_original254_receipt:H.identity(JSON.stringify(stored.complete_retained254)),
    complete_original8_and_additional11_mutants:stored.complete_original8_and_new11_mutations,
    aggregate_before:H.identity(oldAggregate),aggregate_after:H.identity(aggregate),
    complete_runtime_counts:countHIA(aggregate),complete_owner_counts:countHIA(newOwner),
    current_checkout_paths:current,retained_checkout_paths:retained,
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
    new_SOURCE_and_native_workflows_still_require_actual_execution:true};
}
