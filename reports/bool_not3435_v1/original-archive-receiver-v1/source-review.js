function reviewBoolOriginalArchiveReceipt(input, generated, builder, identity) {
 const checks=[];const need=(ok,label,evidence=null)=>{checks.push({label,ok:!!ok,evidence});if(!ok)throw Error(label);};
 const ns="tools/bool_not25_actual50411623228_receipt_v1",wf=".github/workflows/hia-bool25-original-archives-receipt.yml";
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const files=generated.files,r=files[ns+"/receive.py"],d=files[ns+"/diagnose.py"],c=JSON.parse(files[ns+"/contract.json"]),e=JSON.parse(files[ns+"/source-evidence.json"]),w=JSON.parse(files[wf]),lock=JSON.parse(files[ns+"/source-lock.json"]);
 const rebuilt=new Function("return ("+builder+")")()(input,identity);
 need(equal(rebuilt,generated),"whole builder replay equals every complete generated object");
 need(Object.keys(files).length===12,"twelve complete production files only");
 need(Object.keys(files).every(x=>x===wf||x.startsWith(ns+"/")),"no existing production or original workflow path overwritten");
 for(const [p,raw] of Object.entries(files)){
  need(equal(identity(raw),generated.source_members.find(x=>x.path===p)&&Object.fromEntries(Object.entries(generated.source_members.find(x=>x.path===p)).filter(([k])=>k!=="path"))),"whole literal generated identity "+p);
  if(p!==wf&&p!==ns+"/source-lock.json")need(equal(identity(raw),lock.files[p]),"complete bootstrap source lock "+p);
 }
 need(Object.keys(lock.files).length===10&&equal(identity(files[ns+"/source-lock.json"]),generated.source_lock),"whole lock pins all noncircular current inputs");
 for(const n of ["ordinary_archive_reader.py","original_zip_receiver.py","original_download_codec.py"])
  need(files[ns+"/"+n]===input.helpers[n].content,"whole unchanged archive/download helper "+n,identity(input.helpers[n].content));
 const l=generated.complete_gate_reader_derivation;
 need(l.complete_before.split(l.edit.before).length===2&&l.complete_after.split(l.edit.after).length===2,"one exact schema predicate occurrence");
 need(l.complete_before.replace(l.edit.before,l.edit.after)===l.complete_after,"whole gzip reader forward transform");
 need(l.complete_after.replace(l.edit.after,l.edit.before)===l.complete_before,"whole gzip reader global inverse");
 need(l.complete_after.slice(0,l.edit.offset)+l.edit.before+l.complete_after.slice(l.edit.offset+l.edit.after.length)===l.complete_before,"whole gzip reader coordinate inverse");
 need(l.complete_after===files[ns+"/archive_reader.py"],"derived complete gzip module is actual output");
 need(input.originals["gate-archive.py"].content.includes(l.edit.schema_after)&&!input.originals["gate-archive.py"].content.includes(l.edit.schema_before),"new archive schema belongs to complete pinned Bool original");
 const pydefs=s=>{const z=[...s.matchAll(/^(?:def |class )(\w*)[^\n]*/gm)];return Object.fromEntries(z.map((x,i)=>[x[1],s.slice(x.index,i+1<z.length?z[i+1].index:s.length)]));};
 const beforeDefs=pydefs(l.complete_before),afterDefs=pydefs(l.complete_after);
 need(equal(Object.keys(beforeDefs),Object.keys(afterDefs)),"all original gzip function names preserved");
 for(const n of Object.keys(beforeDefs))need(n==="rows_and_extent"||beforeDefs[n]===afterDefs[n],"unchanged gzip helper "+n);
 for(const [n,x]of Object.entries(e.originals)){
  need(equal(identity(x.content),{bytes:x.bytes,sha256:x.sha256}),"complete original source identity "+n);
  need(x.content===input.originals[n].content,"all original source bytes unmodified "+n);
 }
 need(e.originals["current_runtime_process.py"].content.includes("return receipt")&&e.originals["current_runtime_process.py"].content.includes("(directory / 'runner.json').write_text(json.dumps(receipt"),"original persisted runner and return receipt identical");
 need(!pydefs(e.originals["current_runtime_process.py"].content).execute.includes("cwd=")||pydefs(e.originals["current_runtime_process.py"].content).execute.includes("cwd=cwd"),"read original actual supervisor body");
 need(r.includes('intent["cwd"]')&&!r.includes('process["cwd"]'),"cwd bound to original intent, not nonexistent process field");
 need(r.includes('process == runner')&&r.includes('app["actual_process_receipts"]["reference"] == process'),"whole actual process equality across three original records");
 need(r.includes('process[channel + "_EOF"] is True')&&r.includes('process[channel + "_sha256"]')&&r.includes('process["timeout_seconds"] == 300'),"all original stream bytes, EOF and child time budget");
 need(r.includes('contract["private_root"] + "/bin/python3.12", "-B"'),"original lexical private Python reference invocation");
 const g=JSON.parse(input.originals["contract.json"].content);
 need(equal(c.original_local_source_pins,g.local_inputs)&&equal(c.original_stage_pins,g.original_stage_inputs),"complete21 local and17 stage source pin maps");
 need(equal(c.unchanged_original_native_limits,g.native_gate.original_limits),"all original native limits untouched");
 need(equal(c.original_reference_contract,g.reference),"entire original fixed Torch custody contract");
 need(c.source.sha256==="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"&&c.source.bytes===11275915,"only actual original Bool3435 image source");
 need(c.application_members.length===11&&new Set(c.application_members).size===11,"exact eleven complete selected app members");
 for(const p of ["application/report.json","application/reference/report.json","application/processes/reference/process.json","application/processes/reference/runner.json","application/processes/reference/runner.stdout","application/processes/reference/runner.stderr","application/processes/reference/reference-intent.json","application/cold-binding/binding.json"])
  need(c.application_members.includes(p),"whole original required failure file "+p);
 need(c.limits.maximum_manifest_bytes===67108864&&c.artifacts.application.known_zip_member_pins["manifest.json"].bytes===30013776&&c.artifacts.application.known_zip_member_pins["manifest.json"].bytes<=c.limits.maximum_manifest_bytes,"actual30MB manifest fits unchanged64MiB bound");
 need(c.artifacts.application.file_count===58216&&c.artifacts.application.file_bytes===3016434721&&c.artifacts.native.file_count===3175,"both exact original complete populations");
 need(c.artifacts.application.file_bytes<c.limits.maximum_tar_bytes&&c.limits.maximum_tar_bytes===8589934592,"actual full3GB payload fits original8GiB TAR limit");
 need(c.limits.maximum_selected_member_bytes===67108864&&c.limits.maximum_selected_total_bytes===201326592&&c.limits.maximum_selected_files===11,"original ordinary selected-output limits retained");
 const official={run:JSON.parse(input.official_snapshot.run),jobs:JSON.parse(input.official_snapshot.jobs),artifacts:JSON.parse(input.official_snapshot.artifacts)};
 function metadataAdmit(v){
   if(v.run.id!==c.run_id||v.run.run_attempt!==1||v.run.head_sha!==c.head||v.run.status!=="completed"||v.run.conclusion!=="failure")throw Error("run");
   if(v.jobs.total_count!==1||v.jobs.jobs[0].id!==c.job_id||v.jobs.jobs[0].run_attempt!==1||v.jobs.jobs[0].status!=="completed"||v.jobs.jobs[0].conclusion!=="failure")throw Error("job");
   if(v.artifacts.total_count!==2||v.artifacts.artifacts.length!==2)throw Error("archive census");
   for(const [role,spec]of Object.entries(c.artifacts)){
    const q=v.artifacts.artifacts.filter(x=>x.id===spec.id);
    if(q.length!==1||q[0].name!==spec.name||q[0].size_in_bytes!==spec.zip.bytes||q[0].digest!=="sha256:"+spec.zip.sha256||q[0].expired!==false)throw Error("artifact "+role);
   }
   return true;
 }
 need(metadataAdmit(official),"actual full terminal metadata admitted by independent source-data mirror");
 const refusals=[];
 for(const [name,fn]of [
  ["later attempt",v=>v.run.run_attempt=2],
  ["one missing artifact",v=>{v.artifacts.artifacts.pop();v.artifacts.total_count=1;}],
  ["changed actual ZIP",v=>v.artifacts.artifacts[0].digest="sha256:"+"0".repeat(64)]
 ]){
  const v=JSON.parse(JSON.stringify(official));fn(v);let err=null;try{metadataAdmit(v);}catch(x){err=String(x.message);}
  need(!!err,"independent real-shape metadata refusal: "+name);refusals.push({name,reason:err,Python_executed:false});
 }
 for(const role of ["application","native"]){
  const a=official.artifacts.artifacts.find(x=>x.id===c.artifacts[role].id);
  need(equal(c.artifacts[role].zip,{bytes:a.size_in_bytes,sha256:a.digest.slice(7)}),"whole official artifact pin "+role);
  need(c.artifacts[role].zip.bytes<c.limits.maximum_zip_member_bytes,"exact ZIP fits unchanged bound "+role);
 }
 need(r.indexOf('receive_application(P, R, Q, D')<r.indexOf('receive_native(P, R, Q, A'),"application diagnostic code precedes native archive adapter");
 const main=pydefs(r).main;
 need(main.indexOf("app, binding, diagnostic = receive_application")<main.indexOf("native = receive_native"),"actual main reads application and emits first diagnostic before build archive");
 need(pydefs(r).receive_application.includes("Q.application_complete_tar")&&pydefs(r).receive_application.includes('save(target / "complete-TAR-readback.json"')&&pydefs(r).receive_application.indexOf("Q.application_complete_tar")<pydefs(r).receive_application.indexOf("D.diagnose"),"diagnostic only after entire original TAR including unselected bytes and EOF");
 need(pydefs(r).receive_application.includes('process == runner')&&pydefs(r).receive_application.includes('absent = ["application/native/report.json"'),"no nonexistent native qualification guessed");
 need(pydefs(r).receive_native.includes("A.materialize_and_receive")&&pydefs(r).receive_native.includes('row["native"] == rows[image]["identity"]')&&pydefs(r).receive_native.includes('record["physical"] == rows[member]["physical"]'),"original image identities and full original physical records joined");
 need(pydefs(r).receive_native.includes('parse_json(cold_raw) == binding["complete_cold_admission"]')&&pydefs(r).receive_native.includes('parse_json(source_raw) == binding["complete_source_admission"]'),"whole original admissions joined without executing original cold reader");
 need(main.includes('before == after')&&main.includes('original_archives_fully_received=True'),"both final artifacts stable before success");
 need(main.includes('except BaseException as error:')&&main.includes("        raise\n")&&main.includes('save(output / "report.json", result)'),"failures retained and process failure not swallowed");
 need(!/\b(?:import torch|from torch|import subprocess|subprocess\.|runpy\.)/.test(r+"\n"+d),"no Torch/native/compiler execution imported by new adapters");
 need(d.includes('TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",')&&d.includes('"logical_bytes", "logical_bytes_hex", "storage_bytes_hex")'),"all14 original tensor fields present");
 need(pydefs(input.originals["qualify.py"].content).tensor_equal.includes("for key in TENSOR_FIELDS"),"fourteen-field origin is actual original qualifier");
 need(d.includes('predicate_order = ("shape", "strides", "storage_offset_elements", "storage_bytes_hex", "logical_bytes_hex")'),"first failure follows exact original capture predicate order");
 need(d.includes('first_original_failed_predicate=failed_predicates[0]')&&d.includes('actual=actual[name]'),"actual first difference derived from complete received fields");
 need(d.includes("complete_original_first_observation=observation")&&d.includes("complete_original_three_stage_constructor=constructor")&&d.includes("complete_original_partial_lifecycle=lifecycle"),"full partial observation retained with all constructor fields");
 need(d.includes("original_qualification_report_available=False")&&d.includes('qualification="HOLD"'),"original no-qualification and HOLD maintained");
 need(!d.includes("000001010001")&&!d.includes("0000020100ff"),"diagnostic does not hardcode predicted actual or expected raw bytes");
 need(d.includes('recipe["bool_input_logical_hex"]')&&d.includes('physical[offset]'),"expected literal and pure raw coordinate reconstruction have explicit separate origins");
 need(w.permissions.contents==="read"&&w.permissions.actions==="read"&&Object.keys(w.permissions).length===2,"only readonly workflow permissions");
 need(w.jobs.receive.steps.length===4&&w.jobs.receive["timeout-minutes"]===30,"one four-step bounded receipt job");
 const steps=w.jobs.receive.steps;
 need(steps[0].with["persist-credentials"]===false&&steps[0].with["sparse-checkout"]===ns+"\n"+wf,"only new receiver source checked out");
 need(steps[1].run.includes(generated.source_lock.sha256)&&steps[1].run.includes("--check-only"),"complete bootstrap and source admission before download");
 need(steps[2].run.includes(generated.source_lock.sha256)&&steps[2].env.GH_TOKEN==="${{ secrets.GITHUB_TOKEN }}","fixed receiver and least-privilege artifact token");
 need(steps[3].if==="always()"&&steps[3].with["include-hidden-files"]===true&&steps[3].with["if-no-files-found"]==="error","complete failed or successful evidence always uploaded");
 need(!JSON.stringify(w).includes("continue-on-error")&&!steps.some(x=>(x.run??"").includes("cold.py")||(x.run??"").includes("native.py")),"receipt never reruns build or native and never masks failure");
 const expectedMatch=steps[1].run.match(/expected=json\.loads\(("(?:\\.|[^"\\])*")\)/);
 need(!!expectedMatch,"whole workflow bootstrap map literal");
 const expected=JSON.parse(JSON.parse(expectedMatch[1]));
 for(const [p,pin]of Object.entries(expected))need(equal(pin,identity(files[p])),"whole workflow bootstrap source identity "+p);
 need(Object.keys(expected).length===11,"all eleven current source/lock bytes bootstrapped");
 const bootstrapNames=Object.keys(pydefs(r));need(bootstrapNames.length===17,"all17 complete new receiver definitions accounted");
 return {schema:"heptatorch.bool25.original-archives.source-review.v1",
  status:"PASS_COMPLETE_READONLY_SOURCE_AND_ACTUAL_METADATA_INTERFACES_ONLY",
  checks:checks.length,complete_checks:checks,complete_new_receiver:identity(r),complete_pure_diagnostic:identity(d),
  complete_generated_files:generated.source_members,three_targeted_real_shape_metadata_refusals:refusals,
  original_step_outcomes:c.original_complete_step_outcomes,original_artifacts:generated.original_artifacts,
  complete_gate_reader_derivation:generated.complete_gate_reader_derivation,
  original_archives_downloaded:false,original_partial_reference_observation_received:false,
  Python_receiver_executed:false,archived_code_executed:false,native_executed:false,Torch_executed:false,
  generic_archive_controls_reexecuted:false,original_failure_reclassified:false,qualification:"HOLD"};
}
