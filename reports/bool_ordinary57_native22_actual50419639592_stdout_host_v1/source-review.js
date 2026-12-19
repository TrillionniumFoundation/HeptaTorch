function reviewCombined22OriginalStdoutHost(sources,hostSource,U,actualQueued){
 const checks=[],need=(ok,name)=>{checks.push({name,pass:!!ok});if(!ok)throw Error("combined22 stdout source peer: "+name);};
 const id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),NS="tools/bool_ordinary57_native22_actual50419639592_receipt_v1/",WF=".github/workflows/hia-bool-ordinary57-native22-original-archives-receipt.yml";
 need(same(id(hostSource),{bytes:39465,sha256:"337bbf7c885dfbc9ddf8a9c51b9b4fb974a697dcc1d3bfb7b09146778d639157"}),"whole frozen receiving implementation");
 need(same(id(sources.complete_codec_source),{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"}),"unchanged strict base64/full-zlib/Adler32 EOF dependency");
 const factory=new Function(hostSource+"\nreturn createCombined22OriginalReceiptStdoutHost;")(),host=factory(sources,U);
 need(host.source_admission.status==="PASS_FIXED_SOURCE_INTERFACES_ONLY"&&host.source_admission.actual_diagnostic_received===false,"actual complete source admission, no diagnostic receipt claimed");
 const receiver=sources.complete_sources[NS+"receive.py"],diagnose=sources.complete_sources[NS+"diagnose.py"],contract=JSON.parse(sources.complete_sources[NS+"contract.json"]),lock=JSON.parse(sources.complete_sources[NS+"source-lock.json"]),wf=JSON.parse(sources.complete_sources[WF]),evidence=JSON.parse(sources.complete_sources[NS+"source-evidence.json"]);
 need(Object.keys(sources.complete_sources).length===12&&host.source_admission.complete_source_facts.length===12,"complete twelve fixed sources");
 for(const p of host.source_admission.complete_source_facts)need(same(id(sources.complete_sources[p.path]),{bytes:p.bytes,sha256:p.sha256}),"complete fixed producer "+p.path);
 for(const[p,w]of Object.entries(lock.files))need(same(id(sources.complete_sources[p]),w),"whole source lock row "+p);
 for(const[p,w]of Object.entries(evidence.originals))need(same(id(w.content),{bytes:w.bytes,sha256:w.sha256}),"all whole original semantic/transport sources "+p);
 need(contract.run_id===50419639592&&contract.job_id===155566441972&&contract.head==="665af54df3d146bd48b41fa6cb0774b9f5b0d05e"&&contract.attempt===1,"old actual failed application remains separate");
 for(const p of ["const RUN=50433232958,JOB=155611575510,ATTEMPT=1,HEAD=\"4490137b647faa0a4c87f9f4174b1e170593558b\"","r.workflow_id===459972910","r.status===\"completed\"","job.run_id===RUN&&job.run_attempt===ATTEMPT&&job.head_sha===HEAD","arts.total_count===arts.artifacts.length"])
  need(hostSource.includes(p),"exact current real run and full metadata predicate "+p);
 need(wf.jobs.receive.steps.length===4&&wf.jobs.receive["timeout-minutes"]===30&&wf.jobs.receive.env===undefined,"real four-step corrected workflow");
 need(hostSource.includes("all nine fixed original receipt budgets"),"full original source resource contract bound");
 for(const[s,v]of Object.entries(contract.limits))need(hostSource.includes(s+":"+v),"unchanged receipt bound "+s);
 for(const schema of ["heptatorch.combined22.original-archive.diagnostic-chunk.v1","heptatorch.combined22.original-archive.diagnostic-stdout.v1","heptatorch.combined22.original-archives.receipt-stdout.v1"])
  need(hostSource.includes(schema)&&receiver.includes(schema),"real full stdout schema "+schema);
 for(const field of ["complete_identity","compressed_identity","chunk_index","chunk_count","text_offset","encoded","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"])
  need(receiver.includes(field+"=")&&hostSource.includes("q."+field),"every exact produced chunk field "+field);
 for(const field of ["diagnostic_identity","complete_encoded_characters","complete_original_parts_index_identity","complete_original_parts_index","diagnostic_status","actual_semantic_negative_count","first_source_order_comparison_failure"])
  need(receiver.includes(field+"=")&&hostSource.includes("env."+field)||field==="first_source_order_comparison_failure"&&hostSource.includes('field(parsed.tree,"'+field+'")'),"every complete produced diagnostic envelope field "+field);
 for(const s of ["q.text_offset===i*16384","Math.min(16384,env.complete_encoded_characters-i*16384)","U.digest(U.utf8(q.encoded))===q.chunk_text_sha256","codec.decodeBase64(text64)","same(id(compressed),env.compressed_identity)","codec.inflateZlib(compressed,env.diagnostic_identity.bytes)","same(id(bytes),env.diagnostic_identity)","allStdoutBytes<=LIMITS.maximum_diagnostic_stdout_bytes"])
  need(hostSource.includes(s),"complete exact bounded chunk reassembly "+s);
 need(receiver.includes("part_bytes, total, part_count, files = 2000000")&&hostSource.includes("value.bytes_per_part===2000000")&&receiver.includes("part_count <= 128")&&hostSource.includes("count<=128"),"exact original interval width and population");
 const members=["application/report.json","application/reference/report.json","application/native/report.json","application/pure/report.json","application/qualification/report.json","application/cold-binding/binding.json"];
 for(const s of members)need(receiver.includes('"'+s+'"')&&hostSource.includes('"'+s+'"'),"entire original report selected and indexed "+s);
 for(const s of ["offset===r.identity.bytes","total===value.complete_original_bytes","r.original_member===MEMBERS[i]","q.path===path&&!paths.has(path)","expected>0&&q.identity.bytes===expected"])
  need(hostSource.includes(s),"complete claimed part coordinates "+s);
 need(hostSource.includes('parsed.pretty(parsed.tree)+"\\n"===raw')&&hostSource.includes("parsed_diagnostic_numbers_may_round_outside_JS_safe_integer_range:true")&&hostSource.includes("diagnostic_raw_is_authoritative:true"),"authoritative original raw number/string lexemes kept");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 for(const s of fields)need(hostSource.includes('"'+s+'"')&&diagnose.includes('"'+s+'"'),"whole original tensor field retained "+s);
 for(const s of ["actual_leaf_gradients_before","actual_leaf_gradients_after","complete_before_after_leaf_rows","every_recursive_difference","actual_all_leaf_gradients_none","complete_offending_cases","complete_source_order_comparison_failures"])
  need(hostSource.includes(s)&&diagnose.includes(s),"complete original negative data path "+s);
 need(hostSource.includes("firstNonempty===null?isNull(firstNonemptyNode):canonical(firstNonemptyNode)===canonical(eventNodes.rows[firstNonempty])"),"first nonempty binding is independently derived from whole events");
 need(hostSource.includes('row.original_reference_path==="reference/trajectories/"+plan.index+"/negative_events/"+plan.event'),"negative case/label and complete original ordinal fixed");
 need(hostSource.includes('d.status==="UNKNOWN_MISSING_OR_INCONSISTENT_ORIGINAL_DATA"')&&hostSource.includes("UNKNOWN_COMPLETE_DIAGNOSTIC_RETAINED_NO_MISSING_VALUE_INVENTED"),"incomplete or inconsistent original data remains UNKNOWN");
 for(const s of ["host_received_original_ZIP_payloads:false","host_received_original_report_part_payloads:false","host_received_all_six_original_reports:false","first_global_failure_independently_recomputed_from_all_original_report_bytes:false"])
  need(hostSource.includes(s),"no transfer of unreceived original large data "+s);
 need(hostSource.includes("result.both_original_archives_reported_received_with_successful_receiving_run=successfulTerminal&&matched.length===1"),"reported complete two archives requires actual successful terminal run and uploaded artifact");
 need(actualQueued.job_log_available===false&&actualQueued.receive_on_terminal_called===false&&actualQueued.actual_diagnostic_received===false,"known queued control contains no invented job log or actual diagnostic");
 const r=JSON.parse(actualQueued.official_queued_run_raw),j=JSON.parse(actualQueued.official_queued_jobs_raw),a=JSON.parse(actualQueued.official_queued_artifacts_raw);
 need(r.status==="queued"&&r.id===50433232958&&r.run_attempt===1&&r.head_sha==="4490137b647faa0a4c87f9f4174b1e170593558b"&&j.jobs[0].id===155611575510&&j.jobs[0].status==="queued"&&a.total_count===0,"genuine queued official snapshot");
 let error=null;try{host.receive({run_raw:actualQueued.official_queued_run_raw,jobs_raw:actualQueued.official_queued_jobs_raw,artifacts_raw:actualQueued.official_queued_artifacts_raw,job_log_raw:"not-retrieved-while-queued\n"});}catch(e){error=String(e);}
 need(error===actualQueued.actual_error&&error==="Error: combined22 exact original stdout: real terminal receipt run required","real queued input refused at terminal gate before any diagnostic parsing");
 return {schema:"heptatorch.combined22.original-diagnostic-stdout.source-review.v1",status:"PASS_FIXED_SOURCE_INTERFACES_AND_REAL_QUEUED_REFUSAL_ONLY",complete_checks:checks,total_checks:checks.length,source_admission:host.source_admission,queued_refusal:error,actual_diagnostic_received:false,actual_terminal_receive_called:false,old_generic_codec_controls_repeated:false,original_application_or_qualifier_reexecuted:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}