async function reviewPortablePowerActions(IO,H,I) {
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
  const D=JSON.parse(await read(I.derivation)),W=JSON.parse(await read(I.input)),WF=JSON.parse(await read(I.workflow));
  const program=await read(I.program),HD=JSON.parse(await read(I.handoff));await read(I.readme);
  for(const v of [D,HD])need(eq(v.program,I.program)&&eq(v.input,I.input)&&eq(v.workflow,I.workflow),"exact final execution pins");
  const C=JSON.parse(await read(D.execution_closure_rule.current[0])),A=JSON.parse(await read(D.execution_closure_rule.current[1]));
  const union=new Map();
  for(const p of [...C.files,D.execution_closure_rule.current[0],...A.files,D.execution_closure_rule.current[1],...D.execution_closure_rule.additional]){
    if(union.has(p.path))need(eq(union.get(p.path),p),"no runtime drift "+p.path);else union.set(p.path,p);
  }
  const expected=[...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(eq(W.files,expected),"complete independent union of original controller and acquisition");
  need(C.file_count===181&&A.file_count===35,"original181 and35 input populations");
  need(W.file_count===190&&W.python_count===93&&W.file_bytes===27424841,"independent190/93/27424841 census");
  need(W.files.length===190&&W.files.filter(p=>p.path.endsWith(".py")).length===93&&W.files.reduce((n,p)=>n+p.bytes,0)===W.file_bytes,"counts from complete descriptors");
  need(eq(W.fixed,D.unchanged_sources)&&eq(W.programs.workflow,I.program),"all fixed role bindings");
  for(const p of Object.values(W.fixed))need(eq(union.get(p.path),p),"fixed full role in union "+p.path);
  const WI=JSON.parse(await read(I.wheel_index)),parts=await many(WI.parts.map(r=>r.pin));let wheel="",offset=0;
  need(WI.parts.length===6,"six complete original wheel carrier parts");
  for(let j=0;j<parts.length;j++){need(WI.parts[j].ordinal===j&&WI.parts[j].byte_offset===offset,"whole ordered wheel part "+j);wheel+=parts[j];offset+=H.identity(parts[j]).bytes;}
  const wp={path:WI.original_path,...WI.identity};
  need(eq(union.get(wp.path),wp)&&offset===2227036,"full reconstructed original wheel descriptor");
  accept(wp,wheel,"six complete parts independently reassembled in this review");
  await many(W.files);
  need(eq(W.retained_files,C.retained_files)&&W.retained_commit===C.retained_commit&&W.retained_tree===C.retained_tree,"complete retained68 original order identities and commit");
  need(W.retained_files.length===68&&W.retained_files.reduce((n,p)=>n+p.bytes,0)===17070606,"retained68 whole byte census");
  await many(W.retained_files);
  const B=D.budget_repair,old=await read(B.before),oldW=JSON.parse(await read(B.before_input)),oldWF=JSON.parse(await read(B.before_workflow));
  let forward=old;
  for(const [j,d] of B.literals.entries()){need(forward.split(d.before).length-1===d.count,"exact program forward literal "+j);forward=forward.split(d.before).join(d.after);}
  need(forward===program&&B.literals.length===21,"full program forward21");
  for(const [j,d] of [...B.literals].reverse().entries()){need(forward.split(d.after).length-1===d.count,"exact program inverse literal "+j);forward=forward.split(d.after).join(d.before);}
  need(forward===old,"full program inverse");
  function apply(value,ops,inverse){
    const out=JSON.parse(JSON.stringify(value));
    for(const [j,d] of (inverse?[...ops].reverse():ops).entries()){
      const parent=d.path.slice(0,-1).reduce((a,k)=>a[k],out),last=d.path.at(-1),absent=inverse?d.after_absent:d.before_absent,nextAbsent=inverse?d.before_absent:d.after_absent,prior=inverse?d.after:d.before,next=inverse?d.before:d.after;
      need(absent?!(last in parent):(last in parent&&eq(parent[last],prior)),"full JSON prior "+inverse+":"+j);
      if(nextAbsent)delete parent[last];else parent[last]=JSON.parse(JSON.stringify(next));
    }return out;
  }
  need(B.input_operations.length===9&&B.workflow_operations.length===7,"complete9+7 JSON operations");
  need(eq(apply(oldW,B.input_operations,false),W)&&eq(apply(W,B.input_operations,true),oldW),"entire input JSON forward and inverse");
  need(eq(apply(oldWF,B.workflow_operations,false),WF)&&eq(apply(WF,B.workflow_operations,true),oldWF),"entire workflow JSON forward and inverse");
  const bw=await read(D.emitter.source),E=cache.get(key(W.fixed.emitter));let em=D.emitter.before;
  need(bw.includes(em),"complete original emitter source function");
  for(const d of D.emitter.literals){need(em.split(d.before).length-1===d.count,"exact emitter literal");em=em.split(d.before).join(d.after);}
  need(em===D.emitter.after&&program.includes(em),"complete emitter forward");
  for(const d of [...D.emitter.literals].reverse())em=em.split(d.after).join(d.before);
  need(em===D.emitter.before&&D.emitter.literals.length===2&&E.includes("LIMIT=2*1024*1024"),"complete emitter inverse and original2MiB");
  const common=cache.get(key(W.fixed.common));
  need(common.includes(B.deadline_before)&&B.deadline_before.replace("def deadline(","def stage_deadline(")===B.deadline_after&&program.includes(B.deadline_after),"original complete deadline only symbol renamed");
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
  need(eq(sparse,[...W.files.map(p=>p.path),I.input.path,I.workflow.path,W.selection_path].sort())&&sparse.length===193&&new Set(sparse).size===193,"exact193 current checkout paths");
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
  return {schema:"heptatorch.portable-power.metadata-actions.independent-complete-review.v1",status:"PASS_COMPLETE_STATIC_ACTIONS_INTERFACES_ONLY",checks:checks.length,complete_checked_predicates:checks,whole_logical_inputs:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.bytes,0),whole_inputs:whole,program:I.program,input:I.input,workflow:I.workflow,derivation:I.derivation,current_runtime:{files:W.file_count,python:W.python_count,bytes:W.file_bytes},retained:{files:68,bytes:17070606,commit:W.retained_commit,tree:W.retained_tree},actual_actions_budget:W.outer_budget,original_controller_budget:W.budget,current_checkout_paths:sparse,output_role_count:415,priority_role_count:239,original_case_count:37,original_public_forms:111,complete_frozen_inner_inputs_unchanged:true,original20minute_budget_rejected_and_explicitly_repaired:true,deterministic_accounting:"Whole reads settle before ordered predicate and whole-file accounting; no asynchronous check append.",future_selection_supplied:false,actual_CPython:false,actual_downloads:0,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
