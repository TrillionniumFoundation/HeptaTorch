async function reviewCompleteVerifierProfile(I, read, identity) {
  const checks=[],whole=[],bodies=new Map();
  const check=(name,ok)=>{if(!ok)throw Error(name);checks.push({name,passed:true});};
  const canonical=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]))):x;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  for(const p of I.whole_inputs){check("unique "+p.path,!bodies.has(p.path));const s=await read(p);check("whole "+p.path,same(identity(s),id(p)));bodies.set(p.path,s);whole.push(p);}
  const body=p=>{if(!bodies.has(p.path))throw Error("missing "+p.path);return bodies.get(p.path);},doc=p=>JSON.parse(body(p));
  const W=doc(I.workflow_input),CI=doc(I.profile_input),D=doc(I.derivation),JW=doc(W.original_workflow_input),oldW=doc(D.workflow.before_input);
  for(const [name,x]of[["W",W],["CI",CI]]){
    check(name+" census",x.files.length===x.file_count&&x.files.filter(p=>p.path.endsWith(".py")).length===x.python_count&&x.files.reduce((s,p)=>s+p.bytes,0)===x.full_file_bytes);
    check(name+" sorted unique",new Set(x.files.map(p=>p.path)).size===x.files.length&&same(x.files.map(p=>p.path),x.files.map(p=>p.path).sort()));
    for(const p of x.files)check(name+" closed "+p.path,same(identity(body(p)),id(p)));
  }
  check("125/64 complete W",W.file_count===125&&W.python_count===64&&W.full_file_bytes===6006398);
  check("110/53 complete I",CI.file_count===110&&CI.python_count===53);
  check("original producer identity",same(W.programs.original_apply,JW.core_program)&&same(CI.programs.original_apply,JW.core_program));
  check("original complete SOURCE input",same(CI.source_input,JW.core_input));
  check("original SOURCE600 and profile2040",same(JW.deadlines_seconds,{recovery:2040,apply:600})&&W.profile_seconds===2040);
  const registry=new Map(W.files.map(p=>[p.path,p]));
  for(const p of [...JW.files,...CI.files])check("complete inherited input "+p.path,same(registry.get(p.path),p));
  const union=new Map([...JW.files,W.original_workflow_input,W.original_workflow,...CI.files,I.profile_input,I.programs.parent,I.programs.emitter].map(p=>[p.path,p]));
  check("only exact complete runtime union",same([...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),W.files));
  const region=(s,n)=>{const a=s.indexOf("def "+n+"("),b=s.indexOf("\ndef ",a+1);if(a<0)throw Error("function "+n);return s.slice(a,b<0?s.length:b+1);};
  const replay=(before,after,edits,name)=>{
    let s=before;for(const e of edits){check(name+" forward literal",s.split(e.old).length-1===e.count);s=s.split(e.old).join(e.new);}check(name+" whole forward",s===after);
    s=after;for(const e of [...edits].reverse()){check(name+" inverse literal",s.split(e.new).length-1===e.count);s=s.split(e.new).join(e.old);}check(name+" whole inverse",s===before);
  };
  for(const r of D.complete_unchanged_functions)check("whole helper "+r.name,region(body(r.before_program),r.name)===region(body(r.after_program),r.name)&&same(identity(region(body(r.before_program),r.name)),r.complete_body_identity));
  for(const name of ["profile_bootstrap","parent_bootstrap","source_admission"]){const r=D[name];check(name+" complete regions",region(body(r.before_program),r.name)===r.before&&region(body(r.after_program),r.name)===r.after);replay(r.before,r.after,r.edits,name);}
  check("source admission only added separator",D.source_admission.after===D.source_admission.before+"\n");
  replay(body(D.emitter.before),body(D.emitter.after),D.emitter.edits,"emitter");
  replay(oldW.workflow_template,W.workflow_template,D.workflow.template_edits,"workflow");
  const wf=body(I.workflow),oldwf=body(D.workflow.before);
  check("entire workflow materialization",wf===W.workflow_template.split("@COST_WORKFLOW_SHA256@").join(I.workflow_input.sha256));
  check("two exact input bindings",W.workflow_template.split("@COST_WORKFLOW_SHA256@").length-1===2);
  const step=(s,id)=>{const i=s.indexOf("        id: "+id+"\n"),a=s.lastIndexOf("      - name:",i),b=s.indexOf("      - name:",i+1);if(i<0)throw Error(id);return s.slice(a,b<0?s.length:b);};
  for(const id of ["retained","scope","execution"])check("unchanged entire step "+id,step(wf,id)===step(oldwf,id));
  const sparse=wf.match(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g);
  check("two sparse sections",sparse&&sparse.length===2);
  const paths=sparse.map(s=>s.split("\n").filter(x=>x.startsWith("            /")).map(x=>x.slice(13)));
  check("127 exact current paths",paths[0].length===127&&same(paths[0],[...W.files.map(p=>p.path),I.workflow_input.path,I.workflow.path].sort()));
  check("68 original retained paths",paths[1].length===68&&same(paths[1],W.retained_files.map(p=>p.path).sort()));
  check("seven steps/no schedule/ARM", (wf.match(/^      - name:/gm)||[]).length===7&&!wf.includes("\n  schedule:")&&wf.includes("runs-on: ubuntu-24.04-arm"));
  check("actual isolated CLI",wf.includes("/usr/bin/python3.12 -I -S -B")&&wf.includes(I.programs.parent.path));
  const worker=body(I.programs.profile),parent=body(I.programs.parent),emitter=body(I.programs.emitter);
  check("single unchanged complete verifier call",(worker.match(/profiler\.runcall\(A\.verify_candidate,/g)||[]).length===1&&!worker.includes("candidate_apply"));
  check("observed call count checked",worker.includes("stats.stats[target][0:2] == (1, 1)"));
  check("complete report compared",worker.includes("all(identical(saved[key], value) for key, value in returned.items())"));
  check("all five family controls",worker.includes('{"shift", "divrem", "bool_clone", "geometry", "readonly_owner"}'));
  check("physical reads retained",worker.includes("data = original_read(path, expected, limit)")&&worker.includes("observed_custody.stable()"));
  check("observer removed",worker.includes("observed_custody.read = original_read")&&worker.includes("profiler.disable()"));
  check("whole pstats/source dictionary",worker.includes("marshal.dumps(stats.stats)")&&worker.includes("statistics_rows(marshal.loads(profile_raw)), rows"));
  check("every function and caller",worker.includes("for key in sorted(stats):")&&worker.includes("for caller in sorted(callers):"));
  check("pure stopped full reread",!parent.includes("verify_candidate(")&&parent.includes('A.same(stats["complete_functions"], rows)')&&parent.includes("A.inventory(directory) == names"));
  check("original supervisor/stopped guards",parent.includes("J.run_phase(")&&parent.includes("R.stopped(")&&parent.includes("A.same(before, after)"));
  check("35 complete console roles",W.console.roles.length===35&&new Set(W.console.roles.map(r=>r[0])).size===35&&new Set(W.console.roles.map(r=>r[1])).size===35);
  const originalNames=new Set(JW.console.roles.map(r=>r[0]));
  check("19 source roles retained in order",same(W.console.roles.filter(r=>originalNames.has(r[0])),JW.console.roles)&&JW.console.roles.length===19);
  check("same2MiB/originalcontrols",emitter.includes("E.controls(scope)")&&emitter.includes("E.LIMIT == 2 * 1024 * 1024"));
  check("summary/statistics priority tested",emitter.includes('["index-only", "complete", "complete"]')&&emitter.includes('row["role"] == "profile-statistics"'));
  const actual=doc(I.actual_parse_readback);doc(I.actual_truth_timeout_readback);
  check("equivalence succeeds without measured speedup",actual.complete_actual_comparison.status==="PASS_COMPLETE_LOCAL_PARSE_CACHE_SOURCE_REPLAY_ONLY"&&actual.actual_observed_seconds.candidate>=actual.actual_observed_seconds.original);
  return {schema:"heptatorch.joint-verifier-profile.hosted-review.v1",status:"PASS_HOSTED_COMPLETE_PROFILE_CONSTRUCTION_ONLY",
    checks:checks.length,complete_checks:checks,whole_inputs:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0),complete_whole_inputs:whole,
    runtime_files:W.file_count,runtime_python:W.python_count,runtime_bytes:W.full_file_bytes,current_checkout_paths:127,retained_checkout_paths:68,
    original_source_seconds:600,profile_seconds:2040,original_verifier_calls_planned:1,
    actual_CPython_profile:false,actual_HIA:false,actual_Torch:false,native_qualification:false,measured_speedup_claim:false};
}