function reviewNative17Window4RecoveryProducer(input, identity) {
  const report={schema:"heptatorch.native17.window4.producer-source-review.v1",checks:[]};
  const canon=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
  const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  function check(label,ok,detail){if(!ok)throw Error(label);report.checks.push({label,passed:true,...(detail===undefined?{}:{detail})});}
  const c=JSON.parse(input.files["source-contract.json"]), old=JSON.parse(input.complete_original_files[c.original_namespace+"/source-contract.json"]);
  const e=JSON.parse(input.files["original-failure.json"]), m=JSON.parse(input.files["source-manifest.json"]);
  const py=input.files["receive.py"], derived=input.files["derived-window.py"];
  const ledger=JSON.parse(input.files["derived-window-ledger.json"]);
  const wf=JSON.parse(input.workflow), pwf=JSON.parse(input.complete_original_files[c.original_files?Object.keys(c.original_files).find(x=>x.startsWith(".github/")):""]);
  for(const [p,pin]of Object.entries(c.original_files))check("complete original file "+p,equal(identity(input.complete_original_files[p]),pin));
  for(const [n,pin]of Object.entries(m.files))check("complete new source "+n,equal(identity(input.files[n]),pin));
  check("all six independent producer inputs",equal(Object.keys(m.files).sort(),["README.md","derived-window-ledger.json","derived-window.py","original-failure.json","receive.py","source-contract.json"]));
  check("manifest excludes itself and workflow only",Object.keys(input.files).length===7);
  check("complete failure evidence pin",equal(identity(input.files["original-failure.json"]),c.failure_evidence));
  check("entire derived module pin",equal(identity(derived),c.derived_window));
  check("entire derivation pin",equal(identity(input.files["derived-window-ledger.json"]),c.derived_ledger));
  check("wrapper immutable contract pin",py.includes("CONTRACT_ID = "+JSON.stringify(identity(input.files["source-contract.json"]))));
  const original=input.complete_original_files[c.original_namespace+"/receive.py"];
  check("whole original source and ledger",ledger.complete_original_source===original&&equal(ledger.input,identity(original))&&equal(ledger.output,identity(derived)));
  let value=original;
  for(const [i,edit]of ledger.edits.entries()){
    check("whole edit input "+i,equal(identity(value),edit.input));
    const ats=[];let pos=0;while((pos=value.indexOf(edit.before,pos))>=0){ats.push(pos);pos+=edit.before.length;}
    check("complete edit population "+i,ats.length===edit.count&&edit.count===1&&equal(edit.positions,ats.map((p,n)=>({before_byte_offset:p,after_byte_offset:p+n*(edit.after.length-edit.before.length)}))));
    value=value.split(edit.before).join(edit.after);check("whole edit output "+i,equal(identity(value),edit.output));
  }
  check("complete forward",value===derived&&ledger.edits.length===2);
  for(const mode of ["global","coordinate"]){let rev=derived;for(const edit of [...ledger.edits].reverse()){
    if(mode==="global"){check("unique global inverse",rev.split(edit.after).length-1===edit.count);rev=rev.split(edit.after).join(edit.before);}
    else for(const pair of [...edit.positions].reverse()){check("whole coordinate inverse segment",rev.slice(pair.after_byte_offset,pair.after_byte_offset+edit.after.length)===edit.after);rev=rev.slice(0,pair.after_byte_offset)+edit.before+rev.slice(pair.after_byte_offset+edit.after.length);}
    check(mode+" inverse full identity",equal(identity(rev),edit.input));}check(mode+" inverse restores all bytes",rev===original);}
  function defs(raw){const out={},starts=[...raw.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)[(:]/gm)];for(let i=0;i<starts.length;i++){const a=starts[i],end=i+1<starts.length?starts[i+1].index:raw.indexOf('\nif __name__',a.index)>0?raw.indexOf('\nif __name__',a.index):raw.length;out[a[1]]=raw.slice(a.index,end);}return out;}
  const od=defs(original),nd=defs(derived),pd=defs(py);check("same entire definition population",equal(Object.keys(od),Object.keys(nd)));
  const changed=Object.keys(od).filter(n=>od[n]!==nd[n]).sort();check("only two complete definitions changed",equal(changed,["handoff_artifact","receive_window"]));
  for(const n of Object.keys(od).filter(x=>!changed.includes(x)))check("unchanged full original definition "+n,od[n]===nd[n]);
  check("whole receive_window only truthful custody label",nd.receive_window===od.receive_window.replace("PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY","PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY"));
  for(const n of ["need","identity","encoded","parse_json","read_stable","save","definitions","load_fixed"])check("whole unchanged wrapper support "+n,pd[n].trimEnd()===od[n].trimEnd());
  check("all limits unchanged",equal(c.limits,old.limits)&&equal(c.window_limits,old.window_limits));
  check("fixed sole recovery inputs",c.window_index===4&&c.handoff.id===17261616827&&c.original_receiving_run===50358303128&&c.original_failed_job===155408541971&&c.index.bytes===519883);
  const vals=Object.fromEntries(Object.entries(e.complete_official).map(([k,v])=>[k,JSON.parse(v)]));
  check("whole actual official resources retained",equal(Object.keys(vals).sort(),["artifacts","jobs","run"]));
  const run=vals.run,jobs=vals.jobs.jobs,arts=vals.artifacts.artifacts;
  check("real completed original failure",run.status==="completed"&&run.conclusion==="failure"&&run.run_attempt===1&&run.id===c.original_receiving_run&&run.head_sha===c.original_receiving_head);
  check("complete seven original jobs",vals.jobs.total_count===7&&jobs.length===7&&new Set(jobs.map(x=>x.id)).size===7);
  check("complete seven original artifacts",vals.artifacts.total_count===7&&arts.length===7&&new Set(arts.map(x=>x.id)).size===7);
  const bad=jobs.find(x=>x.id===c.original_failed_job);
  check("only original window4 failed",bad&&jobs.every(x=>x.status==="completed"&&x.run_id===run.id&&x.run_attempt===1&&x.head_sha===run.head_sha&&x.conclusion===(x===bad?"failure":"success")));
  check("receiver never ran",bad.steps.find(x=>x.number===3).conclusion==="failure"&&[4,5,6,7].every(n=>bad.steps.find(x=>x.number===n).conclusion==="skipped"));
  check("missing upload preserved as consequence",bad.steps.find(x=>x.number===8).conclusion==="failure"&&!arts.some(x=>x.name==="native17-original-report-window-4-50358303128-1"));
  check("fixed whole finalized handoff",equal(arts.find(x=>x.id===c.handoff.id),c.handoff.complete_metadata)&&equal(e.complete_preparation_finalized_handoff.official_artifact,c.handoff.complete_metadata));
  check("original index full identity",equal(e.complete_preparation_summary.index_identity,c.index)&&equal(e.complete_preparation_summary.windows,[0,1,2,3,4,5]));
  check("full original SSL/promisor failure",["SSL connection timeout","from promisor remote","failed with exit code 128"].every(x=>e.complete_failed_job_log.includes(x)));
  check("actual handoff belongs to original attempt1",c.handoff.name==="native17-complete-report-windows-50358303128-1"&&c.handoff.complete_metadata.workflow_run.id===run.id);
  check("original rerun gate cannot accept attempt1 as attempt2",od.handoff_artifact.includes('int(os.environ["GITHUB_RUN_ATTEMPT"])')&&od.handoff_artifact.includes('native17-complete-report-windows-%d-%d')&&!["native17-complete-report-windows-50358303128-2","native17-complete-report-windows-50358303128-2-retry"].includes(c.handoff.name));
  const job=wf.jobs.recover_window4,s=job.steps;
  check("sole independent read-only job",equal(Object.keys(wf.jobs),["recover_window4"])&&!job.needs&&!job.strategy&&job["timeout-minutes"]===30&&s.length===7);
  check("read-only permissions unchanged",equal(wf.permissions,{contents:"read",actions:"read"}));
  for(let i=1;i<=3;i++)check("complete original fixed checkout "+i,equal(s[i],pwf.jobs.windows.steps[i]));
  const oldCheckout=JSON.parse(JSON.stringify(s[0]));oldCheckout.with["sparse-checkout"]=oldCheckout.with["sparse-checkout"].slice(0,-("\n"+c.namespace+"\n"+c.workflow_path).length);
  check("current checkout only adds recovery paths",equal(oldCheckout,pwf.jobs.windows.steps[0]));
  const pre=JSON.parse(s[4].run.match(/^expected=(.*)$/m)[1]);
  check("all original and seven recovery inputs pinned before execution",Object.keys(pre).length===14);
  for(const[p,pin]of Object.entries(c.original_files))check("workflow original pin "+p,equal(pre[p],pin));
  for(const[n,raw]of Object.entries(input.files))check("workflow recovery pin "+n,equal(pre[c.namespace+"/"+n],identity(raw)));
  check("check has no token or archive request",!s[4].env&&s[4].run.includes("/receive.py --phase check")&&!s[4].run.includes("--phase prepare"));
  check("new run uses only exact fixed window CLI",equal(s[5].env,{GITHUB_TOKEN:"${{ github.token }}"})&&s[5].run.includes(c.namespace+"/receive.py --phase window")&&!s[5].run.includes("--handoff")&&!s[5].run.includes("--window-index"));
  check("complete always upload independent name",s[6].if==="always()"&&s[6].with["if-no-files-found"]==="error"&&s[6].with["retention-days"]===30&&s[6].with.name==="native17-recovered-original-window4-${{ github.run_id }}-${{ github.run_attempt }}"&&s[6].with.path.includes("native17-window4-recovery-source-check/"));
  check("same pinned original upload action",s[6].uses===pwf.jobs.windows.steps[6].uses);
  check("no allowed-error or new execution workflow",!JSON.stringify(wf).includes("continue-on-error")&&!JSON.stringify(wf).includes("matrix.")&&!JSON.stringify(wf).includes("needs.prepare"));
  for(const text of [
    'choices=("check", "window")','attempt == 1','run not in (50358303128, 50291728808)',
    'base.source_admission(','output.parent / "parent-source-admission"',
    'derived.P, derived.H, derived.CompleteXZ = base.P, base.H, base.CompleteXZ',
    'derived.__file__ == str(HERE / "derived-window.py")','base.__file__ == str(original_path)',
    'contract["handoff"]["ZIP"]["bytes"], contract["index"], 4)',
    'before = parent_snapshot(','after = parent_snapshot(',
    'complete_metadata_value(before[key], key) ==',
    'execution["status"] = "FAIL_SEPARATE_NATIVE17_WINDOW4_RECOVERY"',
    'save(output / "current-read-only-execution.json", execution)',
    'print(encoded(execution), flush=True)',
    'original_failure_reclassified=False, public_qualification="HOLD"'
  ])check("complete producer interface "+text,py.includes(text));
  check("no preparation caller or environment forgery",!py.includes('derived.prepare(')&&!py.includes('derived.main(')&&!py.includes('derived.source_admission(')&&!py.includes('os.environ["GITHUB_RUN_ATTEMPT"] =')&&!py.includes('os.environ["GITHUB_RUN_ID"] ='));
  check("full source metadata retention rather than truncation",py.includes('complete_original_source_proof=parent_proof')&&py.includes('complete_source_identities=states')&&py.includes('complete_original_source_proof_identity=identity(read_stable('));
  check("original application remains actual9 expected7",c.original_application.observed_status===9&&c.original_application.case15_expected_status===7&&c.original_application.qualification==="HOLD");
  const built=new Function("return ("+input.workflow_generator+")")()({
    complete_original_workflow:input.complete_original_files[Object.keys(c.original_files).find(x=>x.startsWith(".github/"))],
    complete_contract:input.files["source-contract.json"],complete_new_files:input.files},identity);
  check("complete workflow generator exact",built===input.workflow);
  const wholeEdit={before:input.complete_original_files[Object.keys(c.original_files).find(x=>x.startsWith(".github/"))],after:input.workflow};
  check("whole workflow global and coordinate inverse",wholeEdit.after.replace(wholeEdit.after,wholeEdit.before)===wholeEdit.before&&wholeEdit.after.slice(0)===input.workflow);
  report.status="PASS_COMPLETE_WINDOW4_RECOVERY_SOURCE_AND_FIXED_FAILURE_ONLY";
  report.complete_original_source=identity(original);report.complete_derived_source=identity(derived);
  report.complete_new_wrapper=identity(py);report.workflow=identity(input.workflow);
  report.complete_definition_count=Object.keys(od).length;report.unchanged_definitions=Object.keys(od).filter(x=>!changed.includes(x));
  report.original_failed_run=run;report.original_failed_job=bad;report.complete_original_artifacts=vals.artifacts;
  report.actual_handoff=c.handoff;report.limits=c.limits;report.window_limits=c.window_limits;
  report.actual_difference_controls={original_attempt1_name_matches:true,attempt2_original_gate_rejects_actual_attempt1_name:true,original_window4_artifact_absent:true,receiver_not_executed:true};
  report.Python_executed=false;report.original_generic_controls_repeated=false;report.any_actual_archive_received_here=false;
  report.new_receiving_run=null;report.new_window4_pass=null;report.host_bridge_complete=false;report.original_failure_reclassified=false;report.public_qualification="HOLD";
  report.check_count=report.checks.length;return report;
}
