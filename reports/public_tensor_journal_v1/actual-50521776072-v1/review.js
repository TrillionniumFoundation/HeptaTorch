const FIXED = {
  "schema": "heptatorch.public-journal.actual50521776072-inputs.v1",
  "repository": "TrillionniumFoundation/HeptaTorch",
  "head": "be20a55099f005de3254c3bbab5caa15b5da281d",
  "originals": {
    "run": {
      "blob_sha": "137733f584d9f7e1114fcab7c354a5857aa5055e",
      "bytes": 13732,
      "sha256": "241153c1b48262f8a3e8ed8033f609e6d9fb6b300cfac09edea0f33c1cc2bf65"
    },
    "jobs": {
      "blob_sha": "c5454c02af6015afa64fec2990fd7aa3a0628cdb",
      "bytes": 2637,
      "sha256": "45a604dae939dc4dfec603621c3179a6552abc2d8f9893149d87d242f2d4c339"
    },
    "artifacts": {
      "blob_sha": "377d8a690939b1b07a309227fb7bd9472efe8b7a",
      "bytes": 786,
      "sha256": "13de31d9daabf44b5476af3fd7dcb555f94c800067db98aa998f446b4adf46b6"
    },
    "job.log": {
      "blob_sha": "0941bd1ec6bf52fad2b5dfef6418bfb9e3e3bad3",
      "bytes": 55728,
      "sha256": "80848820db0c6d441ceaa81143330e1d8faa4afcdf7a7d9a557c3b2baabbc306"
    }
  },
  "reports": {
    "component": {
      "blob_sha": "bb76b0d1b78dba4d4a36c0418c9c7e4816f4f817",
      "bytes": 12848,
      "sha256": "c3729c6f8645f7a6d619c483a6b137f4c4369c0f9b11be2b92e37cfabffd865e"
    },
    "integration": {
      "blob_sha": "9deb20e3ba764d0a6692519175f2cac460801f88",
      "bytes": 7460,
      "sha256": "a5423f540fbd7dc4339e706c4a57d155486ad5eb2d3ac727e5d32b9d7372f6ac"
    }
  },
  "sources": [
    {
      "path": ".github/workflows/hia-public-tensor-journal.yml",
      "blob_sha": "9740fa3018483c7350cc50e062bf6876fb6283c5",
      "bytes": 8931,
      "sha256": "a98324cc77b0914f0b814d86d4f2e64bb7223fd8496322d0c446a3f0452da299"
    },
    {
      "path": "tests/public_tensor_journal_v1/check.py",
      "blob_sha": "b2d4f33e7e29bef271c3659e3d89b4165296c49f",
      "bytes": 18959,
      "sha256": "d646fb591552cd59db6deb24b330b8c09214977690237463a597d8fa30c52321"
    },
    {
      "path": "tests/public_tensor_journal_v1/integration.py",
      "blob_sha": "8f3384126da424fad53073e435458a38d3e90d5e",
      "bytes": 24060,
      "sha256": "affb712e69d0290981ecb84b24c1582f506ed245d22cf2f54376b9c0c16b6a65"
    },
    {
      "path": "tools/public_tensor_journal_v1/package/heptatorch/_tensor_journal.py",
      "blob_sha": "239debce87f4813ea00963361fafb10428e016dc",
      "bytes": 10229,
      "sha256": "a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"
    },
    {
      "path": "tests/public_tensor_journal_v1/fixtures/original-tensors.py",
      "blob_sha": "ae423bca185ec3b342397dc786165fb9e54768a8",
      "bytes": 27800,
      "sha256": "dc5fe09264c142b0a4cb64888be986fcc846a8e111b4bbf2134a8ff96ca2ad0f"
    },
    {
      "path": "tools/public_tensor_frontend_v1/package/heptatorch/tensors.py",
      "blob_sha": "d46a12569e57434cfe722b2e5b69c03362645d20",
      "bytes": 33593,
      "sha256": "c9f5c2b7fa39bbcf90a263d4609c92099d77220b1525b1f848bf7e45ec224ff4"
    },
    {
      "path": "tools/public_tensor_frontend_v1/package/heptatorch/_tensor_journal.py",
      "blob_sha": "239debce87f4813ea00963361fafb10428e016dc",
      "bytes": 10229,
      "sha256": "a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"
    }
  ]
};
return function reviewActualJournal18(I,U){
 const checks=[];function need(ok,name,detail=null){checks.push({name,pass:!!ok,detail});if(!ok)throw Error("actual journal18: "+name)}
 function sorted(x){if(Array.isArray(x))return x.map(sorted);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])]));if(typeof x==="number"&&!Number.isSafeInteger(x))throw Error("unsafe report integer");return x}
 const eq=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b)),pretty=x=>JSON.stringify(sorted(x),null,2).replace(/[\u007f-\uffff]/g,ch=>"\\u"+ch.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";
 need(I.head===FIXED.head&&I.repository===FIXED.repository&&I.schema===FIXED.schema,"fixed complete subject");
 for(const k of ["originals","reports"]){need(eq(Object.keys(I[k]),Object.keys(FIXED[k])),"complete "+k+" roster");for(const [name,p] of Object.entries(FIXED[k])){const item=I[k][name];need(eq(item.origin,p),"whole locator "+k+"/"+name);need(eq(U.identity(item.raw),{bytes:p.bytes,sha256:p.sha256}),"whole bytes "+k+"/"+name)}}
 need(I.sources.length===7,"seven complete source entries");const S={};for(let i=0;i<7;i++){const p=FIXED.sources[i],x=I.sources[i];need(x.path===p.path&&eq(x.origin,p),"source locator "+p.path);need(eq(U.identity(x.raw),{bytes:p.bytes,sha256:p.sha256}),"whole source "+p.path);S[p.path]=x.raw}
 const run=JSON.parse(I.originals.run.raw),jobs=JSON.parse(I.originals.jobs.raw),arts=JSON.parse(I.originals.artifacts.raw);
 need(run.id===50521776072&&run.run_attempt===1&&run.head_sha===FIXED.head&&run.workflow_id===460453853&&run.path===".github/workflows/hia-public-tensor-journal.yml"&&run.status==="completed"&&run.conclusion==="success"&&run.event==="push","actual official successful run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"complete single job");const job=jobs.jobs[0];need(job.id===155888528452&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===FIXED.head&&job.status==="completed"&&job.conclusion==="success","actual job identity");
 need(eq(job.steps.map(x=>x.number),[1,2,3,4,5,6,7,14,15]),"all original official steps");for(const s of job.steps)need(s.status==="completed"&&s.conclusion==="success","actual step "+s.number+" success",s.name);
 need(arts.total_count===1&&arts.artifacts.length===1,"one complete artifact descriptor");const art=arts.artifacts[0];need(art.id===17324128135&&art.name==="heptatorch-tensor-journal-50521776072-1"&&art.size_in_bytes===222944&&art.digest==="sha256:b52c3209cbcce70a0d995a0c098865b64a0fb9514f8c67c38a82611668f1eeb9"&&art.expired===false&&art.workflow_run.id===run.id&&art.workflow_run.head_sha===FIXED.head,"artifact whole descriptor only");
 const rows=[];let offset=0;for(const [i,line] of I.originals["job.log"].raw.split("\n").entries()){const m=/^(\d{4}-\d{2}-\d{2}T\S+Z) (\{.*\})$/.exec(line);if(m){try{rows.push({line:i+1,UTF16_offset:offset,timestamp:m[1],raw:m[2],value:JSON.parse(m[2])})}catch{}}offset+=line.length+1}
 const single=status=>{const found=rows.filter(x=>x.value.status===status);need(found.length===1,"unique complete emitted "+status);return found[0]};
 const componentRow=single("PASS_ACTUAL_CPYTHON_JOURNAL_PERSISTENCE_ONLY"),integrationRow=single("PASS_ACTUAL_CPYTHON_JOURNAL_INTEGRATION_FIXTURES_ONLY"),pinRow=single("PASS_COMPLETE_TENSOR_JOURNAL_SOURCE_PINS_ONLY");
 const C=componentRow.value,G=integrationRow.value;
 const diskRows=rows.filter(x=>x.value.status==="COMPLETE_ACTUAL_JOURNAL_REPORT_IDENTITY");need(diskRows.length===2,"two complete actual on-disk identity records");
 for(const [name,value,label] of [["component",C,"heptatorch-tensor-journal-checks"],["integration",G,"heptatorch-tensor-journal-integration"]]){const raw=pretty(value),p=U.identity(raw),row=diskRows.find(x=>x.value.report===label);need(raw===I.reports[name].raw,"entire reconstructed original disk report "+name);need(row&&row.value.bytes===p.bytes&&row.value.sha256===p.sha256,"actual emitted disk identity "+name)}
 const wf=JSON.parse(S[run.path]),steps=wf.jobs.journal.steps;need(steps.length===6&&wf.jobs.journal["timeout-minutes"]===5&&wf.permissions.contents==="read","original complete workflow execution scope");
 const sourceStep=steps[1].run,ps=sourceStep.indexOf("pins="),pe=sourceStep.indexOf("\nroot=",ps);need(ps>=0&&pe>ps,"entire original fixed pin dictionary");const pins=JSON.parse(sourceStep.slice(ps+5,pe));need(Object.keys(pins).length===23&&eq(pinRow.value.files,pins),"all23 actual source pins exactly match whole workflow");
 for(const p of FIXED.sources.filter(x=>x.path!==run.path))need(eq(pins[p.path],{bytes:p.bytes,sha256:p.sha256}),"actual source admission binds "+p.path);
 need(steps[2].run.includes("check.py --source tools/public_tensor_journal_v1/package/heptatorch/_tensor_journal.py")&&steps[3].run.includes("integration.py --runtime tools/public_tensor_frontend_v1/package/heptatorch/tensors.py --journal tools/public_tensor_frontend_v1/package/heptatorch/_tensor_journal.py --original-runtime tests/public_tensor_journal_v1/fixtures/original-tensors.py"),"real component and integration CLI source paths");
 need(C.schema==="heptatorch.public.tensor-journal.cpython-checks.v1"&&C.Python_executed===true&&C.Tensor_runtime_integrated===false&&C.Torch_executed===false&&C.native_executed===false&&C.numerical_qualification===false&&eq(C.failures,[])&&eq(C.source,pins["tools/public_tensor_journal_v1/package/heptatorch/_tensor_journal.py"]),"component actual-only scope and complete source");
 need(G.schema==="heptatorch.public.tensor-journal.integration-fixture.v1"&&G.Session_is_explicit_non_native_fixture===true&&G.actual_Python===true&&G.actual_file_IO===true&&G.actual_HIA===false&&G.actual_Torch===false&&G.actual_native_processes===0&&G.native_qualification===false&&eq(G.failures,[]),"integration actual CPython and explicit non-native scope");
 const clabels=[...S["tests/public_tensor_journal_v1/check.py"].matchAll(/check\("([^"]+)",/g)].map(m=>m[1]),glabels=[...S["tests/public_tensor_journal_v1/integration.py"].matchAll(/check\("([^"]+)",/g)].map(m=>m[1]);
 need(clabels.length===10&&eq(C.cases.map(x=>x.label),clabels),"all10 source-defined component groups and original order");need(glabels.length===8&&eq(G.cases.map(x=>x.label),glabels),"all8 source-defined integration groups and original order");
 for(const row of [...C.cases,...G.cases])need(row.status==="PASS"&&row.result&&typeof row.result==="object","complete actual group PASS "+row.label);
 const c=C.cases.map(x=>x.result),g=G.cases.map(x=>x.result);
 need(c[0].events===5&&c[0].records===10&&c[0].caller_mutation_did_not_change_disk===true&&c[0].final_events.length===5,"complete immutable final original request fields");
 for(let i=0;i<5;i++){const e=c[0].final_events[i];need(e.ordinal===i&&e.native_frame===i+1&&eq(e.opcodes,[[],[1],[202],[65535],[39,41]][i])&&e.native_status===(i===3?4:0)&&e.status===(i===3?"NATIVE_REFUSAL":"SUCCESS")&&e.response_records===0&&e.response.bytes===16&&e.response.sha256===U.identity(String(i+1)).sha256,"complete original terminal event "+i)}
 need(eq(c[1].complete_failure_event,{error:{message:"actual fixture EOF",type:"EOFError"},opcodes:[39],ordinal:0,status:"TRANSPORT_OR_PROTOCOL_FAILURE"}),"protocol failure exact complete terminal event");
 need(c[2].refusals.length===11&&c[2].refusals.every(x=>x.exception==="JournalError"),"all11 state/input refusals preserved");
 need(c[3].every_new_byte_read_once===true&&c[3].every_write_at_prior_EOF===true&&c[3].wall_clock_speedup_measured===false&&c[3].workloads.length===3,"measured append IO without wall-clock claim");
 for(let i=0;i<3;i++){const w=c[3].workloads[i],n=[32,128,512][i],bytes=[19417,78026,313442][i];need(w.requests===n&&w.actual_write_calls===2*n&&w.actual_written_bytes===bytes&&w.append_readback_bytes===bytes&&w.complete_identity.bytes===bytes,"complete measured append workload "+n)}
 need(c[4].actual_child_returncode===17&&c[4].unfinished_ordinal===1&&c[4].terminal_refusal.exception==="JournalError","actual process exit17 cannot fabricate terminal");
 for(const [group,key] of [[5,"blocked"],[5,"partial_record"],[5,"refusal"],[6,"blocked"],[6,"committed_identity_refusal"]])need(c[group][key].exception==="JournalError","original storage failure refusal "+group+"/"+key);
 need(c[6].refusal.exception==="OSError"&&c[6].refusal.message.includes("injected storage sync failure"),"fsync failure preserves original OSError");
 need(eq(c[7].refusals.map(x=>x.label),["replace","hardlink","same-size-change"])&&c[7].refusals.every(x=>x.exception==="JournalError"),"all replacement and custody failures refuse");
 need(c[8].refusals.length===14&&c[8].refusals.every(x=>x.exception==="JournalError")&&new Set(c[8].refusals.map(x=>x.label)).size===14,"all14 malformed complete chain refusals");
 need(c[9].actual_fork_refusal==="Tensor request journal: writer cannot cross a fork"&&c[9].parent_finished===1,"actual fork failure preserves parent");
 need(g[0].actual_native_speedup_claimed===false&&g[0].workloads.length===3,"integration three actual fixture workloads only");
 for(let i=0;i<3;i++){const w=g[0].workloads[i],n=[16,64,256][i];need(w.additional_fixture_requests===n&&w.actual_fixture_frames===n+1&&w.terminal_report_byte_equal===true&&eq(w.actual_checkpoint_writes,{"admission.json":1,"request-events-readback.json":1,"runtime-state.json":2*n+4,"runtime.json":1}),"original final-report equality and constant-count final writes "+n);need(w.actual_checkpoint_bytes===[105437,207278,617022][i]&&w.complete_event_log_bytes===[10229,39251,156075][i]&&w.live_state_plus_event_log_bytes===w.live_state_bytes+w.complete_event_log_bytes,"complete actual integration IO measurements "+n)}
 need(g[1].error.type==="NativeError"&&g[1].error.message==="HIA tensor request refused with status 2 for opcodes (65535,)","explicit fixture NativeError2 retains original status");
 need(g[2].Session_request_sent===false&&g[2].incomplete_history_not_fabricated===true&&g[2].error.type==="JournalError","partial write blocks fixture send and invented history");
 need(g[3].Session_request_sent===false&&g[3].error.type==="OSError"&&g[3].error.message.includes("injected live checkpoint failure"),"checkpoint failure blocks fixture send");
 need(g[4].actual_native_executed===false&&g[4].original_error.type==="OSError","closure original exception preserved");
 need(g[5].requested_frames===0&&g[5].original_error.type==="ValueError","initialization original failure with zero sent frames");
 need(g[6].same_primary_exception_object===true&&g[6].primary_type==="ValueError"&&g[6].actual_Session_requests===0&&g[6].actual_native_executed===false&&eq(g[6].attempted_fixture_cleanup,["session","dtype"])&&g[6].cleanup_notes.length===2,"initialization plus both cleanup failures preserve primary object");
 need(g[7].same_primary_exception_object===true&&g[7].primary_type==="OSError"&&g[7].actual_native_executed===false&&eq(g[7].attempted_fixture_cleanup,["session"])&&g[7].cleanup_notes.length===1,"closure plus cleanup failure preserves primary object");
 const sourceRows=Object.entries(G.complete_sources);need(sourceRows.length===3,"three complete integration sources");for(const [path,p] of sourceRows){const relative=path.replace("/home/runner/work/HeptaTorch/HeptaTorch/","");need(path!==relative&&eq(p,pins[relative])&&S[relative]!==undefined&&eq(U.identity(S[relative]),p),"actual integration complete source "+relative)}
 for(const p of ["tests/public_tensor_journal_v1/check.py","tests/public_tensor_journal_v1/integration.py"]){const raw=S[p];need(raw.includes("sort_keys=True")&&raw.includes("allow_nan=False")&&raw.includes('report.json")')&&(raw.includes(".read_bytes()==raw")||raw.includes('read_bytes() == raw, "complete actual report readback"')),"complete original report writer "+p)}
 return {schema:"heptatorch.public-journal.actual50521776072-review.v1",status:"PASS_ACTUAL_CPYTHON_TEN_COMPONENT_AND_EIGHT_INTEGRATION_REPORTS_ONLY",actual_run:{run:run.id,job:job.id,head:run.head_sha,attempt:1,workflow_id:run.workflow_id,path:run.path},complete_original_inputs:FIXED.originals,complete_reports:FIXED.reports,complete_sources:FIXED.sources,complete_official_steps:job.steps,complete_artifact_descriptor:art,complete_actual_source_pin_record:pinRow,complete_actual_report_records:[componentRow,integrationRow],complete_actual_on_disk_identities:diskRows,complete_component_report:C,complete_integration_report:G,check_count:checks.length,complete_checks:checks,scope:{actual_original_CPython_executed:true,actual_original_file_IO:true,explicit_non_native_Session_fixture:true,actual_native_processes:0,actual_HIA:false,actual_Torch:false,new_host_native_execution:false,artifact_ZIP_received:false,archive_journal_payloads_independently_received:false,full_Tensor_frontend_or_numerical_qualification:false,previous_actual_failures_reclassified:false}};
};
