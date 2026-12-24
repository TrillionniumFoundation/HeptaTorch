async function reviewOperatorInputsSourceWorkflow(H,IO){
 const Wpin={"path":"continuation/current_operator_inputs_union_v1/source-workflow-v1/workflow-input.json","blob_sha":"c41e20f1e384b807a87c6ba43136bc96b2327f4a","bytes":116173,"sha256":"dc63d0058d213f7aef99add66602bc16e2412db4560175e9cbc833093c703a87"},Dpin={"path":"continuation/current_operator_inputs_union_v1/source-workflow-v1/complete-derivation.json","blob_sha":"e7eda2329f64d6adc24ba9baeb97281c9de9c539","bytes":384745,"sha256":"0d5bb2372fa1bf4019d827c5f2edf4383d25be2e8cbecf138620e9982f4b0f8d"},Fpin={"path":".github/workflows/hia-current-operator-inputs-union-source.yml","blob_sha":"63fd968e56c1f8d0179028bc6f898dc7ada134c2","bytes":37887,"sha256":"d345f8d76a7728a900f87188b7575ddad19058eb7878ca2c1d7a31b7e98892e3"};
 const canonical=x=>Array.isArray(x)?x.map(canonical):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x);
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const checks=[],facts=[],raws={};
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 async function read(pin){
  if(raws[pin.path]!==undefined){need(same(H.identity(raws[pin.path]),id(pin)),"same complete version "+pin.path);return raws[pin.path];}
  const raw=await IO.read(pin);need(same(H.identity(raw),id(pin)),"whole "+pin.path);facts.push(pin);raws[pin.path]=raw;return raw;
 }
 const W=JSON.parse(await read(Wpin)),D=JSON.parse(await read(Dpin)),WF=await read(Fpin);
 for(let offset=0;offset<W.files.length;offset+=4){
  const batch=W.files.slice(offset,offset+4),values=await Promise.allSettled(batch.map(p=>IO.read(p)));
  for(let j=0;j<batch.length;j++){if(values[j].status!=="fulfilled")throw values[j].reason;const p=batch[j],raw=values[j].value;
   need(same(H.identity(raw),id(p)),"whole runtime "+p.path);need(raws[p.path]===undefined||raws[p.path]===raw,"no changed read version "+p.path);
   if(raws[p.path]===undefined)facts.push(p);raws[p.path]=raw;
  }
 }
 function replay(before,edits,after,label){
  let raw=before;
  for(const e of edits){need(Number.isSafeInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new,"complete distinct "+label+" literal");
   need(raw.split(e.old).length-1===e.count,"complete "+label+" forward count");raw=raw.split(e.old).join(e.new);}
  need(raw===after,"whole "+label+" forward bytes");
  for(const e of [...edits].reverse()){need(raw.split(e.new).length-1===e.count,"complete "+label+" inverse count");raw=raw.split(e.new).join(e.old);}
  need(raw===before,"whole "+label+" inverse bytes");
 }
 for(const [name,key]of [["runner","complete_literal_edits"],["syntax","edits"],["emitter","edits"],["workflow","edits"]]){
  const route=D[name];replay(await read(route.before),route[key],await read(route.after),name);
 }
 const oldW=JSON.parse(await read(D.workflow_input.before));
 let altered=JSON.parse(JSON.stringify(oldW));
 for(const change of D.workflow_input.complete_field_changes){
  need(Object.hasOwn(altered,change.key)===change.before_present
       &&(!change.before_present||same(altered[change.key],change.before)),"whole prior JSON field "+change.key);
  if(change.after_present)altered[change.key]=change.after;else delete altered[change.key];
 }
 need(same(altered,W),"whole workflow JSON forward");
 for(const change of [...D.workflow_input.complete_field_changes].reverse()){
  need(Object.hasOwn(altered,change.key)===change.after_present
       &&(!change.after_present||same(altered[change.key],change.after)),"whole successor JSON field "+change.key);
  if(change.before_present)altered[change.key]=change.before;else delete altered[change.key];
 }
 need(same(altered,oldW),"whole workflow JSON inverse");
 const I=JSON.parse(raws[W.core_input.path]),registry={};
 for(const p of [...oldW.files,...I.files,W.core_input,W.original_operator_workflow_input,...Object.values(W.programs)]){
  need(!registry[p.path]||same(registry[p.path],p),"unconflicted complete dependency "+p.path);registry[p.path]=p;
 }
 need(same(W.files,Object.keys(registry).sort().map(k=>registry[k]))&&W.file_count===289&&W.python_count===149
      &&W.full_file_bytes===17141921,"entire289/149 runtime union");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===149
      &&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"every fixed byte and Python population");
 need(same(W.budgets,oldW.budgets)&&W.console.one_shared_budget_bytes===2097152,"unchanged complete data/console limits");
 need(same(W.deadlines_seconds,{recovery:2040,apply:2040,read:2040})
      &&same(W.stage_deadlines_seconds,{"operator-baseline":600,"inputs-baseline":600,"final-composition":600}),"explicit new envelopes retain separate600 acceptance");
 need(same(W.retained_files,oldW.retained_files)&&W.retained_files.length===68
      &&W.execution.runner===oldW.execution.runner&&W.execution.architecture==="aarch64","entire original carrier and ARM execution contract");
 const current=[...W.files.map(p=>p.path),Wpin.path,Fpin.path].sort();
 need(same(current,D.complete_current_checkout)&&current.length===291,"complete291 current checkout");
 need(same(W.retained_files.map(p=>p.path).sort(),D.complete_retained_checkout),"complete68 retained checkout");
 const sparse=[...WF.matchAll(/^            \/([^\n]+)$/gm)].map(m=>m[1]);
 need(same(sparse.slice(0,291),current)&&same(sparse.slice(291),D.complete_retained_checkout),"both entire workflow sparse checkout blocks");
 need(W.console.roles.length===44&&new Set(W.console.roles.map(r=>r[0])).size===44
      &&new Set(W.console.roles.map(r=>r[1])).size===44,"complete distinct44 console roles");
 for(const role of W.console.complete_payload_priority_roles)need(W.console.roles.some(row=>row[0]===role),"declared complete priority role "+role);
 const phase=raws[W.programs.stage.path],runner=raws[W.programs.runner.path],syntax=raws[W.programs.syntax_preflight.path],emitter=raws[W.programs.emit.path];
 need(same(JSON.parse(/^CORE_INPUT = (.+)$/m.exec(phase)[1]),W.core_input)
      &&same(JSON.parse(/^CORE_PROGRAM = (.+)$/m.exec(phase)[1]),W.core_program),"whole stage core bindings");
 const tokens=[
  [phase,'self.expired = True',"permanent real timer expiry"],
  [phase,'deadline_failed = clock.expired or any(row["timeout_observed"]',"guarded final expiry cannot be swallowed"],
  [phase,'outcome["primary"] = dict(type=type(error).__name__',"original primary retained"],
  [phase,'signal.setitimer(signal.ITIMER_REAL, *previous_timer)',"whole original timer restored"],
  [phase,'signal.signal(signal.SIGALRM, previous_handler)',"whole original handler restored"],
  [phase,'len(rows) == 12',"all12 exact production state/guarded failure controls"],
  [phase,'guarded_source(clock, A.main, final_counter_check)',"unmodified actual producer executed inside exact guarded caller"],
  [phase,'clock.switch("inputs-baseline")',"original input calculation stage boundary"],
  [phase,'clock.switch("final-composition")',"whole final composition stage boundary"],
  [runner,'scope / "apply-process", 2040)',"complete new run supervised by original2040"],
  [runner,'scope / "read-process", 2040)',"complete new read supervised by original2040"],
  [runner,'read_stage(A, custody, root, scope, W, "run"',"complete run stage evidence reread"],
  [runner,'read_stage(A, custody, root, scope, W, "read"',"complete read stage evidence reread"],
  [runner,'A.same(joint["after_client14"], metadata["after_client14"])',"correct exact metadata build-client domain"],
  [runner,'len(expected_paths) == 505',"all505 original output facts"],
  [runner,'len(expected_names) == 506',"all506 retained outputs"],
  [runner,'len(fixed) == 267',"all266+input full input facts"],
  [runner,'custody.read(path, row["pin"], 64 << 20)',"whole complete report64MiB"],
  [runner,'(pin, 32 << 20)',"whole physical source32MiB"],
  [runner,'same production deadline/failure controls, permanent flag and complete restoration',"same exact SOURCE stage controls on stopped read"],
  [syntax,'compile(raw, str(path), "exec", dont_inherit=True, optimize=0)',"actual full compile before imports"],
  [emitter,'len(roles) == 44',"whole fixed44 roles"],
  [emitter,'receipt = emit_priority(E, scope, tuple(roles), captured, priority)',"complete priority selection uses exact reviewed helper"],
  [WF,'timeout-minutes: 135',"explicit new overall job envelope"],
  [WF,'timeout-minutes: 120',"explicit new execution-step envelope"],
  [WF,'persist-credentials: false',"same read-only checkout"],
  [WF,'include-hidden-files: true',"complete failure artifact retention"],
  [WF,'compression-level: 0',"complete original artifact compression mode"]
 ];
 for(const [raw,token,label]of tokens)need(raw.includes(token),label);
 need(WF.split(Wpin.sha256).length-1===3&&WF.includes(W.programs.syntax_preflight.sha256),"complete external CLI/source digests");
 function section(raw,name){
  const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"whole function "+name);const end=/\n(?=def |class |if __name__)/.exec(raw.slice(m.index+m[0].length));return raw.slice(m.index,end?m.index+m[0].length+end.index+1:undefined);
 }
 for(const name of D.runner.original_whole_functions_unchanged)need(section(raws[D.runner.before.path],name)===section(runner,name),"full unchanged original runner function "+name);
 for(const name of D.emitter.complete_functions_unchanged)need(section(raws[D.emitter.before.path],name)===section(emitter,name),"full unchanged original priority function "+name);
 for(const key of ["outer","supervisor","phase_reader","original_emitter"])need(same(W.programs[key],oldW.programs[key]),"full original supervisor/helper pin "+key);
 return {
  schema:"heptatorch.current-operator-inputs-union.source-workflow.hosted-review.v1",
  status:"PASS_COMPLETE_SOURCE_WORKFLOW_STATIC_REVIEW_ONLY",
  execution_kind:"hosted JavaScript exact-source and full-identity review only",
  input:Wpin,derivation:Dpin,workflow:Fpin,complete_whole_inputs:facts,
  whole_files:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),checks:checks.length,complete_checks:checks,
  fixed_population:{files:W.file_count,python:W.python_count,bytes:W.full_file_bytes},
  checkout:{current:291,retained:68},roles:44,console_bytes:2097152,
  complete_new_stage_driver:W.programs.stage,
  actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
  full_PyTorch_qualification:false,all_runtime_source_and_deadline_controls_pending_actual_Actions:true
 };
}
return reviewOperatorInputsSourceWorkflow;
