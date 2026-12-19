const FIXED={
  "schema": "heptatorch.public-tensor.actual50521162504-inputs.v1",
  "repository": "TrillionniumFoundation/HeptaTorch",
  "head": "cdfa249ff7989d94ce123a155ee094a267777c16",
  "originals": {
    "run": {
      "blob_sha": "542eeeecdcb7ff7a703d50c04caff609873a6bc6",
      "bytes": 13785,
      "sha256": "672b0c448d3d3c90a4a2935b6ea1588d4d1bc38e31992a099a07fbe36caadcb1"
    },
    "jobs": {
      "blob_sha": "3f4ac62d8e8b9a1b1d715088eadd882b106f7184",
      "bytes": 14270,
      "sha256": "0a961fcd15da71cd1f7947f74253c7d7425e7a1c5b051bd849ff61268892b252"
    },
    "artifacts": {
      "blob_sha": "8d24985c2efcdbc43f6c8a129ce05aa9ae5e2447",
      "bytes": 1554,
      "sha256": "c745e789b201e9beb4a902c294ab9801d1402966853fe5dabdd730d44daa7637"
    },
    "job.log": {
      "blob_sha": "247e9f4a26509427261367d28a61d8a01eb16c78",
      "bytes": 2221959,
      "sha256": "f52096699158ae00c6410c0202d93fe57738aff5c1d9449db009c6fb47883bba"
    }
  },
  "sources": [
    {
      "path": "tests/public_tensor_frontend_v1/run.py",
      "blob_sha": "a3de84c154535563030463fd6abe8c1057aef23a",
      "bytes": 4540,
      "sha256": "e865e3d5e0cfdefe264b4541876ea3c635d5be86110ed34a5b5ebad692b85840"
    },
    {
      "path": "tests/public_tensor_frontend_v1/readback.py",
      "blob_sha": "9cd87633be1ccbeaa23fa204b19fa5370a82ec01",
      "bytes": 31137,
      "sha256": "7d5bd7f62f2b6d6a0a163654ea9eda320c03b4efc76ec47c8a747b269389eb3b"
    },
    {
      "path": "tests/public_tensor_frontend_v1/common.py",
      "blob_sha": "c4c989ac6cfe77c94a8f073a737c61b65cb276e1",
      "bytes": 5434,
      "sha256": "8c0c5450419946ee79864328b10585257fe29621519b216c659dfd1912d7371e"
    },
    {
      "path": ".github/workflows/hia-public-tensor-frontend.yml",
      "blob_sha": "619264f1a252e8ef3f733cc442f178657ae916ea",
      "bytes": 133052,
      "sha256": "bbb13be9bad3f8ae749f5bbf8f1d2ef2eff265923f9af43605ae158ad54661f5"
    }
  ]
};
return function reviewTensorSupervisorFailure(I,U){
 const checks=[];const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);function need(ok,name){checks.push({name,pass:!!ok});if(!ok)throw Error("Tensor terminal: "+name)}
 need(I.schema===FIXED.schema&&I.head===FIXED.head,"complete fixed subject");for(const [name,p]of Object.entries(FIXED.originals)){need(eq(I.originals[name].origin,p),"whole original locator "+name);need(eq(U.identity(I.originals[name].raw),{bytes:p.bytes,sha256:p.sha256}),"whole original bytes "+name)}
 const S={};need(I.sources.length===4,"four complete source files");for(let i=0;i<4;i++){const p=FIXED.sources[i],s=I.sources[i];need(s.path===p.path&&eq(s.origin,p),"source locator "+p.path);need(eq(U.identity(s.raw),{bytes:p.bytes,sha256:p.sha256}),"whole source "+p.path);S[p.path]=s.raw}
 const run=JSON.parse(I.originals.run.raw),jobs=JSON.parse(I.originals.jobs.raw),arts=JSON.parse(I.originals.artifacts.raw);
 need(run.id===50521162504&&run.head_sha===FIXED.head&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure"&&run.path===".github/workflows/hia-public-tensor-frontend.yml","actual failed run identity");
 need(jobs.total_count===1&&jobs.jobs.length===1,"complete single job");const job=jobs.jobs[0];need(job.id===155886621846&&job.run_id===run.id&&job.head_sha===FIXED.head&&job.status==="completed"&&job.conclusion==="failure","exact actual job");
 need(job.steps.filter(x=>x.conclusion==="failure").length===1&&job.steps.find(x=>x.conclusion==="failure").number===44,"one failure at step44");for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===44?"failure":[45,48,52].includes(s.number)?"skipped":"success"),"original step "+s.number+" "+s.conclusion);
 need(arts.total_count===2&&arts.artifacts.length===2,"two complete artifact descriptors");for(const [id,n,hash]of[[17324091892,110287998,"23bfdcb41c3f4ac0cae61df6d6f73f73653ddfc563b7315beb604f23a3e80a7b"],[17323603873,1596454096,"5f138fee9a035d25ffcbb439a159761b34cb7a1194b712d95b1ec449985e7a5f"]]){const a=arts.artifacts.find(x=>x.id===id);need(a&&a.size_in_bytes===n&&a.digest==="sha256:"+hash&&!a.expired&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===FIXED.head,"complete artifact "+id)}
 const lines=I.originals["job.log"].raw.split("\n"),starts=lines.map((s,i)=>({s,i})).filter(x=>/Z Traceback \(most recent call last\):$/.test(x.s));need(starts.length===1,"unique original traceback");const start=starts[0].i,end=lines.findIndex((s,i)=>i>start&&s.includes("##[error]Process completed with exit code 1."));need(end>start,"complete traceback including final process status");const trace=lines.slice(start,end+1).join("\n")+"\n";
 for(const t of ['run.py", line 67, in run','pure.process_receipt(record, c, contract)','readback.py", line 422, in process_receipt','ValueError: public Tensor: the unchanged supervisor observed exit and actual final ECHILD'])need(trace.includes(t),"actual traceback "+t);
 const b="tests/public_tensor_frontend_v1/",reader=S[b+"readback.py"],runner=S[b+"run.py"],wf=S[run.path],i=reader.indexOf("def process_receipt(record, c, contract):"),j=reader.indexOf("\ndef ",i+5),body=reader.slice(i,j);
 need(i>=0&&j>i,"complete original supervisor reader body");need(runner.includes("pure.process_receipt(record, c, contract)\n            conclusion = pure.review_observation(contract, installed, selected, side)"),"actual supervisor predicate precedes proof/readback");
 for(const t of ['native["returncode"] == 0','native["exit_observed_before_deadline"] is True','native["timed_out"] is False','native["cleanup"]["complete"] is True','native["cleanup"]["observed_echild"] is True','native["cleanup"]["leader_reaped"] is True','native["cleanup"]["errors"] == []','native["cleanup"]["remaining_direct_children"] == []'])need(body.includes(t),"unchanged complete process predicate "+t);
 need(wf.includes('--output "$RUNNER_TEMP/hia-public-tensor-frontend/application"')&&wf.includes('includes += ["runner-temp/hia-public-tensor-frontend"]'),"exact application output in full dtype archive");
 return {schema:"heptatorch.public-tensor.actual50521162504-review.v1",status:"ACTUAL_ORIGINAL_SUPERVISOR_BOUNDARY_FAILURE_PRESERVED",actual:{run:run.id,job:job.id,head:run.head_sha,attempt:1,path:run.path},complete_original_inputs:FIXED.originals,complete_sources:FIXED.sources,complete_official_steps:job.steps,complete_artifact_descriptors:arts.artifacts,complete_original_traceback:trace,complete_original_process_receipt_function:body,check_count:checks.length,complete_checks:checks,required_archive:{artifact_id:17323603873,root:"runner-temp/hia-public-tensor-frontend",static_first_selection:["application/report.json","application/a/process/owner.json","application/a/process/owner.json.request.json","application/a/process/stdout.raw","application/a/process/stderr.raw","installation/installation.json"],actual_observer_report_or_journal_may_be_absent_until_original_files_received:true},scope:{original_failure_reclassified:false,original_process_owner_and_stderr_bytes_received:false,individual_failing_Owner_predicate:"UNKNOWN",proof_boundary_not_reached_in_this_trace:true,canonical_proof_fix_not_claimed_to_solve_this_actual_failure:true,ZIP_or_inline_reports_decoded:false,new_native_Python_Torch_execution:false,application_qualified:false}};
};
