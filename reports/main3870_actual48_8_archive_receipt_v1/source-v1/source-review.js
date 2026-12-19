function reviewMain3870CompleteApplicationRelay(input,U){
 const checks=[],need=(ok,label,detail=null)=>{checks.push({label,pass:!!ok,detail});if(!ok)throw Error("main3870 receipt source review: "+label);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pinEq=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const stable=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(stable):Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const P=input.complete_production,NS=P.namespace,WP=P.workflow,f=P.files,local=n=>f[NS+"/"+n];
 const gen=new Function("return ("+input.complete_generator+");")();
 need(same(gen(input.complete_generator_input,U),P),"entire generated production and workflow equality");
 need(Object.keys(f).length===27&&P.complete_roster.length===27,"complete27 production population");
 for(const r of P.complete_roster)need(pinEq(U.identity(f[r.path]),r),"whole production file "+r.path);
 const c=JSON.parse(local("source-contract.json")),lock=JSON.parse(local("source-lock.json"));
 const run=JSON.parse(local("original-run.json")),jobs=JSON.parse(local("original-jobs.json")),arts=JSON.parse(local("original-artifacts.json"));
 need(c.run_id===50485801261&&c.job_id===155777459816&&c.run_attempt===1&&c.run_head==="c6da90ef5a264c324a63b80be136e3e5e0e9a58c","fixed original execution");
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.status==="completed"&&run.conclusion==="success"&&run.run_attempt===1,"complete actual original run");
 need(run.repository.full_name===c.repository&&run.repository.id===c.repository_id&&run.workflow_id===c.workflow_id&&run.path===c.original_workflow,"complete original repository/workflow");
 need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===c.job_id&&jobs.jobs[0].run_id===c.run_id&&jobs.jobs[0].head_sha===c.run_head&&jobs.jobs[0].run_attempt===1,"complete actual original jobs");
 need(jobs.jobs[0].status==="completed"&&jobs.jobs[0].conclusion==="success"&&same(jobs.jobs[0].steps,c.complete_original_steps),"all original steps/outcomes/timestamps retained");
 need(arts.total_count===1&&arts.artifacts.length===1&&same(arts.artifacts[0],c.complete_fixed_artifact),"complete original finalized artifact record");
 need(c.artifact_id===17311350463&&c.zip.bytes===127450064&&c.zip.sha256==="d471b7e14845fd77a30c247f917c88c62f5d75c032c23d584ebc897e120114f0","exact complete original ZIP");
 need(c.complete_fixed_artifact.id===c.artifact_id&&c.complete_fixed_artifact.size_in_bytes===c.zip.bytes&&c.complete_fixed_artifact.digest==="sha256:"+c.zip.sha256&&!c.complete_fixed_artifact.expired,"actual original artifact identity");
 need(c.gzip.bytes===128924447&&c.gzip.sha256==="0d514b76fe294c208e6137f1f6823f2256d3755a6a3767f661d7e5fe2a79b1d4","exact complete original gzip");
 need(same(c.zip_members,["complete-evidence.tar.gz","complete-archive.json","complete-export-plan.json","export-result.json"]),"all four exact original ZIP members");
 need(c.complete_original_file_count===4385&&c.original_export_plan.bytes===95501&&c.original_export_result.complete_files===79&&c.original_export_result.streams===90,"original4385 files and79 inline files distinguished");
 const gate=JSON.parse(local("original_gate_contract.json")),app=JSON.parse(local("original_application_contract.json"));
 need(pinEq(gate.candidate,c.source)&&pinEq(app.source,c.source)&&c.source.bytes===12638503&&c.source.sha256==="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d","fixed whole original3870 source");
 need(pinEq(gate.Owner_source,c.Owner_source)&&pinEq(app.Owner_source,c.Owner_source)&&c.Owner_source.bytes===26483,"exact whole original Owner");
 need(gate.native_execution_enabled===true&&app.execution_enabled===true&&pinEq(app.native_producer.contract,U.identity(local("original_gate_contract.json"))),"full original application/gate link");
 need(Object.keys(gate.base_inputs).length===215&&Object.keys(gate.local_inputs).length===15&&Object.keys(gate.repository_inputs).length===171,"complete215+15+171 original input contract");
 for(const [n,r] of [["original_archive.py","archive.py"],["original_archive_common.py","common.py"]])need(pinEq(U.identity(local(n)),gate.local_inputs[r]),"entire original gate donor "+r);
 for(const [n,r] of [["original_application_controller.py","controller.py"],["original_run_native.py","run_native.py"],["original_case_observer.py","public48/native.py"],["original_case_observer.py","wide8/native.py"],["original_public48_compare.py","public48/compare_component.py"],["original_wide8_compare.py","wide8/compare_component.py"],["original_reference.py","reference.py"]])need(pinEq(U.identity(local(n)),app.local_inputs[r]),"entire original application donor "+r);
 for(const side of ["a","b"]){const raw=input.complete_original_builds[side],b=JSON.parse(raw);
  need(pinEq(U.identity(raw),c.complete_original_build_report_identities[side]),"complete actual original "+side+" build bytes");
  need(b.native_bytes===c.original_native_images_from_complete_build_reports.bytes&&b.native_sha256===c.original_native_images_from_complete_build_reports.sha256&&b.source_sha256===c.source.sha256,"actual complete "+side+" image identity");
  need(b.functions===3870&&b.units_planned===63&&b.processes.length===64&&b.status==="PASS_NATIVE_BUILD_ONLY","original "+side+" build scope");
 }

 need(app.profiles.public48.case_count===48&&app.profiles.wide8.case_count===8&&app.expected_populations.independent_native_case_processes===112,"all original48+8 dual-image cases");
 need(app.public_fields.length===12&&app.archived_reference_fields.length===14&&app.expected_populations.both_images.frames===87576&&app.expected_populations.both_images.fields===260736,"original12/14 fields and populations unchanged");
 const oldLimits=JSON.parse(input.complete_parent_source_contract).limits;
 for(const [k,v] of Object.entries(oldLimits))need(c.limits[k]===v,"unchanged original receipt bound "+k);
 need(c.limits.maximum_all_window_original_bytes===192*1048576&&c.limits.maximum_windows===16&&c.actual_transport_windows===null,"explicit cumulative limits, no fabricated actual count");
 const base="applications/wide48-8",context=["report.json","outer-context.json","source-admission/report.json","historical-reference/report.json","image-admission/report.json","historical-reference/complete-originals/inputs/fixed48-reference.json","historical-reference/complete-originals/inputs/fixed65-wide8-reference.json"].map(p=>base+"/"+p);
 const labels=["source","reference-restoration","image-admission"],groups=[],leaves=["report.json","transport.json","stderr.bin","stdout-after-eof.bin","requests.frames.bin","responses.frames.bin","frames.json"];let caseCount=0;
 for(const side of ["a","b"])for(const [profile,n]of [["public48",48],["wide8",8]]){
  const prefix=base+"/"+side+"/"+profile;
  for(const leaf of ["result.json","observed/report.json","observed/native/report.json","qualification/report.json"])context.push(prefix+"/"+leaf);
  labels.push(side+"/"+profile+"/native",side+"/"+profile+"/pure");
  for(let first=0;first<n;first+=16){
   const ordinals=Array.from({length:Math.min(16,n-first)},(_,i)=>first+i);
   groups.push({index:groups.length+1,role:"complete_original_case_wire_files",side,profile,case_ordinals:ordinals,required:ordinals.flatMap(i=>leaves.map(leaf=>prefix+"/observed/native/"+String(i).padStart(2,"0")+"/"+leaf)).sort()});caseCount+=ordinals.length;
  }
 }
 for(const label of labels)for(const leaf of ["runner.json","runner.stdout","runner.stderr"])context.push(base+"/processes/"+label+"/"+leaf);
 const allgroups=[{index:0,role:"complete_application_context_and_full_references",required:context.sort(),case_ordinals:[]},...groups],paths=allgroups.flatMap(g=>g.required);
 need(same(stable(allgroups),stable(c.logical_selection_groups)),"all840 exact selected paths independently derived");
 need(paths.length===840&&new Set(paths).size===840&&context.length===56&&caseCount===112&&groups.reduce((a,g)=>a+g.required.length,0)===784,"full112 times7 and56 context originals once");
 for(const g of allgroups)need(g.required.length>0&&g.required.length<=128&&g.required.every(p=>p.startsWith(base+"/")&&!p.includes("..")),"exact bounded logical group "+g.index);
 for(const leaf of leaves)need(local("original_public48_compare.py").includes("'"+leaf+"'")&&local("original_wide8_compare.py").includes("'"+leaf+"'"),"both original comparators consume complete "+leaf);
 for(const n of ["original_zip_receiver.py","original_download_codec.py"])need(local(n)===input.complete_parent_reader_donors[n],"complete unchanged audited donor "+n);
 const ledger=JSON.parse(local("archive-derivation.json"));let raw=ledger.complete_original_source;
 need(pinEq(U.identity(raw),ledger.input)&&ledger.edits.length===2,"complete original archive reader and two schema edits");
 for(const e of ledger.edits){
  need(pinEq(U.identity(raw),e.input)&&raw.split(e.before).length-1===e.count,"whole archive edit input");
  const after=raw.split(e.before).join(e.after);need(pinEq(U.identity(after),e.output)&&after.split(e.after).join(e.before)===raw,"archive full forward/reverse");
  let inverse=after;for(const p of [...e.positions].reverse()){
   need(inverse.slice(p.after_byte_offset,p.after_byte_offset+e.after.length)===e.after,"archive exact source coordinate");
   inverse=inverse.slice(0,p.after_byte_offset)+e.before+inverse.slice(p.after_byte_offset+e.after.length);
  }need(inverse===raw,"archive complete coordinate reverse");raw=after;
 }
 need(raw===local("archive_reader.py")&&ledger.only_schema_literals_changed===true,"original gzip/TAR/EOF/header/mode/bounds all retained");
 const R=local("receive.py"),S=local("selection.py"),T=local("transport.py"),F=local("finalize.py");
 const receiverTokens=['sys.flags.isolated','sys.flags.no_site','sys.flags.dont_write_bytecode','set(path.name for path in HERE.iterdir())','S.exact_windows() == c["logical_selection_groups"]','P.whole_zip(raw, contract["zip_members"]','A.materialize_and_receive(P, archive','before == after and before_observed == after_observed','complete_original_build_report_identities','UNKNOWN_ORIGINAL_REPORT_RELATIONSHIPS','complete_actual_counts=None','write_new(output / "failure.txt"','not (output / "metadata-index.json").exists()'];
 for(const t of receiverTokens)need(R.includes(t),"complete receiver boundary "+t);
 need(R.indexOf('P.save(output / "selection-diagnostic.json"')<R.indexOf("selection = S.bind_manifest"),"complete actual manifest diagnostic precedes selected limit refusal");
 need(R.includes('row["identity"] == f["complete_identity"]')&&R.includes('row["physical"] == f["complete_original_physical"]'),"prior79 whole identities and original physical records bound");
 need(R.includes("metadata_substituted_for_inner_reports=False")&&R.includes("application_qualification_recomputed=False"),"transport/source scope not expanded to qualification");
 const transportDoc='"""Lossless bounded binary report transport. No subprocess, native application or archived program."""\n';
 need(T.startsWith(transportDoc),"exact original transport documentation is not executable code");
 need(!/\b(subprocess|Popen|os\.system|eval)\b/.test(R+S+T.slice(transportDoc.length)+F)&&!R.includes(".controls("),"no process/archived-code/generic control execution introduced");

 for(const t of ['if not raw:','yield 0, 0, b""','hashlib.sha256()','digest.hexdigest() == original["identity"]["sha256"]','not fits(R, contract, candidate_doc)','require(fits(R, contract, window_document','maximum_windows','maximum_selected_file_count','maximum_selected_original_bytes','maximum_member_bytes','maximum_part_bytes','maximum_original_stream_bytes','maximum_total_export_bytes','maximum_all_window_original_bytes','maximum_encoded_characters'])need(T.includes(t),"binary transport boundary "+t);
 need(T.includes('list(range(840))')&&T.includes('complete_selected_original_file_count=840'),"complete actual840 transport assignment");
 need(T.includes('before["GITHUB_JOB"] == "prepare" and context["GITHUB_JOB"] == "window"')&&T.includes('if k != "GITHUB_JOB"'),"same current execution with distinct job roles");
 need(T.includes("prior == rebuilt")&&T.includes("index_rendered")&&T.indexOf("# Validate every stream in full before printing")<T.indexOf('print(line.decode("ascii")'),"whole index/file streams regenerated before printing");
 need(T.includes('save_new(P, output / "complete-original-window.json", document_raw)')&&T.includes('output / "emitted-streams"'),"whole window and all emitted JSONL retained");
 need(T.includes('at == len(raw)')&&T.includes('len(f["parts"]) == 1')&&T.includes('raw.endswith(b"\\n")'),"empty/nonempty ranges and complete file EOF");
 need(F.includes('complete_official_artifact=None')&&F.includes('outcome == "success"')&&F.includes('official["workflow_run"]["head_sha"] == current["GITHUB_SHA"]'),"actual complete finalized artifacts bound");
 need(F.includes('receive_step_outcome=os.environ.get("RECEIPT_OUTCOME")')&&F.includes("raise\n    finally:"),"finalization retains actual receive failure");
 need(Object.keys(lock.files).length===25&&Object.keys(f).filter(p=>p.startsWith(NS+"/")).length===26,"all source files and separate source lock");
 for(const [n,p]of Object.entries(lock.files))need(pinEq(U.identity(local(n)),p),"complete source-lock input "+n);
 const wf=JSON.parse(f[WP]),gh=x=>"$"+"{{ "+x+" }}";
 need(Object.keys(wf.jobs).join(",")==="prepare,window","one prepare and one actual window matrix");
 need(same(wf.permissions,input.complete_generator_input.complete_parent_workflow.permissions),"original readonly permissions retained");
 need(wf.jobs.prepare.steps.length===6&&wf.jobs.window.steps.length===6,"exact six plus six source steps");
 need(wf.jobs.window.needs==="prepare"&&wf.jobs.window.if===gh("needs.prepare.result == 'success'")&&wf.jobs.window.strategy["fail-fast"]===false,"successful complete prepare admits independent windows");
 need(wf.jobs.window.strategy.matrix.window===gh("fromJSON(needs.prepare.outputs.windows)")&&wf.jobs.window.strategy["max-parallel"]===2,"matrix derived from actual bounded complete plan");

 for(const [role,job]of Object.entries(wf.jobs)){
  need(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===30&&!job.env&&!job["continue-on-error"],"unchanged job resource/failure scope "+role);
  need(job.steps[0].with.ref===gh("github.sha")&&job.steps[0].with["persist-credentials"]===false,"exact source checkout "+role);
  const m=job.steps[1].run.match(/pins=(\{[\s\S]*?\n\})\nroot=/);need(!!m,"complete source pin dictionary "+role);
  const declared=JSON.parse(m[1]);need(Object.keys(declared).length===26,"all26 complete workflow source pins "+role);
  for(const [p,pin]of Object.entries(declared))need(pinEq(U.identity(f[p]),pin),"workflow complete file "+role+" "+p);
  for(const s of job.steps){
   need(!s["continue-on-error"],"original failure retained "+role+"/"+s.name);
   if(s.run)need(s.run.includes("python3.12 -I -S -B"),"actual isolated CLI "+role+"/"+s.name);
   if(s.uses&&s.uses.startsWith("actions/upload-artifact@"))need(s.if==="always()"&&s.with["include-hidden-files"]===true&&s.with["if-no-files-found"]==="error","whole always artifact "+role+"/"+s.id);
  }
 }
 const download=wf.jobs.window.steps[2];
 need(download.uses==="actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093"&&download.with["artifact-ids"]===gh("needs.prepare.outputs.handoff_id")&&download.with["merge-multiple"]===true&&!download.with.name,"exact current handoff ID and correct destination");
 need(wf.jobs.prepare.outputs.plan_sha256===gh("steps.prepare_bytes.outputs.plan_sha256")&&wf.jobs.prepare.outputs.handoff_id===gh("steps.finalized.outputs.handoff_id"),"actual plan and finalized artifact outputs");
 need(wf.jobs.window.steps[3].env.PLAN_SHA256===gh("needs.prepare.outputs.plan_sha256")&&wf.jobs.window.steps[3].run.includes('--plan-bytes "$PLAN_BYTES"'),"each window externally pinned to complete plan bytes");
 for(const role of ["prepare","window"])need(wf.jobs[role].steps.at(-1).if==="always()"&&wf.jobs[role].steps.at(-1).env.RECEIPT_OUTCOME.includes(role==="prepare"?"prepare_bytes":"window_bytes"),"finalizer records originating outcome "+role);
 for(const delta of input.complete_authoring_edits){
  let prior=delta.complete_before;need(pinEq(U.identity(prior),delta.input),"whole authoring delta input");
  for(const e of delta.edits){
   need(pinEq(U.identity(prior),e.input)&&prior.split(e.before).length-1===e.count,"whole source edit input");
   const after=prior.split(e.before).join(e.after);
   need(pinEq(U.identity(after),e.output)&&after.split(e.after).join(e.before)===prior,"whole source edit forward/reverse");
   let inverse=after;for(const p of [...e.positions].reverse()){need(inverse.slice(p.after_byte_offset,p.after_byte_offset+e.after.length)===e.after,"source edit exact coordinate");inverse=inverse.slice(0,p.after_byte_offset)+e.before+inverse.slice(p.after_byte_offset+e.after.length);}
   need(inverse===prior,"whole source coordinate inverse");prior=after;
  }need(prior===delta.complete_after&&pinEq(U.identity(prior),delta.output),"complete final edited source");
 }
 return {schema:"heptatorch.main3870.complete-original-application-relay-source-review.v1",status:"PASS_COMPLETE_SOURCE_AND_WORKFLOW_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_production_roster:P.complete_roster,
 exact_original_run:c.run_id,exact_original_artifact:c.artifact_id,exact_original_ZIP:c.zip,
 complete_selected_paths:paths,complete_selected_file_count:840,complete_case_file_count:784,complete_case_count:112,
 logical_groups:9,actual_transport_window_count:null,actual_selected_bytes:null,complete_limits:c.limits,
 original_reader_bodies_unchanged:true,only_TAR_schema_edits:true,Python_executed:false,original_archive_received:false,
 original_generic_controls_reexecuted:false,original_comparator_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,
 actual_application_qualification:"PENDING_COMPLETE_ORIGINAL_RECEIPT_AND_INDEPENDENT_SEMANTICS",qualification:"SOURCE_ONLY"};
}
