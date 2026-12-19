const FIXED = {
  "schema": "heptatorch.public-autograd.actual-cdfa-failure-inputs.v1",
  "repository": "TrillionniumFoundation/HeptaTorch",
  "head": "cdfa249ff7989d94ce123a155ee094a267777c16",
  "originals": {
    "run": {
      "blob_sha": "7668ba143ac7a3673a6ab5f4543c73015880ba01",
      "bytes": 13803,
      "sha256": "06b33f3d5a6851654c46418c091fb36d6e7e04c0118b3a6aea13256a9ec2b0f4"
    },
    "jobs": {
      "blob_sha": "6dd10e96fe5b0bf5078e53bd1f5c192ef863efcb",
      "bytes": 15404,
      "sha256": "7ab23b3107d1a44e1e102a0074e570c0279696743d5641411f97adb93544e781"
    },
    "artifacts": {
      "blob_sha": "97d02312af809b09230e4df7e013f88779d44746",
      "bytes": 1554,
      "sha256": "7e051e887d619ccc0c67dd415cd22b54f454dbe3c3db20093b7058d722941f10"
    },
    "job.log": {
      "blob_sha": "2a91a39dc5fafff68839f5d1c7fbc1840d08c474",
      "bytes": 2224848,
      "sha256": "12ab5e97f723be995ff25d8697bd232d43063e50c5d8faa9a204b312e5bdb574"
    }
  },
  "sources": [
    {
      "path": "tests/public_tensor_autograd_frontend_v1/baseline_readback.py",
      "blob_sha": "b57404070f707741e7a6c555ea626439cadc6fe7",
      "bytes": 31281,
      "sha256": "14dcbedce886332daf58ac55bfb2413b9c42a2ed81948d51722a52c7890a5586"
    },
    {
      "path": "tools/public_tensor_autograd_frontend_v1/package/heptatorch/tensors.py",
      "blob_sha": "7d20be5b5cbfbf33d4f1ad55644d407a301808b8",
      "bytes": 39350,
      "sha256": "e1f36e0a8764e16333ea0f825681ca5503e5a0d5535ca44422f52b03dc80d864"
    },
    {
      "path": "tests/public_tensor_autograd_frontend_v1/baseline_run.py",
      "blob_sha": "2ba62b1dfdfe1f50a8b44c25ad9ecd7e2b8dd73a",
      "bytes": 4576,
      "sha256": "8d8ae2c4d156c90321df0dbc12a44aa0ef8c6005af81fbeca2228ef358bbd501"
    },
    {
      "path": "tests/public_tensor_autograd_frontend_v1/baseline_observe.py",
      "blob_sha": "05827521c960b1ae501ef3573a714cc366b8381e",
      "bytes": 18540,
      "sha256": "9d74ecbc895e1f48ec71005e58cea950ea31c27a66a163f61015591749bfb07e"
    },
    {
      "path": "tests/public_tensor_autograd_frontend_v1/common.py",
      "blob_sha": "2ecb71db6fe3532034acd471f047bf32b509269e",
      "bytes": 5488,
      "sha256": "635a21c41c79fcefb974df6e390e0b5d1f4ab64cda1e50a9beabdb111f3427f0"
    },
    {
      "path": "tools/current_runtime/main3777_streamed_linker_native_v1/archive.py",
      "blob_sha": "fe6a74225ed52949f0559bc9cea27fbc532b7c7e",
      "bytes": 12963,
      "sha256": "83cbaaf3cf369b1014bb8c89083e91bfb0c410c944f5ec5651872dc69be1b3eb"
    },
    {
      "path": ".github/workflows/hia-public-tensor-autograd-frontend.yml",
      "blob_sha": "90356600232cf9aaae32f4a2743bcfd6ff3ffadf",
      "bytes": 141513,
      "sha256": "7ff5bc27b732914cd9e2828b6f900ff1eec1152287de8f04941fbddde8913250"
    }
  ]
};
return function reviewActualCDFABaselineFailure(I,U) {
 const checks=[];function need(ok,name,detail=null){checks.push({name,pass:!!ok,detail});if(!ok)throw Error("actual cdfa baseline failure: "+name)}const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(I.schema===FIXED.schema&&I.head===FIXED.head&&I.repository===FIXED.repository,"fixed receipt subject");
 need(eq(Object.keys(I.originals),Object.keys(FIXED.originals)),"complete four original evidence records");
 for(const [name,pin] of Object.entries(FIXED.originals)){const item=I.originals[name];need(item&&typeof item.raw==="string"&&eq(item.origin,pin),"original locator "+name);need(eq(U.identity(item.raw),{bytes:pin.bytes,sha256:pin.sha256}),"complete original bytes "+name)}
 need(I.sources.length===7,"seven complete fixed sources");const S={};
 for(let i=0;i<7;i++){const p=FIXED.sources[i],x=I.sources[i];need(x.path===p.path&&eq(x.origin,p),"source locator "+p.path);need(eq(U.identity(x.raw),{bytes:p.bytes,sha256:p.sha256}),"whole source "+p.path);S[p.path]=x.raw}
 const run=JSON.parse(I.originals.run.raw),jobs=JSON.parse(I.originals.jobs.raw),arts=JSON.parse(I.originals.artifacts.raw);
 need(run.id===50521162492&&run.run_attempt===1&&run.workflow_id===460478916&&run.event==="push"&&run.head_sha===FIXED.head&&run.path===".github/workflows/hia-public-tensor-autograd-frontend.yml"&&run.status==="completed"&&run.conclusion==="failure","complete official failed run tuple");
 need(jobs.total_count===1&&jobs.jobs.length===1,"single complete job list");const job=jobs.jobs[0];
 need(job.id===155886621760&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===FIXED.head&&job.status==="completed"&&job.conclusion==="failure","actual failed job tuple");
 need(eq(job.steps.map(s=>s.number),[...Array.from({length:58},(_,i)=>i+1),110,111,112,113,114,115,116,117]),"all66 official steps exact sequence");
 for(const s of job.steps){const e=s.number===44?"failure":([45,46,47,48,49,50,53,57].includes(s.number)?"skipped":"success");need(s.status==="completed"&&s.conclusion===e,"official step "+s.number+" "+e,s.name)}
 const expectedArts=[
 {id:17324157074,name:"hia-public-dtype-frontend-50521162492-1",size_in_bytes:1596931524,digest:"sha256:9dd5645cbafb67de81fd551fa4bc2712cc7349a581a31573c925e26439fa4596"},
 {id:17323683745,name:"hia-main3777-qualified-streamed-50521162492-1",size_in_bytes:110295255,digest:"sha256:73e755c0f01fb930347947ddc32d2375d29807072f2e156de5cee174bc3ef402"}];
 need(arts.total_count===2&&arts.artifacts.length===2,"both complete artifact descriptors");
 for(let i=0;i<2;i++){const a=arts.artifacts[i],f=expectedArts[i];need(Object.entries(f).every(([k,v])=>a[k]===v)&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===FIXED.head,"actual artifact identity "+f.id)}
 const lines=I.originals["job.log"].raw.split("\n"),traces=lines.map((s,i)=>({s,i})).filter(x=>/Z Traceback \(most recent call last\):$/.test(x.s));
 need(traces.length===1,"unique original top-level traceback");const start=traces[0].i,end=lines.findIndex((v,i)=>i>=start&&v.includes("##[error]Process completed with exit code 1."));
 need(start===3193&&end===3210,"full original failure interval");const trace=lines.slice(start,end+1).join("\n")+"\n";
 for(const t of ['baseline_run.py", line 68, in run','conclusion = pure.review_observation(contract, installed, selected, side)','baseline_readback.py", line 336, in review_observation','session, history = read_session(row, c, contract, proof)','baseline_readback.py", line 157, in read_session','ValueError: public Tensor: actual original persistent session and honest closure boundary'])need(trace.includes(t),"original traceback "+t);
 const b="tests/public_tensor_autograd_frontend_v1/",reader=S[b+"baseline_readback.py"],runner=S[b+"baseline_run.py"],observer=S[b+"baseline_observe.py"],runtime=S["tools/public_tensor_autograd_frontend_v1/package/heptatorch/tensors.py"],wf=S[run.path],archive=S["tools/current_runtime/main3777_streamed_linker_native_v1/archive.py"];
 const a=reader.indexOf('    c.need(runtime["schema"] == "heptatorch.public.tensor-autograd-runtime.v1"'),tail='           "actual original persistent session and honest closure boundary")',z=reader.indexOf(tail,a);need(a>=0&&z>a,"full failed compound predicate");const predicate=reader.slice(a,z+tail.length);
 for(const t of ['runtime["complete_original_build_readback"] == build_proof','runtime["closed"] is True','runtime["broken_transport"] is False','runtime["pending_release_count"] == 0','runtime["tracked_public_handles"] == []','runtime["errors"] == []','runtime["native_exit_code"] == row["native_exit_code"] == 0','runtime["original_input_and_response_body_bytes"] == 1048576','runtime["original_read_deadline_seconds"] == 120','runtime["original_close_deadline_seconds"] == 5','runtime["full_frontend_qualified"] is False'])need(predicate.includes(t),"original predicate "+t);
 const clauses=[
 [runner,'for side in ("a", "b"):'],[runner,'pure.process_receipt(record, c, contract)\n            conclusion = pure.review_observation(contract, installed, selected, side)'],
 [runner,'stdout_path=process / "stdout.raw", stderr_path=process / "stderr.raw",'],[runner,'receipt_path=process / "owner.json", qualification_seconds=180, cleanup_seconds=3)'],
 [runner,'except BaseException:\n        result["traceback"] = traceback.format_exc()\n        save()\n        raise'],
 [observer,'journal=str(runtime.journal)'],[observer,'report["sessions"].append(item)'],[observer,'tempfile.tempdir = str(journals)'],[observer,'journal=output / "secondary-journal"'],
 [runtime,'complete_original_build_readback=self._proof'],[runtime,'self._journal / "runtime.json"'],
 [wf,'includes += ["runner-temp/hia-public-tensor-autograd"]'],[wf,'--output "$RUNNER_TEMP/hia-public-tensor-autograd/baseline"'],[wf,'--root "$RUNNER_TEMP/hia-main3777-qualified-streamed"'],
 [archive,'root, output, base = args.root.absolute(), args.output.absolute(), args.base.absolute()'],[archive,'for directory, subdirs, leaves in os.walk(root, followlinks=False):']];
 for(let i=0;i<clauses.length;i++)need(clauses[i][0].includes(clauses[i][1]),"source path/control "+i,clauses[i][1]);
 const rows=[];for(let i=0;i<lines.length;i++){const m=/^(\d{4}-\d{2}-\d{2}T\S+Z) (\{.*\})$/.exec(lines[i]);if(!m)continue;let value;try{value=JSON.parse(m[2])}catch{continue}if(["PASS_NATIVE_BUILD_ONLY","PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK","COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED"].includes(value.status))rows.push({line:i+1,timestamp:m[1],raw:m[2],value})}
 const builds=rows.filter(x=>x.value.status==="PASS_NATIVE_BUILD_ONLY");need(builds.length===2&&builds.every(x=>x.value.source_sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"&&x.value.native_sha256==="8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"&&x.value.functions===3777&&x.value.units_planned===63&&x.value.runtime_qualified===false),"two emitted build summaries without transferred qualification");
 const outer=rows.filter(x=>x.value.status==="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK");need(outer.length===1&&outer[0].value.members===44283&&outer[0].value.full_payload_bytes===4078115449&&outer[0].value.archive_sha256==="03db95922b3989aee6dde7d6c307b0208294520b0aea60fc90858268bd9a54ce"&&outer[0].value.qualification==="transport-only","emitted archive summary distinct from ZIP receipt");
 return {schema:"heptatorch.public-autograd.actual-cdfa-failure-review.v1",status:"ACTUAL_ORIGINAL_FAILURE_PRESERVED_COMPLETE_OFFICIAL_AND_LOG_ONLY",actual_run:{id:run.id,job_id:job.id,head:run.head_sha,attempt:run.run_attempt,workflow_id:run.workflow_id,path:run.path},
 complete_original_inputs:FIXED.originals,complete_sources:FIXED.sources,complete_official_steps:job.steps,complete_artifact_descriptors:arts.artifacts,complete_original_traceback:trace,traceback_identity:U.identity(trace),complete_original_failing_predicate:predicate,predicate_identity:U.identity(predicate),selected_complete_original_stdout_records:rows,
 required_actual_archive:{artifact_id:17324157074,archive_root:"runner-temp/hia-public-tensor-autograd",exact_static_paths:["baseline/report.json","baseline/a/actual/report.json","baseline/a/process/owner.json","baseline/a/process/stdout.raw","baseline/a/process/stderr.raw","installation/installation.json"],dynamic_paths_source:"baseline/a/actual/report.json sessions[].journal; verify canonical path and archive containment before selecting",dynamic_complete_files:["runtime.json","admission.json","request-events.jsonl","request-events-readback.json","runtime-state.json","session/transport.json","session/requests.frames.bin","session/responses.frames.bin"],native_build_artifact_has_only_its_own_root:17323683745},
 actual_failed_individual_predicate_field:"UNKNOWN_UNTIL_ORIGINAL_ARCHIVED_RUNTIME_AND_PROOF_BYTES_RECEIVED",tuple_list_source_issue_is_not_claimed_as_archived_field_evidence:true,original_failure_reclassified:false,original_native_report_chunks_decoded:false,artifact_ZIP_bytes_received:false,original_runtime_json_received:false,original_session_binary_received:false,new_native_or_Python_or_Torch_execution:false,complete_application_qualified:false,check_count:checks.length,complete_checks:checks};
};
