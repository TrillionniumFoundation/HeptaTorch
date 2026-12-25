async function reviewRootSeedPortablePowerActions(IO,H,I) {
  const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
  const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
  const checks=[],whole=[],cache=new Map(),key=p=>p.path+"\0"+p.blob_sha;
  function need(ok,name){if(!ok)throw Error(name);checks.push(name);}
  function accept(p,raw,source="whole immutable blob"){
    const id=H.identity(raw);
    need(eq(id,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole three identities "+p.path+"@"+p.blob_sha);
    if(cache.has(key(p)))need(cache.get(key(p))===raw,"stable repeated whole "+p.path);
    else{cache.set(key(p),raw);whole.push({path:p.path,...id,source});}
    return raw;
  }
  async function many(pins){
    const result=[];
    for(let start=0;start<pins.length;start+=6){
      const group=pins.slice(start,start+6),settled=await Promise.allSettled(group.map(p=>cache.has(key(p))?Promise.resolve(cache.get(key(p))):IO.read(p)));
      for(let j=0;j<group.length;j++){if(settled[j].status!=="fulfilled")throw settled[j].reason;result.push(accept(group[j],settled[j].value));}
    }
    return result;
  }
  async function read(p){return (await many([p]))[0];}
  const D=JSON.parse(await read(I.derivation)),Wraw=await read(I.input),WFraw=await read(I.workflow);
  const W=JSON.parse(Wraw),WF=JSON.parse(WFraw),program=await read(I.program),HD=JSON.parse(await read(I.handoff));
  await read(I.readme);
  const OR=JSON.parse(await read(I.predecessor_READY)),CR=JSON.parse(await read(I.component_READY));
  need(eq(D.predecessor_READY,I.predecessor_READY)&&eq(D.component_READY,I.component_READY),"exact original Actions and new component authorities");
  need(eq(D.program.after,I.program)&&eq(D.input.after,I.input)&&eq(D.workflow.after,I.workflow),"derivation final execution pins");
  need(eq(HD.program,I.program)&&eq(HD.input,I.input)&&eq(HD.workflow,I.workflow)&&eq(HD.controller_ready,I.component_READY),"handoff final program input workflow and controller");
  need(eq(OR.program,D.program.before)&&eq(OR.input,D.input.before)&&eq(OR.workflow,D.workflow.before),"whole published Actions predecessor");
  const old=await read(D.program.before),oldWraw=await read(D.input.before),oldWFraw=await read(D.workflow.before);
  const oldW=JSON.parse(oldWraw),oldWF=JSON.parse(oldWFraw);
  const C=JSON.parse(await read(W.fixed.controller_input)),A=JSON.parse(await read(W.fixed.acquisition_input));
  need(eq(CR.execution.input,W.fixed.controller_input)&&eq(CR.execution.controller,W.fixed.controller)&&eq(CR.execution.preflight,W.fixed.preflight),"exact three new controller execution bindings");
  need(eq(W.complete_unchanged_controller,W.fixed.controller_input)&&eq(W.complete_unchanged_acquisition,W.fixed.acquisition_input),"explicit frozen nested input domains");
  need(eq(D.closure.original_input,D.input.before)&&eq(D.closure.controller_input,W.fixed.controller_input)&&eq(D.closure.additional,[W.fixed.controller_input,I.program]),"complete declared union rule");
  const union=new Map();
  for(const p of [...oldW.files,...C.files,...D.closure.additional]){
    need(eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"exact full descriptor fields "+p.path);
    if(union.has(p.path))need(eq(union.get(p.path),p),"no drift between complete inputs "+p.path);else union.set(p.path,p);
  }
  const expected=[...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(eq(W.files,expected),"exact union of original190 and new197 complete execution inputs");
  need(oldW.file_count===190&&C.file_count===197&&A.file_count===35,"frozen original190 new197 acquisition35 populations");
  need(W.file_count===208&&W.python_count===103&&W.file_bytes===29448983,"new208/103/29448983 full census");
  need(W.files.length===208&&W.files.filter(p=>p.path.endsWith(".py")).length===103&&W.files.reduce((n,p)=>n+p.bytes,0)===W.file_bytes,"counts from every complete descriptor");
  for(const p of oldW.files)need(eq(union.get(p.path),p),"original execution path wholly preserved "+p.path);
  for(const p of A.files)need(eq(union.get(p.path),p),"unchanged acquisition closure "+p.path);
  need(eq(W.programs.workflow,I.program),"new outer program full identity");
  for(const p of Object.values(W.fixed))need(eq(union.get(p.path),p),"full fixed role belongs to closure "+p.path);
  const changedRoles=["controller","controller_input","preflight"];
  need(eq(Object.keys(W.fixed).sort(),Object.keys(oldW.fixed).sort()),"same twelve fixed role names");
  for(const role of Object.keys(W.fixed))if(!changedRoles.includes(role))need(eq(W.fixed[role],oldW.fixed[role]),"unchanged authority role "+role);
  need(eq(W.fixed.controller,C.programs.controller)&&eq(W.fixed.preflight,C.programs.preflight),"new controller original self identity and preflight");
  const WI=JSON.parse(await read(I.wheel_index)),wheelParts=await many(WI.parts.map(x=>x.pin));
  let wheel="",wheelOffset=0;
  need(WI.parts.length===6,"six complete physical wheel manifest parts");
  for(let n=0;n<wheelParts.length;n++){
    need(WI.parts[n].ordinal===n&&WI.parts[n].byte_offset===wheelOffset,"complete wheel part offset "+n);
    wheel+=wheelParts[n];wheelOffset+=H.identity(wheelParts[n]).bytes;
  }
  const wheelPin={path:WI.original_path,...WI.identity};
  need(wheelOffset===2227036&&eq(union.get(wheelPin.path),wheelPin),"complete original wheel manifest selected");
  accept(wheelPin,wheel,"six complete physical parts reassembled by this review");
  await many(W.files);
  const GI=JSON.parse(await read(I.aggregate_index)),sourceParts=await many(GI.parts.map(x=>x.pin));
  let source="",sourceOffset=0;
  need(GI.parts.length===21&&GI.parts_count===21,"all21 complete original source carrier parts");
  for(let n=0;n<sourceParts.length;n++){
    need(GI.parts[n].ordinal===n&&GI.parts[n].byte_offset===sourceOffset&&eq(union.get(GI.parts[n].pin.path),GI.parts[n].pin),"complete source carrier order and identity "+n);
    source+=sourceParts[n];sourceOffset+=H.identity(sourceParts[n]).bytes;
  }
  need(sourceOffset===14593108&&GI.logical_original.blob_sha==="6fa07727fc7e885894116b6521361646363eee58","complete original aggregate identity domain");
  accept(GI.logical_original,source,"21 complete physical parts reassembled by this review");
  need(eq(W.retained_files,C.retained_files)&&eq(W.retained_files,oldW.retained_files)&&W.retained_commit===C.retained_commit&&W.retained_tree===C.retained_tree,"same complete retained roster commit and tree");
  need(W.retained_files.length===68&&W.retained_file_count===68&&W.retained_files.reduce((n,p)=>n+p.bytes,0)===17070606&&W.retained_file_bytes===17070606,"all68 original retained file identities and bytes");
  await many(W.retained_files);
  let forward=old;
  need(D.program.literals.length===3,"only three complete program literal groups");
  for(const [n,l]of D.program.literals.entries()){
    need(typeof l.before==="string"&&typeof l.after==="string"&&l.before!==l.after&&Number.isInteger(l.count)&&l.count>0,"well-formed fixed literal "+n);
    need(forward.split(l.before).length-1===l.count,"exact whole program forward count "+n);
    forward=forward.split(l.before).join(l.after);
  }
  need(forward===program,"complete outer program forward reconstruction");
  for(const [n,l]of [...D.program.literals].reverse().entries()){
    need(forward.split(l.after).length-1===l.count,"exact whole program inverse count "+n);
    forward=forward.split(l.after).join(l.before);
  }
  need(forward===old,"complete outer program inverse reconstruction");
  function functions(raw){
    const starts=[...raw.matchAll(/^(?:@[^\n]+\n)*def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];
    return starts.map((m,n)=>{
      const main=raw.indexOf("\nif __name__",m.index),end=n+1<starts.length?starts[n+1].index:main<0?raw.length:main;
      return {name:m[1],raw:raw.slice(m.index,end)};
    });
  }
  const of=functions(old),nf=functions(program);
  need(of.length===27&&nf.length===27&&D.program.complete_unchanged_functions.length===27,"complete27 original and final Python functions");
  for(let n=0;n<of.length;n++){
    need(of[n].name===nf[n].name&&of[n].raw===nf[n].raw,"complete unchanged function "+of[n].name);
    need(eq({name:of[n].name,...H.identity(of[n].raw)},D.program.complete_unchanged_functions[n]),"whole protected function identity "+of[n].name);
  }
  const prefix=program.match(/^PREFIX = "([^"]+)"$/m)[1],schema=program.match(/^SCHEMA = "([^"]+)"$/m)[1];
  const fixed=JSON.parse(program.match(/^FIXED = json.loads\(r'''([^\n]+)'''\)$/m)[1]);
  need(prefix==="continuation/i64_tensor_power_v1/portable-root-seed-actions-v1"&&schema==="heptatorch.portable-power.root-seed-actions.v1"&&W.schema===schema&&eq(fixed,W.fixed),"actual executable namespace schema and complete fixed literal");
  function apply(value,ops,inverse){
    const out=JSON.parse(JSON.stringify(value));
    for(const [n,o]of (inverse?[...ops].reverse():ops).entries()){
      const parent=o.path.slice(0,-1).reduce((a,k)=>a[k],out),last=o.path.at(-1);
      const absent=inverse?o.after_absent:o.before_absent,nextAbsent=inverse?o.before_absent:o.after_absent;
      const prior=inverse?o.after:o.before,next=inverse?o.before:o.after;
      need(absent?!(last in parent):(last in parent&&eq(parent[last],prior)),"complete JSON prior "+inverse+":"+n+":"+o.path.join("."));
      if(nextAbsent)delete parent[last];else parent[last]=JSON.parse(JSON.stringify(next));
    }
    return out;
  }
  need(D.input.operations.length===27&&D.workflow.operations.length===8,"exact27 input and8 YAML field ledger");
  const wforward=apply(oldW,D.input.operations,false),wback=apply(W,D.input.operations,true);
  need(eq(wforward,W)&&eq(wback,oldW)&&JSON.stringify(norm(wforward),null,2)+"\n"===Wraw&&JSON.stringify(norm(wback),null,2)+"\n"===oldWraw,"entire input forward and inverse including original formatting");
  const yforward=apply(oldWF,D.workflow.operations,false),yback=apply(WF,D.workflow.operations,true);
  need(eq(yforward,WF)&&eq(yback,oldWF)&&JSON.stringify(yforward,null,2)+"\n"===WFraw&&JSON.stringify(yback,null,2)+"\n"===oldWFraw,"entire JSON YAML forward and inverse including original formatting");
  need(D.workflow.complete_run_literal_routes.length===4,"all four actual shell execution routes");
  for(const route of D.workflow.complete_run_literal_routes){
    let v=route.before;
    need(oldWF.jobs[W.job].steps[route.step].run===route.before&&WF.jobs[W.job].steps[route.step].run===route.after,"complete before and after shell script "+route.step);
    for(const l of route.literals){need(v.split(l.before).length-1===l.count,"complete shell forward count "+route.step);v=v.split(l.before).join(l.after);}
    need(v===route.after,"complete shell forward "+route.step);
    for(const l of [...route.literals].reverse()){need(v.split(l.after).length-1===l.count,"complete shell inverse count "+route.step);v=v.split(l.after).join(l.before);}
    need(v===route.before,"complete shell inverse "+route.step);
  }
  const protectedInput=Object.keys(oldW).filter(k=>!["activation","complete_unchanged_controller","file_bytes","file_count","files","fixed","programs","python_count","schema","selection_path"].includes(k));
  for(const k of protectedInput)need(eq(oldW[k],W[k]),"whole original input field unchanged "+k);
  need(eq(W.activation,{...oldW.activation,only_push_path:W.selection_path})&&W.selection_path===prefix+"/actual-producer-selection.json","only future selection path changes");
  const F=JSON.parse(cache.get(key(C.fixed.functional_input))),P=JSON.parse(cache.get(key(C.fixed.profile_input)));
  need(C.profile==="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"&&F.profile===C.profile&&P.profile===C.profile,"complete selected root-seed profile domain");
  need(eq(C.fixed.profile,CR.selected_profile.producer)&&eq(C.fixed.profile_input,CR.selected_profile.input)&&eq(F.programs.profile,C.fixed.profile)&&eq(F.inputs.profile,C.fixed.profile_input),"producer functional and controller exact identity chain");
  need(eq(P.after_runtime,CR.selected_profile.aggregate)&&P.after_runtime.blob_sha==="86c827b0aca6be4d5d16339d5561e58e693a7b3c"&&P.after_runtime.bytes===14699158,"complete86 source aggregate descriptor");
  need(eq(P.after_counts,{functions:4230,blocks:43460,instructions:199786})&&Object.keys(P.source71).length===71&&Object.keys(P.client14).length===14&&Object.keys(P.limits).length===14&&P.external_calls===22463&&Object.keys(P.unchanged_objects).length===44,"current71/14/4230/43460/199786/14limits/22463/44 domain");
  need(eq(F.client14,P.client14)&&eq(F.cases,W.fixed.cases)&&F.case_count===37&&F.primary_calls===111&&eq(F.forms,["method","function","operator"])&&F.requires_grad===false&&F.overload==="pow.Tensor_Tensor"&&F.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","same exact31a tensor power cases and full14");
  for(const p of [...F.files,...P.files])need(eq(union.get(p.path),p),"nested complete runtime descriptor "+p.path);
  need(eq(F.programs.runner,C.fixed.collector)&&eq(F.programs.portable_oracle,C.fixed.consumer)&&eq(F.inputs.portable_oracle,C.fixed.consumer_input)&&eq(C.fixed.consumer,CR.execution.consumer_API.module),"complete consumer and parent pin chain");
  need(C.branch_caps.hia===4320&&C.branch_caps.portable===6720&&eq(C.phase_caps,{hia:4200,portable_run:4200,portable_read:2400,functional_run:7800,functional_read:4200}),"original independent branches and all five phase caps");
  need(F.outer_seconds===7800&&F.read_seconds===4200&&F.budgets.required_prior_portable_initial_read_seconds===2400&&F.budgets.prior_preparation_included_in_parent_budget===false,"initial real portable read remains separate");
  const B={inline_after:WF.jobs[W.job].steps[1].run.split("<<'PY'\n")[1].split("\nPY\n")[0]};
  need(eq(W.emission,oldW.emission)&&eq(W.outer_budget,oldW.outer_budget)&&eq(W.budget,oldW.budget),"entire emission and both original budget domains unchanged");
  need(eq(W.budget,C.budget)&&W.budget.total_step_minutes===357,"historical original357 budget unchanged");
  const ob=W.outer_budget;
  need(eq(ob.step_minutes,{current_checkout:7,parallel_acquisition:24,preflight:6,supervised_controller:316,emission:1,upload:5}),"new complete outer allocation");
  need(Object.values(ob.step_minutes).reduce((a,b)=>a+b,0)===359&&ob.job_minutes===360&&ob.job_margin_minutes===1,"actual359/360 arithmetic");
  need(20+5+20+1370+20===ob.explicit_acquisition_command_bound_seconds&&ob.explicit_acquisition_command_bound_seconds===1435&&ob.actions_acquisition_seconds===1440,"full1435second acquisition inside1440");
  need(20+18900+30===18950&&ob.actions_controller_seconds===18960&&ob.controller_step_remaining_seconds===10,"all controller prelude plus18900+30 inside316");
  need(20+300<=360&&ob.original_preflight_seconds===300,"original preflight300 fully retained");
  need(eq(W.branch_caps,{artifact:1200,producer:600,retained:600})&&eq(W.supervision_caps,{artifact:1230,producer:630,retained:630}),"original entry and new outer supervision separate");
  function fn(raw,name){const a=raw.indexOf("def "+name+"(");need(a>=0,"whole function "+name);let b=raw.indexOf("\ndef ",a+1),g=raw.indexOf("\nif __name__",a+1);if(b<0)b=g<0?raw.length:g;return raw.slice(a,b);}
  const pe=fn(program,"prepare_execute"),pf=fn(program,"prepare_preflight"),main=fn(program,"main");
  need(pe.includes("value=acquired(X)")&&pe.includes("XC=C.bootstrap(")&&pe.includes("return C,XC,args"),"controller complete readback and bootstrap inside preparation");
  need(pf.includes("acquired_report=acquired(X)")&&pf.includes("return F,argv"),"preflight complete readback and load inside preparation");
  need(main.indexOf("with stage_deadline(SETUP_SECONDS")<main.indexOf("prepared=prepare_execute(X)")&&main.indexOf("prepared=prepare_execute(X)")<main.indexOf('        if args.mode=="acquire":')&&main.includes("prepared=prepare_preflight(X)"),"one20second bound surrounds both actual full preludes");
  need(fn(program,"execute").includes("return C.execute_controller(XC,args)")&&fn(program,"preflight").includes("return F.main()"),"original executions start after prelude deadline");
  const acquire=fn(program,"acquire"),parallel=fn(program,"parallel_acquisition"),verify=fn(program,"verify_processes");
  for(const token of ["with A.deadline(ACQUIRE_SECONDS","with A.deadline(POST_READ_SECONDS",'with stage_deadline(20,"complete final acquisition report retention")','report.update(status="FAIL_COMPLETE_PARALLEL_ACQUISITION",complete=False,','if report["elapsed_seconds"]>=ACQUIRE_SECONDS:'])need(acquire.includes(token),"bounded complete acquisition "+token);
  for(const token of ['item["tree"]=T.ProcessTree(item["child"].pid)',"child.wait(timeout=5)","tree.stop()",'"timeout_seconds"]','row["receipt"]=save',"original_entry_seconds=CAPS[role]"])need(parallel.includes(token),"real full stop and original bounds "+token);
  for(const token of ['row["exit_code"]==0','row["fully_waited"] is True','row["all_exact_incarnations_stopped"] is True','row["timed_out"] is False','row["forced_cleanup"] is False','row["complete_original_streams"] is True',"A.Custody().fact"])need(verify.includes(token),"whole stopped process gate "+token);
  const Cbody=cache.get(key(W.fixed.controller)),Sbody=cache.get(key(W.fixed.acquisition_support)),Gbody=cache.get(key(W.fixed.producer_checkout)),Abody=cache.get(key(W.fixed.acquire));
  need(Sbody.includes('readback.get("exact_source_oracle_qualification") is True')&&Sbody.includes('report.get(name) is True'),"unchanged strict successful producer admission");
  need(Abody.includes("acquisition_readback=")&&Gbody.includes("checkout_readback="),"actual whole branch stdout contracts");
  need(Cbody.includes('"installation-readback.json"')&&Cbody.includes('"functional-readback.json"'),"original complete installation and functional read outputs");
  const gh=s=>"$"+"{{ "+s+" }}",job=WF.jobs["portable-pytorch-source-oracle"],steps=job.steps;
  need(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===360&&eq(WF.permissions,{actions:"read",contents:"read"}),"actual platform job and minimum permissions");
  need(eq(WF.on,{push:{branches:["hia/continuation-20261215"],paths:[W.selection_path]}})&&W.activation.selection_file_created===false&&!W.files.some(p=>p.path===W.selection_path),"only future real selection activates; none supplied");
  need(eq(steps.map(s=>s["timeout-minutes"]),[7,24,6,316,1,5]),"whole workflow actual step allocations");
  const sparse=steps[0].with["sparse-checkout"].split("\n").map(p=>p.slice(1));
  need(eq(sparse,[...W.files.map(p=>p.path),I.input.path,I.workflow.path,W.selection_path].sort())&&sparse.length===211&&new Set(sparse).size===211,"exact211 current checkout paths");
  need(steps[0].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[0].with.path==="."&&steps[0].with.ref===gh("github.sha")&&steps[0].with["persist-credentials"]===false&&steps[0].with["fetch-depth"]===1&&steps[0].with["sparse-checkout-cone-mode"]===false,"real fixed HEAD checkout with no persisted token");
  need(steps[1].env.HEPTATORCH_ACQUISITION_TOKEN===gh("github.token")&&steps.slice(2).every(s=>!s.env),"token only acquisition step");
  need(steps[1].run.includes("env -u HEPTATORCH_ACQUISITION_TOKEN python3.12 -I -S -B -")&&steps[1].run.includes(B.inline_after),"whole inline initial compilation without token");
  need(eq(JSON.parse(B.inline_after.match(/^expected=(\{[^\n]+\})$/m)[1]),I.input)&&B.inline_after.includes("signal.setitimer(signal.ITIMER_REAL,20)")&&B.inline_after.includes("signal.setitimer(signal.ITIMER_REAL,5)"),"final full input pin and20+5 compile deadlines");
  for(const [j,mode] of [[1,"acquire"],[2,"preflight"],[3,"execute"],[4,"emit"]])need(steps[j].run.includes("--mode "+mode)&&steps[j].run.includes("--input-sha256 "+I.input.sha256)&&!steps[j].run.includes("cat "),"fixed actual command and no unbudgeted cat "+mode);
  need(steps[4].if===gh("always()")&&steps[5].if===gh("always()"),"failure emission/upload always");
  need(steps[5].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"&&steps[5].with["include-hidden-files"]===true&&steps[5].with["compression-level"]===0&&steps[5].with["retention-days"]===14,"complete fixed artifact upload");
  need(eq(steps[5].with.path.split("\n"),HD.outputs.upload_paths)&&HD.outputs.upload_paths.length===12,"all12 distinct input/output domains retained");
  const original=[["controller-report","controller","REPORT.json"],["controller-failure","controller","FAILURE.json"],["outer-entry","controller_transport","entry-report.json"],["parallel-preparation","controller","branches/complete-parallel-preparation.json"],["oracle-binding","controller","oracle-binding.json"],["functional-report","collector","REPORT.json"],["functional-failure","collector","FAILURE.json"]];
  for(const b of ["hia","portable"])for(const n of ["REPORT.json","monitor-report.json","monitor-process.json","outer-process/runner.json","outer-process/runner.stderr"])original.push([b+"-"+n.replaceAll("/","-"),"controller","branches/"+b+"/"+n]);
  for(const m of ["run","read"])for(const n of ["runner.json","runner.stderr","phase-record.json"])original.push(["functional-"+m+"-"+n,"controller","functional-processes/"+m+"/"+n]);
  const roles=W.emission.roles;
  need(eq(roles.slice(0,23),original.map(([role,root,relative])=>({role,root,relative}))),"all original23 roles retained in order");
  need(roles.length===415&&new Set(roles.map(r=>r.role)).size===415&&W.emission.priorities.length===239&&new Set(W.emission.priorities).size===239,"whole415roles239priorities");
  for(const r of W.emission.priorities)need(roles.some(v=>v.role===r),"complete priority role "+r);
  need(W.emission.console_bytes===2097152&&W.emission.part_bytes===24576&&W.emission.partial_payloads===false,"one2MiB whole-file packet budget");
  const cases=JSON.parse(cache.get(key(W.fixed.cases)));need(cases.cases.length===37,"frozen37 original cases");
  for(const [j,c] of cases.cases.entries()){
    need(roles.some(r=>r.role==="values-"+c.id&&r.root==="emission"&&r.relative==="cases/"+c.id+".json"),"original three actual records "+c.id);
    for(const f of ["method","function","operator"])for(const state of ["before","actual"])need(roles.some(r=>r.role==="reference-"+c.id+"-"+f+"-"+state&&r.relative==="reference/observations/"+String(j).padStart(3,"0")+"-"+f+"-"+state+".json"),"original reference observation "+c.id+"/"+f+"/"+state);
  }
  const projection=fn(program,"project_cases");
  for(const t of ['native_raw=whole(native_path,limit=64 << 20)','case_raw=whole(case_path,pin,64 << 20)','case["record_first"]==index*3','case["record_end"]==index*3+3','original_records=records','new_numeric_qualification=False'])need(projection.includes(t),"complete original projection "+t);
  for(const t of ["env.pop(TOKEN,None)","secrets.clear()","secret_output_rejected=rejected","TOKEN not in os.environ"])need(program.includes(t),"no persistent token "+t);
  need(Abody.includes('"storage_authorization_sent"')&&Gbody.includes("http.followRedirects")&&Gbody.includes("self.token = None"),"unchanged download storage and Git credential boundaries");
  need([D.scope.CPython_execution,D.scope.network_execution,D.scope.Torch_execution,D.scope.HIA_execution,D.scope.numeric_qualification,D.scope.full_PyTorch_qualification].every(v=>v===false),"no execution or qualification from static review");
  return {
    schema:"heptatorch.portable-power.root-seed-actions.complete-static-review.v1",
    status:"PASS_COMPLETE_STATIC_ACTIONS_SUCCESSOR_ONLY",
    checks:checks.length,complete_checked_predicates:checks,
    whole_logical_inputs:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_inputs:whole,
    program:I.program,input:I.input,workflow:I.workflow,derivation:I.derivation,
    predecessor_READY:I.predecessor_READY,component_READY:I.component_READY,
    derivation_counts:{program_literal_groups:3,complete_original_functions_unchanged:27,input_field_operations:27,workflow_field_operations:8},
    current_runtime:{files:W.file_count,python:W.python_count,bytes:W.file_bytes,original190_preserved:true},
    retained:{files:68,bytes:17070606,commit:W.retained_commit,tree:W.retained_tree},
    original_aggregate_reconstructed:GI.logical_original,original_wheel_manifest_reconstructed:wheelPin,
    selected_profile:CR.selected_profile,
    actual_actions_budget:W.outer_budget,original_controller_budget:W.budget,
    current_checkout_paths:sparse,actual_existing_checkout_paths:sparse.filter(p=>p!==W.selection_path),
    output_role_count:415,priority_role_count:239,original_case_count:37,original_public_forms:111,
    complete_frozen_inner_inputs_unchanged:true,original_fixed_deadline_repair_retained:true,
    deterministic_accounting:"Complete reads settle before ordered predicate and whole-file accounting; no concurrent appends.",
    future_selection_supplied:false,actual_CPython:false,actual_downloads:0,actual_Torch:false,actual_HIA:false,
    new_tests:0,refs_modified:false,native_numeric_qualification:false,full_PyTorch_qualification:false
  };
}
