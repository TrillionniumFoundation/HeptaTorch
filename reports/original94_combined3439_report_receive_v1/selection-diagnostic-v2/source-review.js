function reviewOriginal94SelectionDiagnostic(input,baselineRaw,built,official,U){
 "use strict";
 const I=typeof U==="function"?U:U.identity,checks=[],NS="tools/original94_combined3439_report_receive_v1/";
 const canonical=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true});};
 need(same(I(baselineRaw),{bytes:input.baseline_ready.bytes,sha256:input.baseline_ready.sha256}),"whole prior final source package identity");
 const base=JSON.parse(baselineRaw),old=base.complete_files,F={...old,...built.complete_files},driver=F[NS+"receive.py"];
 function definitions(raw){
  const rows=[...raw.matchAll(/^def ([a-zA-Z_]\w*)\(/gm)],out={};
  rows.forEach((m,i)=>{let end=i+1<rows.length?rows[i+1].index:raw.length;
   if(i===rows.length-1){const guard=raw.indexOf('\nif __name__==',m.index);if(guard>=0)end=guard+1;}
   need(!(m[1]in out),"unique complete function "+m[1]);out[m[1]]=raw.slice(m.index,end);});return out;
 }
 const a=definitions(old[NS+"receive.py"]),b=definitions(driver);
 need(same(Object.keys(b).filter(n=>n!=="selection_diagnostic"),Object.keys(a)),"all sixteen original function declarations and original order preserved");
 need(Object.keys(b).length===Object.keys(a).length+1,"one new diagnostic helper only");
 for(const name of Object.keys(a))if(!["select","archive","main"].includes(name))
  need(a[name]===b[name],"complete original function unchanged "+name);
 need(b.selection_diagnostic===input.complete_diagnostic_function,"new helper equals complete explicitly reviewed literal");
 let reverse=driver;
 for(const row of [...built.complete_driver_edits].reverse()){
  need(same(I(reverse),row.current),"full driver reverse stage "+row.label);
  need(reverse.slice(row.at,row.at+row.after.length)===row.after,"complete coordinate reverse context "+row.label);
  const prior=reverse.slice(0,row.at)+row.before+reverse.slice(row.at+row.after.length);
  need(reverse.split(row.after).length===2&&reverse.replace(row.after,row.before)===prior,"independent unique global reverse "+row.label);
  need(same(I(prior),row.original),"full original stage identity "+row.label);reverse=prior;
 }
 need(reverse===old[NS+"receive.py"],"whole original receiver restored independently");
 const originalGate='    need(len(selected)<=limits["maximum_selected_file_count"]\n'+
  '         and all(table[n]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for n in selected)\n'+
  '         and sum(table[n]["identity"]["bytes"] for n in selected)<=limits["maximum_selected_original_bytes"],\n'+
  '         "fixed whole selected report population and byte bounds; never truncate fields")\n';
 need(a.select.includes(originalGate)&&b.select.includes(originalGate),"complete original combined three-limit predicate and error text byte unchanged");
 const inserted='    bounds=dict(selected_file_count=len(selected)<=limits["maximum_selected_file_count"],\n'+
  '        original_member_bytes=all(table[name]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for name in selected),\n'+
  '        selected_original_bytes=sum(table[name]["identity"]["bytes"] for name in selected)<=limits["maximum_selected_original_bytes"])\n'+
  '    if not all(bounds.values()):\n'+
  '        selection_diagnostic(D,contract,table,selected,historical,output,bounds)\n';
 need(b.select.split(inserted).length===2,"one explicit complete diagnostic decision block");
 need(b.select.replace("def select(contract, rows, D, output):","def select(contract, rows):").replace(inserted,"")===a.select,
  "entire selection algorithm, historical matching and return exactly original after diagnostic removal");
 for(const key of ["selected_file_count","original_member_bytes","selected_original_bytes"])
  need(inserted.includes(key+"="),"distinct actual bound recorded "+key);
 need(b.select.indexOf("selection_diagnostic(")<b.select.indexOf(originalGate),"actual diagnostic only precedes original failure");
 need(b.select.slice(b.select.indexOf(originalGate))===a.select.slice(a.select.indexOf(originalGate)),"original refusal and successful return unchanged");
 const newArchive=b.archive;
 const restoreArchive=newArchive
  .replace("def archive(Z,A,D,contract,zip_path,cache,output):","def archive(Z,A,contract,zip_path,cache,output):")
  .replace('    write(output/"complete-original-archive.json",manifest_raw)\n    selected,historical=select(contract,rows,D,output)\n','    selected,historical=select(contract,rows)\n')
  .replace('    dump(output/"complete-TAR-readback.json",tar)\n','    write(output/"complete-original-archive.json",manifest_raw)\n    dump(output/"complete-TAR-readback.json",tar)\n');
 need(restoreArchive===a.archive,"archive complete body exactly restored by single manifest relocation and internal codec arguments");
 need(newArchive.indexOf('write(output/"complete-original-archive.json",manifest_raw)')>newArchive.indexOf("every full original94 report independently pinned"),"full original pin validations precede early manifest save");
 need(newArchive.indexOf('write(output/"complete-original-archive.json",manifest_raw)')<newArchive.indexOf("select(contract,rows,D,output)"),"whole original manifest persisted before all selected bounds");
 need(newArchive.indexOf("select(contract,rows,D,output)")<newArchive.indexOf("A.materialize_and_receive"),"original selected bounds still dominate gzip/TAR consumption");
 need(newArchive.split('write(output/"complete-original-archive.json",manifest_raw)').length===2,"manifest has one fresh write on every path");
 need(b.main.replace("archive(Z,A,D,contract,zip_path,cache,output)","archive(Z,A,contract,zip_path,cache,output)")===a.main,"main complete body has one internal codec argument change only");
 need(driver.slice(driver.lastIndexOf('\nif __name__=='))===old[NS+"receive.py"].slice(old[NS+"receive.py"].lastIndexOf('\nif __name__==')),"unchanged public CLI entry guard");
 const contracts=JSON.parse(old[NS+"source-contract.json"]),lock=JSON.parse(F[NS+"source-lock.json"]),oldLock=JSON.parse(old[NS+"source-lock.json"]);
 need(F[NS+"source-contract.json"]===old[NS+"source-contract.json"],"entire original contract byte preserved");
 const expectedLimits={maximum_outer_member_bytes:536870912,maximum_manifest_bytes:16777216,
  maximum_original_member_bytes:16777216,maximum_selected_original_bytes:67108864,
  maximum_selected_file_count:512,maximum_total_export_bytes:100663296,
  maximum_complete_TAR_proof_bytes:67108864,maximum_encoded_characters:16777216,
  maximum_complete_log_bytes:33554432,maximum_part_bytes:900000,maximum_original_stream_bytes:1048576,
  chunk_characters:16384,maximum_tar_bytes:8589934592};
 need(same(contracts.limits,expectedLimits),"all thirteen fixed original limits independently specified");
 for(const [key,value]of Object.entries(expectedLimits))need(contracts.limits[key]===value,"old numerical limit "+key);
 need(contracts.required_original_members.length===18&&Object.keys(contracts.original_report_pins).length===4,"all required original reports retained");
 need(Object.keys(contracts.original_native_input_pins).length===327,"all original native source pins retained");
 for(const [path,pin]of Object.entries(oldLock.files)){
  if(![NS+"receive.py",NS+"source-construction.json",NS+"README.md"].includes(path))
   need(same(pin,lock.files[path]),"unchanged original source-lock row "+path);
 }
 for(const [path,text]of Object.entries(old)){
  if(!(path in built.complete_files))need(F[path]===text,"complete unchanged dependent source "+path);
 }
 for(const path of Object.keys(built.complete_files))if(path!==NS+"source-lock.json"&&path.endsWith(".yml")===false)
  need(same(lock.files[path],I(F[path])),"complete changed lock target "+path);
 const construct=JSON.parse(F[NS+"source-construction.json"]),prior=JSON.parse(old[NS+"source-construction.json"]);
 need(construct.complete_header+construct.complete_copied_functions.join("")+construct.complete_new_literal===driver,"existing runtime construction check will consume entire new driver");
 for(const key of Object.keys(prior))if(!["complete_new_literal","authoring_events"].includes(key))
  need(same(construct[key],prior[key]),"original whole source derivation field unchanged "+key);
 need(same(construct.complete_selection_diagnostic_derivation.edits,built.complete_driver_edits),"complete new derivation source coordinates");
 need(construct.complete_selection_diagnostic_derivation.complete_original===old[NS+"receive.py"],"complete old driver remains in reversible source construction");
 need(construct.complete_selection_diagnostic_derivation.complete_current===driver,"complete new driver remains in reversible source construction");
 const h=b.selection_diagnostic;
 for(const literal of [
  'zipped=parse(stable(output/"complete-ZIP-readback.json")[0])',
  'manifest_pin=zipped["complete_members"]["complete-archive.json"]["identity"]',
  'chosen=[dict(path=name,identity=table[name]["identity"]) for name in sorted(selected)]',
  'complete_historical_report_matches=historical',
  'oversized_members=[row for row in chosen',
  'if row["identity"]["bytes"]>contract["limits"]["maximum_original_member_bytes"]]',
  'original_selection_unchanged=True,original_inventory_bound_by_fixed_ZIP=True',
  'original_inventory_identity_previously_known=False,complete_TAR_received=False',
  'original_report_bodies_received=False,official_after_received=False',
  'plan_pin=dump(output/"complete-selection-diagnostic.json",plan)',
  'expected={"complete-original-archive.json":manifest_pin,',
  '"complete-selection-diagnostic.json":plan_pin}',
  'raw,physical=stable(output/name,pin0)',
  'len(raw)<=limits["maximum_manifest_bytes"]',
  'len(raw)<=limits["maximum_original_member_bytes"]',
  'len(value)<=limits["maximum_original_stream_bytes"]',
  'len(chunk["encoded"])<=limits["chunk_characters"]',
  'len(inventory_raw)<=limits["maximum_part_bytes"]',
  'total+len(inventory_raw)<=limits["maximum_total_export_bytes"]',
  'encoded<=limits["maximum_encoded_characters"]',
  'original94-selection-diagnostic/',
  'original94-complete-selection-diagnostic-byte-part',
  'part["start"]==cursor and identity(value)==part["identity"]',
  'chunks[0]["compressed_identity"]==part["compressed_identity"]',
  'sum(len(chunk["encoded"]) for chunk in chunks)==part["encoded_characters"]',
  'cursor==len(raw) and stable(output/record["path"],record["identity"])==(raw,physical)',
  'need(emitted==encoded,"complete original diagnostic encoded extent")'
 ])need(h.includes(literal),"complete diagnostic interface/source clause "+literal);
 need(h.indexOf('dump(output/"complete-selection-diagnostic.json",plan)')<h.indexOf('need(len(raw)<=limits["maximum_manifest_bytes"]'),"full selected identities persisted even if diagnostic per-file bound rejects");
 need(h.indexOf('dump(output/"complete-selection-diagnostic-export.json",inventory)')<h.indexOf('encoded<=limits["maximum_encoded_characters"]'),"full diagnostic inventory persisted before encoded rejection");
 need(h.indexOf('"ORIGINAL94_SELECTION_BOUND_FAILURE_DIAGNOSTIC"')<h.indexOf("for name,pin0 in expected.items()"),"actual failed bound summary emitted before metadata export admission");
 need(h.indexOf('encoded<=limits["maximum_encoded_characters"]')<h.indexOf("for record in files:"),"entire payload plan bounded before any emitted chunk");
 need(!h.includes("materialize_and_receive(")&&!h.includes("download(")&&!h.includes("cross_bind_reports(")&&!h.includes("compile("),"diagnostic does not decode TAR, fetch more artifacts or execute original code");
 need(a.export===b.export,"original complete success export, 12-field codec and all final bounds unchanged");
 const expectedCodec=old[NS+"original_download.py"];
 need(expectedCodec===F[NS+"original_download.py"],"entire original download and codec implementation unchanged");
 need(expectedCodec.includes('def binary_chunks(member, raw, role):')&&expectedCodec.includes("decoder.unused_data")&&expectedCodec.includes("decoder.unconsumed_tail")&&expectedCodec.includes("restored != raw"),"original whole zlib EOF/byte-roundtrip codec used");
 const w0=JSON.parse(old[".github/workflows/hia-original94-combined3439-report-receive.yml"]),w=JSON.parse(F[".github/workflows/hia-original94-combined3439-report-receive.yml"]);
 need(w.jobs.receive.steps.length===w0.jobs.receive.steps.length&&w.jobs.receive.steps.length===5,"same original five workflow steps");
 for(const key of Object.keys(w0))if(key!=="jobs")need(same(w[key],w0[key]),"unchanged workflow root "+key);
 for(const key of Object.keys(w0.jobs.receive))if(key!=="steps")need(same(w.jobs.receive[key],w0.jobs.receive[key]),"unchanged receiving job "+key);
 for(let i=0;i<5;i++){
  if(![1,2].includes(i))need(same(w.jobs.receive.steps[i],w0.jobs.receive.steps[i]),"unchanged complete workflow step "+i);
  else for(const key of Object.keys(w0.jobs.receive.steps[i]))if(key!=="run")need(same(w.jobs.receive.steps[i][key],w0.jobs.receive.steps[i][key]),"unchanged complete workflow step field "+i+"/"+key);
 }
 const updatedPin=I(driver),updatedLock=I(F[NS+"source-lock.json"]);
 need(w.jobs.receive.steps[1].run.includes(JSON.stringify(updatedPin))&&w.jobs.receive.steps[1].run.includes(JSON.stringify(updatedLock)),"actual complete workflow entry and lock pins");
 need(w.jobs.receive.steps[2].run===w0.jobs.receive.steps[2].run.replace(I(old[NS+"source-lock.json"]).sha256,updatedLock.sha256),"actual receiver CLI changes only source-lock SHA");
 need(w.jobs.receive.steps[3].if==="always()"&&w.jobs.receive.steps[3].with.path===w0.jobs.receive.steps[3].with.path,"complete diagnostic output is covered by unchanged always artifact");
 const actual={};
 for(const role of ["run","jobs","artifacts","log"]){
  need(typeof official[role].raw==="string","complete official raw "+role);
  need(same(I(official[role].raw),official[role].identity),"whole official raw identity "+role);
  if(role!=="log")actual[role]=JSON.parse(official[role].raw);
 }
 need(actual.run.id===50455017356&&actual.run.head_sha==="371927ddc087607649bb09b82e45808f26ecfa7f"&&actual.run.workflow_id===460110970&&actual.run.run_attempt===1,"exact receiving run/head/workflow/attempt");
 need(actual.run.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&actual.run.path===".github/workflows/hia-original94-combined3439-report-receive.yml"&&actual.run.event==="push","exact actual receiving repository and workflow");
 need(actual.run.status==="completed"&&actual.run.conclusion==="failure","actual failure remains failure");
 need(actual.jobs.total_count===1&&actual.jobs.jobs.length===1,"complete actual single-job page");
 const job=actual.jobs.jobs[0];
 need(job.id===155681521522&&job.run_id===actual.run.id&&job.head_sha===actual.run.head_sha&&job.run_attempt===1,"exact original receiving job binding");
 need(job.status==="completed"&&job.conclusion==="failure","actual job remains failure");
 need(same(job.steps.map(s=>[s.number,s.conclusion]),[[1,"success"],[2,"success"],[3,"success"],[4,"failure"],[5,"success"],[6,"success"],[12,"success"],[13,"success"]]),"all official step ordinals and outcomes retained");
 need(actual.artifacts.total_count===1&&actual.artifacts.artifacts.length===1,"complete actual artifact list");
 const artifact=actual.artifacts.artifacts[0];
 need(artifact.id===17296723610&&artifact.size_in_bytes===10091&&artifact.digest==="sha256:85d28b4d9f606623a477a169abe6f5f95a1ec678f013ba23ce14682b2bd902c1"&&artifact.expired===false,"exact attempted-output artifact identity");
 need(artifact.workflow_run.id===actual.run.id&&artifact.workflow_run.head_sha===actual.run.head_sha,"attempted-output artifact bound to failing receiver");
 const log=official.log.raw,lines=log.split("\n"),resultRows=[];
 for(let i=0;i<lines.length;i++){
  const line=lines[i],start=line.indexOf("{");if(start<0)continue;
  let value;try{value=JSON.parse(line.slice(start));}catch(_){continue;}
  if(value?.status==="FAIL_COMPLETE_ORIGINAL94_REPORT_RECEIPT")resultRows.push({line:i+1,value,raw:line.slice(start)+"\n"});
 }
 need(resultRows.length===1&&resultRows[0].line===178,"one complete actual first failure result at original log line");
 const failure=resultRows[0].value;
 need(failure.failure.type==="ValueError"&&failure.failure.message==="fixed Original94 report receipt: fixed whole selected report population and byte bounds; never truncate fields","exact original selection refusal type and message");
 for(const fragment of ['line 560, in main','line 423, in archive','line 267, in select','line 22, in need'])
  need(failure.failure.traceback.includes(fragment),"complete original actual traceback source position "+fragment);
 need(old[NS+"receive.py"].split("\n")[266]==='    need(len(selected)<=limits["maximum_selected_file_count"]',"fixed source actual line267 equals rejected predicate");
 need(failure.qualification==="HOLD"&&failure.native_executed===false&&failure.Torch_executed===false&&failure.compiler_executed===false&&failure.archived_code_executed===false,"actual receiver execution and qualification boundaries remain explicit");
 need(failure.original_failures_reclassified===false&&failure.original_qualification_recomputed===false,"no original result reclassification");
 need(log.includes("PASS_FIXED_RECEIVER_ENTRY_AND_COMPLETE_LOCK"),"actual whole receiving entry and source lock verified in job");
 need(!log.includes('"status":"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"'),"actual failed attempt did not emit original report byte chunks");
 const inference={basis:"Complete fixed source and actual traceback; this is a control-flow inference, not a recovered source/ZIP report body.",
  first_rejected_predicate:"combined selected count/member bytes/selected total bytes",
  which_bound_failed:null,actual_selected_file_count:null,actual_selected_total_bytes:null,actual_selected_largest_member_bytes:null,
  source_admission_returned:true,official_before_returned:true,ZIP_and_manifest_validations_returned:true,
  all327_source_and_four_report_identity_checks_preceded_failure:true,
  gzip_TAR_materialization_called:false,original_report_body_export_called:false,official_after_called:false};
 return {schema:"heptatorch.original94.selection-diagnostic-source-and-actual-review.v1",status:"PASS_SOURCE_REVIEW_ACTUAL_FAILURE_PRESERVED",
  check_count:checks.length,checks,complete_official_identities:Object.fromEntries(Object.entries(official).map(([k,v])=>[k,I(v.raw)])),
  complete_actual_result:failure,complete_actual_result_identity:I(resultRows[0].raw),complete_official_steps:job.steps,
  original_failure_artifact:artifact,complete_source_order_inference:inference,
  complete_baseline_ready:input.baseline_ready,complete_driver:I(driver),complete_changed_production:Object.entries(built.complete_files).map(([path,raw])=>({path,...I(raw)})),
  original_limits:contracts.limits,original_selection_unchanged:true,original_source_contract_unchanged:true,
  original_successful_application_repeated:false,candidate_receiver_executed:false,Python_executed:false,
  VM_executed:false,native_executed:false,Torch_executed:false,synthetic_controls_executed:false,qualification:"HOLD"};
}
