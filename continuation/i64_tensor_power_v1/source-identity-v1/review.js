async function runPowerSourceContractReview(IO,H,I) {
  const checks=[], pins=new Map(), bodies=new Map();
  const canon=v=>Array.isArray(v)?v.map(canon):(v&&typeof v==="object"
    ?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v);
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  const check=(ok,label)=>{checks.push({label,ok:!!ok});if(!ok)throw Error(label);};
  const ids=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(rows){
    const todo=[];for(const p of rows){const prev=pins.get(p.path)||todo.find(q=>q.path===p.path);
      if(prev){if(!same(ids(prev),ids(p)))throw Error("conflicting pin "+p.path);}else todo.push(p);}
    for(let a=0;a<todo.length;a+=4){
      const group=todo.slice(a,a+4), results=await Promise.allSettled(group.map(p=>IO.read(p)));
      for(let j=0;j<group.length;j++){const p=group[j],r=results[j];if(r.status!=="fulfilled")throw r.reason;
        check(same(H.identity(r.value),ids(p)),"whole "+p.path);pins.set(p.path,p);bodies.set(p.path,r.value);}
    }
  }
  await read([I.derivation,I.input,I.workflow_input,I.reader,I.readme]);
  const D=JSON.parse(bodies.get(I.derivation.path));
  await read(D.program_routes.flatMap(r=>[r.before,r.after]).concat([D.original_input]));
  for(const route of D.program_routes){
    let value=bodies.get(route.before.path);
    for(const e of route.literals){const parts=value.split(e.before);
      check(parts.length-1===e.count,"forward literal "+(e.label||route.after.path));
      let out=parts[0],offsets=[];for(let j=1;j<parts.length;j++){offsets.push(out.length);out+=e.after+parts[j];}
      if(e.after_offsets)check(same(offsets,e.after_offsets),"complete forward positions");value=out;}
    check(value===bodies.get(route.after.path),"whole forward "+route.after.path);
    for(const e of [...route.literals].reverse()){
      if(e.after_offsets){for(const at of [...e.after_offsets].reverse()){
        check(value.slice(at,at+e.after.length)===e.after,"exact reverse position");
        value=value.slice(0,at)+e.before+value.slice(at+e.after.length);}}
      else{check(value.split(e.after).length-1===e.count,"reverse literal count");value=value.split(e.after).join(e.before);}}
    check(value===bodies.get(route.before.path),"whole reverse "+route.before.path);
  }
  const P=JSON.parse(bodies.get(I.input.path)),old=JSON.parse(bodies.get(D.original_input.path));
  let replay=JSON.parse(JSON.stringify(old));
  for(const op of D.input_changes.operations){let obj=replay;for(const k of op.path.slice(0,-1))obj=obj[k];
    const k=op.path[op.path.length-1];check(same(obj[k],op.before),"whole JSON before "+op.path.join("."));
    obj[k]=op.after;}
  check(same(replay,P),"complete new input by declared three operations");
  for(const op of [...D.input_changes.operations].reverse()){let obj=replay;for(const k of op.path.slice(0,-1))obj=obj[k];
    const k=op.path[op.path.length-1];check(same(obj[k],op.after),"whole JSON reverse before");obj[k]=op.before;}
  check(same(replay,old),"complete original input inverse");
  const W=JSON.parse(bodies.get(I.workflow_input.path));await read(W.files);
  for(const V of [P,W]){
    check(V.files.length===V.file_count,"whole file census");
    check(V.files.filter(p=>p.path.endsWith(".py")).length===V.python_count,"whole Python census");
    check(V.files.reduce((s,p)=>s+p.bytes,0)===V.full_file_bytes,"whole byte census");
    check(same(V.files.map(p=>p.path),[...new Set(V.files.map(p=>p.path))].sort()),"unique ordered paths");}
  check(P.file_count===87&&P.python_count===35&&W.file_count===93&&W.python_count===39,"fixed87/35 and93/39");
  for(const p of P.files)check(W.files.some(q=>same(p,q)),"complete producer closure "+p.path);
  for(const p of Object.values(W.programs).concat(Object.values(W.inputs),[W.original_program]))
    check(W.files.some(q=>same(p,q)),"whole execution role "+p.path);
  check(same(W.retained_files,P.retained_files)&&W.retained_files.length===68
    &&W.retained_commit===P.retained_commit&&W.retained_tree===P.retained_tree,"same68 original retained descriptors");
  check(same(P.programs.build,D.program)&&same(W.inputs.build,I.input)&&same(W.programs.source_reader,I.reader),"complete producer and reader role pins");
  const revised=bodies.get(D.program.path),original=bodies.get(D.original_program.path);
  const funcs=s=>[...s.matchAll(/^def (\w+)\(/gm)].map(x=>x[1]);
  check(same(funcs(revised),funcs(original)),"complete producer function roster");
  check(D.program_routes[0].literals.length===4,"only PREFIX and three corrected apply_power predicates");
  for(const key of ["parent_source71","source71"]){
    const rows=Object.entries(P[key]),two=rows.filter(([,p])=>same(Object.keys(p).sort(),["bytes","sha256"])),
      three=rows.filter(([,p])=>same(Object.keys(p).sort(),["blob_sha","bytes","sha256"]));
    check(rows.length===71&&two.length===60&&three.length===11,"exact71 mixed field split "+key);
    check(same(three.map(([p])=>p),D.fixed_identity_shapes[key].three_field_paths),"all11 Git identities "+key);
    check(same(P[key],old[key]),"all71 fixed identities unchanged "+key);
    check(revised.includes('need(set(source) == set(I["'+key+'"])')
      &&revised.includes('actual[key] for key in I["'+key+'"][name]'),"actual exact paths and per-file fixed-key projection "+key);}
  for(const key of ["client14","parent_client14","limits","after_runtime","after_counts","external_calls","budgets","power_fixed"])
    check(same(P[key],old[key]),"unchanged complete contract "+key);
  const delta=JSON.parse(bodies.get(P.power_fixed.derivation.path)),clients=[];
  for(const r of delta.client_routes){const before=bodies.get(r.before.path),after=bodies.get(r.after.path),
      b=r.literal.before,a=r.literal.after;
    check(before.split(b).length===2&&before.split(a).length===1&&before.replace(b,a)===after,"original whole client forward "+r.name);
    check(after.split(a).length===2&&after.replace(a,b)===before&&after.split(b).length>1,"original reverse premise false and complete insertion inverse "+r.name);
    clients.push({name:r.name,whole_forward_inverse_equal:true,old_reverse_zero_count_premise_false:true});}
  check(clients.length===3,"all three clients");
  const reader=bodies.get(I.reader.path);
  for(const x of ["source = A.read_source(","original.apply_power(J, bodies, parent, client)",
    'original.replace_whole(after, following, prior, "power client inverse")',
    "after_source, after_client = A.apply_power(I, bodies, parent, client)",
    "observed == after_source and observed_client == after_client",
    'len(controls["complete_scalar_power_observations"]) == 437',
    'len(controls["complete_public_client_routes"]) == 9'])
    check(reader.includes(x),"actual Python SOURCE entry "+x);
  check(reader.includes(JSON.stringify(D.program))&&reader.includes(JSON.stringify(D.input)),"reader whole literal input and producer pins");
  const WF=D.program_routes.find(r=>r.after.path.endsWith(".yml")).after,wf=bodies.get(WF.path);
  const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)]
    .map(m=>m[1].trimEnd().split("\n").map(s=>s.trim()));
  check(sparse.length===2,"two current/retained checkouts");
  check(same(sparse[0],[...W.files.map(p=>p.path),I.workflow_input.path,WF.path].sort()),"exact95 current checkout");
  check(same(sparse[1],W.retained_files.map(p=>p.path)),"exact68 retained checkout");
  const pre=bodies.get(W.programs.preflight.path);
  check(wf.includes(pre.split("\n").slice(0,-1).map(s=>"          "+s).join("\n")+"\n"),"whole inline preflight");
  check(wf.split(I.workflow_input.sha256).length-1===3,"three exact W SHA strings");
  check(same(W.phase_seconds,{recovery:2040,source:600,"source-read":600})
    &&W.workflow_seconds===3600&&W.workflow_step_minutes===62&&W.job_minutes===100,"unchanged child and explicit outer limits");
  check(wf.includes("timeout --signal=TERM --kill-after=30s 3600s")&&wf.includes("timeout-minutes: 62")&&wf.includes("timeout-minutes: 100"),"actual workflow configured limits");
  check(W.emission_roles.length===36&&W.emission_role_count===36
    &&new Set(W.emission_roles.map(x=>x.role)).size===36,"complete36 emission roles");
  check(W.priority_roles.length===12&&new Set(W.priority_roles).size===12
    &&W.priority_roles.every(x=>W.emission_roles.some(r=>r.role===x)),"complete12 priority roles");
  check(W.console_bytes===2097152&&!/\n\s+cat /.test(wf),"single2MiB custom output budget");
  const controller=bodies.get(W.programs.workflow.path);
  check(controller.includes("import hashlib\n")&&controller.includes("A.recovery_terminals(")
    &&controller.includes('same(value["complete_source_report"], source)'),"original complete stop/source interfaces and emitter dependency");
  check(!wf.includes("Makefile")&&!wf.includes("tools/current_operator_profile_v1/**"),"no broad default trigger");
  const whole=[...pins.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  return canon({schema:"heptatorch.i64-power.source-contract-repair.hosted-review.v1",
    status:"PASS_COMPLETE_STATIC_DERIVATION_ACTUAL_PYTHON_PENDING",
    checks,check_count:checks.length,whole_files:whole,whole_file_count:whole.length,
    whole_file_bytes:whole.reduce((s,p)=>s+p.bytes,0),complete_source_shapes:D.fixed_identity_shapes,
    client_inverse_proof:clients,producer:{program:D.program,input:D.input,files:87,python:35,bytes:P.full_file_bytes},
    actual_entry:{workflow:WF,workflow_input:I.workflow_input,reader:I.reader,runtime_files:93,python_files:39,
      bytes:W.full_file_bytes,current_checkout:95,retained_checkout:68,phase_seconds:W.phase_seconds,
      roles:36,priorities:12,console_bytes:2097152},
    qualification:{actual_CPython_executed:false,actual_HIA_compilation:false,actual_native_execution:false,
      actual_Torch:false,numerical_qualification:false,full_PyTorch_qualification:false},
    limitations:["Hosted JavaScript only; actual CPython compile, restored source, full437/9 controls and stopped readback must pass in the new workflow.",
      "Original68 retained descriptors are preserved; no new physical retained checkout is claimed."]});
}
