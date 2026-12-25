async function reviewActualWheelObservedEvidence(IO,H,I) {
 "use strict";
 const checks={}; let checkCount=0;
 const need=(ok,label)=>{checkCount++;const group=label.split(":")[0];checks[group]=(checks[group]||0)+1;if(!ok)throw Error(label);};
 const same=(a,b)=>{if(a===b)return true;if(typeof a!==typeof b||a===null||b===null)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,k)=>same(x,b[k]));if(typeof a!=="object")return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));};
 const only=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
 const small=p=>({bytes:p.bytes,sha256:p.sha256});
 const allTrue=x=>x&&Object.keys(x).length>0&&Object.values(x).every(v=>v===true);
 const physical=[];
 const read=async p=>{need(p.bytes<=1048576,"source: no large direct blob fetch");const raw=await IO.read(p);need(same(H.identity(raw),only(p)),"source: whole fixed identity "+p.path);if(!physical.some(x=>x.path===p.path&&x.blob_sha===p.blob_sha))physical.push(p);return raw;};
 const C=JSON.parse(await read(I.capture)),intent=JSON.parse(await read(C.intent));
 const T=JSON.parse(await read(C.terminal.manifest));
 need(same(C.terminal.identity,I.terminal)&&same(T.whole_identity,I.terminal)&&same(T.parts,C.terminal.parts),"capture: same exact complete terminal manifest");
 let text="",offset=0;
 for(let i=0;i<T.parts.length;i++){const p=T.parts[i];need(p.ordinal===i&&p.byte_offset===offset,"capture: contiguous original complete parts");const raw=await read(p.pin);text+=raw;offset+=H.identity(raw).bytes;}
 need(T.parts.length===5&&offset===1668194&&same(H.identity(text),I.terminal),"capture: exact whole terminal three identities");
 const W=JSON.parse(await read(I.workflow_input)),WF=await read(I.workflow);
 const B=JSON.parse(await read(I.build_input)),BW=JSON.parse(await read(I.base_input));
 need(same(W.inputs.build,I.build_input)&&same(W.inputs.base_workflow,I.base_input),"source: original nested workflow inputs");
 const sources={};
 for(const row of I.source_programs){sources[row.name]=await read(row.pin);const p=W.files.find(x=>x.path===row.pin.path);need(p&&same(only(p),only(row.pin)),"source: selected whole source belongs to W "+row.name);}
 const decode=Function("return("+await read(I.decoder)+")")();
 const inspect=Function("return("+await read(I.frame_decoder)+")")();
 const D=decode(text,H),roles=new Map(D.roles.map(x=>[x.role,x]));
 const role=n=>{need(roles.has(n),"role: complete declared role "+n);return roles.get(n);};
 const whole=n=>{const r=role(n);need(r.kind==="COMPLETE","role: whole body required "+n);return r;};
 const json=n=>{const r=whole(n);need(r.value!==undefined,"role: complete JSON "+n);return r.value;};
 const binding=(n,p)=>{const r=role(n),id=r.kind==="COMPLETE"?r.identity:r.header?.fact?.identity;need(id&&same(id,only(p)),"binding: complete reported identity "+n);return id;};
 const byIdentity=(a,b)=>need(same(only(a),only(b)),"binding: same full three-identity descriptor");
 const scope="/home/runner/work/HeptaTorch/HeptaTorch/operator-wheel-51700756066-1";
 const repository="/home/runner/work/HeptaTorch/HeptaTorch/.operator-profile-current";
 const workspace="/home/runner/work/HeptaTorch/HeptaTorch";
 const runtime={blob_sha:"775ed658a4e089c07c87319302018fee264f2f42",bytes:14696970,sha256:"7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c"};
 const image={blob_sha:"9dbc7e80f844263fed71c921310b8ba962dbfa5e",bytes:16232448,sha256:"12f94033793691e11d306dc612d022b6a033b2723906070bb98ed9307b15c22a"};
 need(C.run===I.original_run.run&&C.job===I.original_run.job&&C.head===I.original_run.head&&C.run_attempt===1&&C.job_name==="operator-wheel","capture: original run job head attempt");
 need(C.maximum_log_GETs===1&&C.log_GET_count===1&&C.transport_stop_reason===null&&C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&same(C.original_failure_steps,[]),"capture: saved one-shot successful original capture");
 need(intent.run_metadata.id===C.run&&intent.run_metadata.head_sha===C.head&&intent.run_metadata.run_attempt===1&&intent.run_metadata.status==="completed"&&intent.run_metadata.conclusion==="success","capture: whole original run metadata");
 need(intent.job_metadata.id===C.job&&intent.job_metadata.run_id===C.run&&intent.job_metadata.head_sha===C.head&&intent.job_metadata.run_attempt===1&&intent.job_metadata.status==="completed"&&intent.job_metadata.conclusion==="success"&&intent.job_metadata.name==="operator-wheel","capture: whole original job metadata");
 need(intent.job_metadata.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"capture: all original Actions step conclusions");
 need(D.packet_count===293&&same(D.counts,{COMPLETE:127,MISSING:6,INDEX_ONLY:3}),"terminal: exact original packet and role populations");
 need(D.roles.filter(x=>x.kind==="COMPLETE"&&!x.binary).length===115&&D.roles.filter(x=>x.kind==="COMPLETE"&&x.binary).length===12,"terminal: UTF8 and whole binary populations");
 need(same(D.roles.map(x=>x.role),W.emission_roles.map(x=>x.role))&&W.emission_role_count===136&&W.console_bytes===2097152,"terminal: all original136 roles in original order under one budget");
 const missing=D.roles.filter(x=>x.kind==="MISSING").map(x=>x.role);
 const indexed=D.roles.filter(x=>x.kind==="INDEX_ONLY").map(x=>({role:x.role,path:x.header.fact.path,identity:x.header.fact.identity,body_available_in_capture:false,partial_payload_emitted:x.header.partial_payload_emitted}));
 need(same(missing,["original-failure-fields","profile-cli-failure","source-cli-failure","wheel-export-failure","wheel-inspection-failure","wheel-readback-failure"]),"terminal: only six original success-absent failure roles");
 need(same(indexed.map(x=>x.role),["profile-report","materialized-source-report","install-complete-readback"])&&indexed.every(x=>x.partial_payload_emitted===false),"terminal: three indexed originals remain unavailable as whole bodies");
 const pre=json("preflight-report-json");
 need(pre.status==="PASS_ACTUAL_COMPLETE_OPERATOR_WHEEL_PREFLIGHT"&&pre.actual_CPython===true&&pre.actual_HIA===false&&pre.actual_SOURCE_controls===false&&pre.actual_Torch===false&&same(pre.failures,[]),"preflight: actual original compilation only flags");
 need(pre.files===84&&pre.compiled_python===41&&pre.full_file_bytes===18817939&&W.file_count===84&&W.python_count===41&&W.full_file_bytes===18817939,"preflight: exact84 inputs41 Python total bytes");
 need(pre.records.length===84&&same(pre.records.map(x=>x.path),W.files.map(x=>x.path)),"preflight: exact original complete input roster");
 byIdentity(pre.input.identity,I.workflow_input);
 for(let i=0;i<W.files.length;i++){const p=W.files[i],r=pre.records[i];need(r.status==="PASS"&&r.whole_file.path===repository+"/"+p.path&&same(r.whole_file.identity,only(p))&&r.whole_file.physical.st_size===p.bytes,"preflight: complete original physical input "+p.path);need(p.path.endsWith(".py")?r.compiled===true:!("compiled" in r),"preflight: original compile classification "+p.path);}
 need(whole("preflight-exit").text==="0\n"&&whole("workflow-exit").text==="0\n"&&whole("preflight-stderr").identity.bytes===0&&whole("workflow-stderr").identity.bytes===0,"preflight: actual saved exits and empty errors");
 const report=json("workflow-report-json"),summary=json("workflow-summary"),context=json("current-job-json");
 need(report.status==="PASS_ACTUAL_OFFLINE_WHEEL_AND_THREE_PUBLIC_EXAMPLES"&&summary.status===report.status&&report.profile==="operator-inputs-gc-775ed"&&summary.profile===report.profile,"workflow: finite actual workflow success");
 need(report.repository===repository&&report.scope===scope&&context.GITHUB_WORKSPACE===workspace&&context.GITHUB_JOB==="operator-wheel"&&context.GITHUB_RUN_ID===String(C.run)&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_SHA===C.head&&context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&context.RUNNER_OS==="Linux"&&context.GITHUB_ACTIONS==="true","workflow: recorded real original context");
 need(Object.keys(context).length===10&&same(report.current_job,context),"workflow: all original ten context fields");
 binding("preflight-report-json",report.preflight);byIdentity(report.input,I.workflow_input);
 const phases=["python-source","build","read","install","functional","export","venv","offline-pip","inspect","wheel-functional","wheel-read"];
 need(same(report.phases.map(p=>p.label),phases)&&same(summary.phases,phases.map(label=>({label,status:"PASS"}))),"workflow: all eleven original phases");
 const sum=Object.values(W.phase_seconds).reduce((x,y)=>x+y,0);
 need(sum===10200&&W.serial_phase_seconds===10200&&W.workflow_seconds===10620&&W.workflow_step_minutes===179&&W.job_minutes===220,"workflow: unchanged full original budgets");
 need(WF.includes("timeout-minutes: 220")&&WF.includes("timeout-minutes: 179")&&WF.includes("timeout --signal=TERM --kill-after=30s 10620s")&&WF.includes(I.workflow_input.sha256),"workflow: complete original YAML budget and input binding");

 const phaseBy=Object.fromEntries(report.phases.map(p=>[p.label,p]));
 need(same(json("workflow-stdout"),summary),"workflow: exact whole outer stdout and saved summary");
 const preStd=json("preflight-stdout");
 need(preStd.status===pre.status&&preStd.files===84&&preStd.compiled_python===41&&preStd.failures===0&&same(preStd.report,whole("preflight-report-json").identity),"preflight: exact original compile stdout binding");
 const stageEntry=(name,site=false,python="/usr/bin/python3.12")=>[python,"-I",...(site?[]:["-S"]),"-B",repository+"/"+W.programs[name].path];
 const vp=scope+"/wheel-venv/bin/python3.12",installedSite=scope+"/wheel-venv/lib/python3.12/site-packages";
 const expectedArgv={
  "python-source":[...stageEntry("python_source"),"--repository",repository,"--output",scope+"/python-source"],
  install:[...stageEntry("installer"),"--repository",repository,"--profile-root",scope+"/profile","--output",scope+"/installation","--profile",I.expected_scope.profile],
  functional:[...stageEntry("functional",true),"--installation",scope+"/installation","--output",scope+"/functional"],
  export:[...stageEntry("wheel_exporter"),"--base-installation",scope+"/installation","--repository",repository,"--output",scope+"/wheel-export"],
  venv:["/usr/bin/python3.12","-I","-B","-m","venv","--copies",scope+"/wheel-venv"],
  "offline-pip":[vp,"-I","-B","-m","pip","--isolated","--disable-pip-version-check","--no-cache-dir","install","--no-index","--no-deps","--no-compile","--report",scope+"/pip-install.json",json("wheel-export-report").wheel.path],
  "wheel-functional":[...stageEntry("wheel_functional",true,vp),"--installation",installedSite,"--output",scope+"/wheel-functional"]
 };
 for(const label of ["build","read"])expectedArgv[label]=[...stageEntry("build"),"--mode",label,"--profile",I.expected_scope.profile,"--repository",repository,"--input",repository+"/"+I.build_input.path,"--input-sha256",I.build_input.sha256,"--output",scope+"/profile",...(label==="build"?["--retained-root",workspace+"/.operator-profile-retained"]:[])];
 for(const label of ["inspect","wheel-read"])expectedArgv[label]=[...stageEntry("wheel_inspector",true,vp),"--venv",scope+"/wheel-venv","--export-report",scope+"/wheel-export/EXPORT.json","--export-sha256",whole("wheel-export-report").identity.sha256,"--pip-report",scope+"/pip-install.json","--pip-sha256",whole("offline-pip-report").identity.sha256,"--output",scope+(label==="inspect"?"/wheel-inspection":"/wheel-readback")];
 for(const label of phases)need(same(phaseBy[label].argv,expectedArgv[label]),"workflow: exact complete original CLI and site flags "+label);

 const caps={"cold-a":330,"cold-b":330,"recovery-parent":2040,"source-parent":600,"recovery-driver":900,"recovery-recovered-restore-process":600};
 const stopped=[];
 for(const row of D.roles.filter(x=>/runner\.json$/.test(x.role))){
   const n=row.role,receipt=row.value,base=n.slice(0,-"runner.json".length);
   need(row.kind==="COMPLETE"&&receipt.started===true&&Number.isInteger(receipt.pid)&&receipt.pid>0&&receipt.exit_code===0,"stop: original successful child "+n);
   need(receipt.stdout_EOF===true&&receipt.stderr_EOF===true&&receipt.forced_cleanup===false&&receipt.stderr_mirrored===false&&!("timed_out" in receipt)&&!("execution_error" in receipt),"stop: complete EOF without timeout or forced cleanup "+n);
   need(same(receipt.cleanup_errors,[])&&same(receipt.terminated_process_groups,[])&&same(receipt.running_descendants_after_cleanup,[])&&receipt.termination_method==="exact-PID-starttime-and-pidfd-signals","stop: exact original cleanup contract "+n);
   const tracked=receipt.tracked_processes;
   need(Array.isArray(tracked)&&new Set(tracked.map(x=>x.pid)).size===tracked.length&&tracked.some(x=>x.pid===receipt.pid&&Number.isSafeInteger(x.start_ticks)),"stop: original exact PID/starttime roster "+n);
   const label=n.startsWith("stage-")?n.slice(6,-12):n.slice(0,-12);
   const cap=n.startsWith("stage-")?W.phase_seconds[label]:caps[label];
   need(Number.isInteger(cap)&&receipt.timeout_seconds===cap&&typeof receipt.elapsed_seconds==="number"&&receipt.elapsed_seconds>=0&&receipt.elapsed_seconds<cap,"stop: original phase time contract "+n);
   for(const stream of ["stdout","stderr"]){const s=whole(base+"runner."+stream);need(s.identity.bytes===receipt[stream+"_bytes"]&&s.identity.sha256===receipt[stream+"_sha256"],"stop: complete original "+stream+" "+n);}
   need(receipt.stderr_bytes===0,"stop: empty original stderr "+n);
   const mirror=roles.get(base+"supervisor-mirror.stdout");
   if(mirror)need(mirror.kind==="COMPLETE"&&same(mirror.bytes,whole(base+"runner.stdout").bytes),"stop: exact complete original stdout mirror "+n);
   stopped.push({role:n,identity:row.identity,timeout_seconds:cap,receipt,stdout:whole(base+"runner.stdout").identity,stderr:whole(base+"runner.stderr").identity,current_host_process_table_checked:false});
 }
 need(stopped.length===17,"stop: all seventeen saved original supervisor receipts");
 for(const p of report.phases){
   need(p.status==="PASS"&&p.seconds===W.phase_seconds[p.label],"workflow: phase succeeded under original limit "+p.label);
   const saved=whole("stage-"+p.label+"-runner.json"),v=saved.value,t=p.terminal;
   need(same(p.argv,v.argv)&&same(t.value,v)&&t.all_exact_incarnations_stopped===true,"workflow: saved original full receipt and recorded stop readback "+p.label);
   binding("stage-"+p.label+"-runner.json",t.receipt);
   for(const stream of ["stdout","stderr"])binding("stage-"+p.label+"-runner."+stream,t.complete_streams[stream]);
   const final=report.complete_final_process_readback.find(x=>x.label===p.label);
   need(final&&same(final.complete_terminal,t),"workflow: final full stopped readback equal "+p.label);
   if(!["venv","offline-pip"].includes(p.label))need(same(json("stage-"+p.label+"-runner.stdout"),p.stdout),"workflow: complete original stdout JSON "+p.label);
 }
 need(report.complete_final_process_readback.length===11&&report.primary_failure===null&&summary.primary_failure===null&&same(report.retention_errors,[])&&same(summary.retention_errors,[]),"workflow: all final readbacks and no retained failure");
 need(same(json("stage-build-runner.stdout"),json("stage-read-runner.stdout")),"workflow: full build and stopped-reader stdout identical");
 need(report.actual_HIA_compilation===true&&report.actual_wheel_export===true&&report.actual_wheel_installation===true&&report.actual_relocated_native_processes===3&&report.base_public_examples_complete===true&&report.relocated_three_examples_complete===true,"workflow: actual finite execution observations");
 for(const k of ["actual_Torch","full_PyTorch_qualification","historical_numeric_qualification_transferred","default_main800_changed","second_profile_build_created"])need(report[k]===false,"scope: unchanged false workflow flag "+k);
 const py=json("python-source-report");
 need(py.status==="PASS_COMPLETE_PROFILE_PYTHON_LOADER_SOURCE_ONLY"&&py.total===21&&py.controls.length===21&&py.actual_CPython===true&&py.actual_HIA_execution===false&&py.actual_Torch_execution===false,"source: actual original21 loader SOURCE controls");
 need(same(py,phaseBy["python-source"].stdout)&&same(py,phaseBy["python-source"].evidence.value),"source: exact original SOURCE report value");
 const builds=["cold-a","cold-b"].map(n=>json(n+"-build"));
 const cold=[];
 for(let k=0;k<2;k++){
  const n=k?"cold-b":"cold-a",b=builds[k];
  need(b.status==="PASS_NATIVE_BUILD_ONLY"&&b.all_inputs_unchanged===true&&b.objects_reused===false&&b.complete_core_bodies_matched===4230&&b.units_planned===53&&b.units.length===53&&b.processes.length===54,"build: whole original independent cold population "+n);
  need(b.functions===4230&&b.blocks===43453&&b.instructions===199759&&b.source_sha256===runtime.sha256&&b.native_bytes===image.bytes&&b.native_sha256===image.sha256&&b.link_exit===0,"build: exact775 source structure and original image "+n);
  need(same(b.limits,B.limits)&&b.compiler_sha256===B.compiler.sha256&&b.linker_sha256===B.linker.sha256,"build: all original fourteen limits and tool identities "+n);
  need(b.runtime_qualified===false&&b.torch_executed===false&&b.full_pytorch_rewrite_complete===false&&b.result_executable_executed===false&&b.historical_runtime_executed===false,"scope: compile-only report flags "+n);
  const sourcePrefix=scope+"/profile/source/source71/";
  for(const [path,p] of Object.entries(b.inputs)){
    if(path.startsWith(sourcePrefix)){const expected=B.source71[path.slice(sourcePrefix.length)];need(expected&&same(p,small(expected)),"build: original exact source input "+path);}
  }
  need(new Set(b.units.map(x=>x.name)).size===53,"build: unique all53 units "+n);
  for(let j=0;j<b.processes.length;j++){
    const p=b.processes[j];need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.stderr_bytes===0&&p.stderr_sha256===H.identity("").sha256,"build: original full compiler or link process "+n+"/"+p.name);
    if(j<53){const u=b.units[j];need(p.name===u.name&&u.compiler_exit===0&&u.compiler_stderr_bytes===0&&p.input_sha256===u.source_sha256&&p.stdout_bytes===u.object_bytes&&p.stdout_sha256===u.object_sha256,"build: exact whole unit output record "+n+"/"+u.name);}
    else need(p.name==="link"&&p.stdout_bytes===image.bytes&&p.stdout_sha256===image.sha256,"build: original final link image "+n);
  }
  for(const [name,p] of Object.entries(B.unchanged_objects)){
    const unit=b.units.find(x=>x.name+".o"===name);need(unit&&unit.object_bytes===p.bytes&&unit.object_sha256===p.sha256,"build: original unchanged object "+n+"/"+name);
  }
  need(b.stack.maximum_path_bytes===458544&&b.stack.required_stack_bytes===462640&&b.stack.reserved_helper_and_startup_bytes===4096&&b.stack.required_stack_bytes<=b.limits.stack_bytes,"build: complete recorded stack bound "+n);
  cold.push({role:n+"-build",report:whole(n+"-build").identity,functions:b.functions,blocks:b.blocks,instructions:b.instructions,units:53,compiler_and_link_processes:54,unchanged_object_identities:Object.keys(B.unchanged_objects).length,source_sha256:b.source_sha256,native:{bytes:b.native_bytes,sha256:b.native_sha256},limits:b.limits,stack:b.stack,all_unit_records:b.units,all_process_records:b.processes});
 }
 need(same(builds[0].units,builds[1].units)&&same(builds[0].stack,builds[1].stack),"build: all53 complete object records and stack equal across cold builds");
 need(Object.keys(B.unchanged_objects).length===45&&B.external_calls===22463&&same(B.after_runtime,runtime)&&same(W.source_runtime,runtime),"build: fixed775 binding45 original objects22463 external-call contract");
 const recovery=json("recovery-report"),driver=json("recovery-driver-readback");
 need(recovery.status==="PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"&&recovery.actual_original_restore_executed===true&&recovery.actual_HIA_execution===false&&recovery.actual_HIA_compilation===false&&recovery.all_selected_bytes_and_physical_facts_rechecked===true,"recovery: original complete source recovery only");
 need(driver.status==="PASS_ACTUAL_SUPERVISED_SOURCE_RECOVERY_ONLY"&&driver.actual_HIA_execution===false&&driver.complete_original_supervisor.stopped_exact_PID_incarnations===true,"recovery: complete original stopped driver");
 binding("recovery-driver-runner.json",driver.complete_original_supervisor.fact.identity);binding("recovery-report",driver.complete_recovery_report.identity);
 need(same(driver.complete_original_supervisor.value,json("recovery-driver-runner.json")),"recovery: whole original supervisor object unchanged");
 for(const s of ["stdout","stderr"])binding("recovery-driver-runner."+s,driver.complete_original_supervisor.streams[s].identity);
 const exported=json("wheel-export-report"),inspectValue=json("wheel-inspection-report"),readback=json("wheel-readback-report"),pip=json("offline-pip-report");
 need(exported.status==="PASS_COMPLETE_OPERATOR775_WHEEL_EXPORT_ONLY"&&exported.schema==="heptatorch.operator775.portable-wheel-export.v1"&&exported.source_profile===I.expected_scope.profile&&exported.tag==="cp312-none-linux_x86_64"&&exported.original_complete_reader_called_before_and_after===true,"wheel: original complete export provenance");
 need(same(exported.binary,image)&&same(exported.source_runtime,runtime)&&same(exported.complete_client14,B.client14)&&Object.keys(exported.complete_client14).length===14,"wheel: exact native and full14 client binding");
 const oldBinary=phaseBy.read.stdout.binary;byIdentity(oldBinary,image);
 const installation=json("installation");
 need(installation.profile===I.expected_scope.profile&&installation.installation_root===scope+"/installation"&&installation.profile_root===scope+"/profile"&&installation.repository===repository&&same(installation.input,I.build_input)&&same(installation.reader,W.programs.build),"wheel: original public installation manifest");
 binding("install-complete-readback",exported.origin_readback);binding("install-complete-readback",installation.complete_install_readback);
 binding("profile-report",phaseBy.read.stdout.report);binding("profile-report",phaseBy.build.stdout.report);
 const version="0.1.0+gc775ed."+image.sha256.slice(0,16),dist="heptatorch_operator775-"+version+".dist-info",prefix="heptatorch_bundled/";
 const wheelName="heptatorch_operator775-"+version+"-cp312-none-linux_x86_64.whl";
 need(exported.wheel.path===scope+"/wheel-export/"+wheelName&&exported.wheel.bytes===29715231&&exported.wheel.sha256==="47d586578035cc1fcaba10986f5fce14cd6b1c27592a5e34d9fcf656471d21a7","wheel: exact reported local complete archive identity");
 const members=exported.members,expectedNames=["BUNDLE.json","ORIGIN.json","__init__.py","_client.py","_runtime.py","bin/heptatorch"].map(x=>prefix+x).concat(Object.keys(B.client14).map(x=>prefix+"client14/"+x),["METADATA","WHEEL","RECORD","licenses/LICENSE","licenses/NOTICE"].map(x=>dist+"/"+x)).sort();
 need(Object.keys(members).length===25&&same(Object.keys(members).sort(),expectedNames),"wheel: all25 original complete member identities");
 for(const [name,p] of Object.entries(B.client14))need(same(members[prefix+"client14/"+name],p),"wheel: original complete client member "+name);
 byIdentity(members[prefix+"bin/heptatorch"],image);byIdentity(members[prefix+"BUNDLE.json"],exported.manifest);byIdentity(members[prefix+"ORIGIN.json"],exported.origin_readback);
 const loaderPaths={"__init__.py":W.programs.wheel_init,"_runtime.py":W.programs.wheel_runtime,"_client.py":I.source_programs.find(x=>x.name==="_client.py").pin};
 for(const [name,p] of Object.entries(loaderPaths))byIdentity(members[prefix+name],p);
 for(const name of ["LICENSE","NOTICE"]){const p=W.files.find(x=>x.path===name);byIdentity(members[dist+"/licenses/"+name],p);}
 need(pip.version==="1"&&pip.install.length===1&&pip.install[0].requested===true&&pip.install[0].is_direct===true&&pip.install[0].is_yanked===false,"wheel: single actual local pip installation");
 const pipRow=pip.install[0],uri="file://"+exported.wheel.path.replace(/\+/g,"%2B");
 need(pipRow.download_info.url===uri&&pipRow.download_info.archive_info.hashes.sha256===exported.wheel.sha256&&pipRow.download_info.archive_info.hash==="sha256="+exported.wheel.sha256&&pipRow.metadata.name==="heptatorch-operator775"&&pipRow.metadata.version===version&&!("requires_dist" in pipRow.metadata),"wheel: full pip origin exact wheel and no declared dependencies");
 const venv=scope+"/wheel-venv",python=venv+"/bin/python3.12",site=venv+"/lib/python3.12/site-packages";
 need(same(json("stage-venv-runner.json").argv,["/usr/bin/python3.12","-I","-B","-m","venv","--copies",venv]),"wheel: actual fresh copied venv invocation");
 need(same(json("stage-offline-pip-runner.json").argv,[python,"-I","-B","-m","pip","--isolated","--disable-pip-version-check","--no-cache-dir","install","--no-index","--no-deps","--no-compile","--report",scope+"/pip-install.json",exported.wheel.path]),"wheel: exact original offline pip command");
 const config=whole("wheel-venv-configuration").text;
 need(config.includes("include-system-site-packages = false\n")&&config.includes("command = /usr/bin/python3.12 -m venv --copies "+venv+"\n"),"wheel: actual no-system-site copied venv configuration");
 need(inspectValue.status==="PASS_COMPLETE_OFFLINE_INSTALLED_OPERATOR775_WHEEL"&&inspectValue.profile===I.expected_scope.profile&&inspectValue.venv===venv&&inspectValue.installation===site&&inspectValue.base_prefix==="/usr"&&inspectValue.interpreter.path===python&&inspectValue.imported_from_fresh_venv===true,"wheel: actual fresh installed interpreter and public reader");
 binding("wheel-venv-configuration",inspectValue.venv_config);binding("wheel-export-report",inspectValue.export_report);binding("offline-pip-report",inspectValue.pip_report);
 need(same(inspectValue.pip_report.value,pip)&&same(inspectValue.original_wheel_members,members),"wheel: complete original pip and archive member records retained");
 byIdentity(inspectValue.interpreter,report.interpreter);
 const installed=inspectValue.installed_files;
 const extras=["INSTALLER","REQUESTED","direct_url.json"].map(x=>dist+"/"+x).sort();
 need(Object.keys(installed).length===28&&same(Object.keys(installed).sort(),[...expectedNames,...extras].sort()),"wheel: exact original25 plus pip3 installed inventory");
 for(const name of expectedNames)if(name!==dist+"/RECORD")need(same(installed[name],members[name]),"wheel: whole installed identity equals original member "+name);
 need(!same(installed[dist+"/RECORD"],members[dist+"/RECORD"])&&same(installed[dist+"/INSTALLER"],H.identity("pip\n"))&&same(installed[dist+"/REQUESTED"],H.identity("")),"wheel: expected installed RECORD rewrite and pip marker identities");
 const bundled=inspectValue.public_bundle_readback;
 need(bundled.status==="PASS_COMPLETE_INSTALLED_OPERATOR775_CONTENTS_ONLY"&&bundled.package_root===site+"/heptatorch_bundled"&&bundled.client_root===site+"/heptatorch_bundled/client14"&&bundled.client_files===14&&same(bundled.source_runtime,runtime),"wheel: original public full bundle content reader");
 byIdentity(bundled.binary,image);byIdentity(bundled.manifest,exported.manifest);byIdentity(bundled.origin_readback,exported.origin_readback);
 need(bundled.binary.path===site+"/heptatorch_bundled/bin/heptatorch"&&same(bundled.qualification,exported.qualification),"wheel: real relocated native location and unchanged limited qualification");
 for(const [name,p] of Object.entries(bundled.complete_members))need(same(p,members[prefix+name]),"wheel: original public complete member identity "+name);
 need(Object.keys(bundled.complete_members).length===19,"wheel: public member census excluding own manifest");
 need(same(whole("wheel-inspection-report").bytes,whole("wheel-readback-report").bytes)&&same(inspectValue,readback),"wheel: fresh after-smoke full inspection byte equality");
 for(const k of ["actual_Torch_execution","full_PyTorch_qualification","native_numeric_qualification","historical_qualification_transferred"])need(inspectValue[k]===false,"scope: inspection remains content-only "+k);
 need(inspectValue.actual_native_processes_started===0&&inspectValue.actual_wheel_installation===true&&inspectValue.original_profile_qualification_unchanged===true,"scope: inspection did not claim native execution");
 const extract=(raw,name)=>{const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"source: complete function "+name);const tail=raw.slice(m.index),end=/\n(?:def |class |if __name__)/.exec(tail);return end?tail.slice(0,end.index+1):tail;};
 for(const name of ["need","identity","error_record","write_json","read_transport","run_case"])need(extract(sources.functional,name)===extract(sources.wheel_functional,name),"source: base and wheel original complete function identical "+name);
 const caseLiteral=s=>s.slice(s.indexOf("CASES = ("),s.indexOf("TRACE_FILES ="));
 need(caseLiteral(sources.functional)===caseLiteral(sources.wheel_functional),"source: full three-case source population identical");
 const expected=[
  {name:"f32_square_sum_default_backward",dtype:"float32",format:"f",values:[2],loss:4,gradient:[4],selected:false,frames:33,backward:57},
  {name:"f64_square_sum_default_backward",dtype:"float64",format:"d",values:[1.5,-2],loss:6.25,gradient:[3,-4],selected:false,frames:40,backward:58},
  {name:"f32_square_sum_selected_leaf_backward",dtype:"float32",format:"f",values:[-3,0,2],loss:13,gradient:[-6,0,4],selected:true,frames:38,backward:142}
 ];
 const floatHex=(values,width)=>{const out=new Uint8Array(values.length*width),view=new DataView(out.buffer);values.forEach((x,i)=>width===4?view.setFloat32(i*width,x,true):view.setFloat64(i*width,x,true));return Array.from(out,x=>x.toString(16).padStart(2,"0")).join("");};
 const pyRepr=x=>Number.isInteger(x)?String(x)+".0":String(x);
 const decodedFrames={},caseResults=[],distinctPids=[];
 for(const prefixName of ["","wheel-"]){
  const fn=prefixName?"wheel-functional-report":"functional-report",f=json(fn),status=prefixName?"PASS_BUNDLED_PROFILE_FUNCTIONAL_SMOKE":"PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE";
  need(f.status===status&&f.passed_cases===3&&f.native_processes_observed===3&&f.cases.length===3&&same(f.expected_case_names,expected.map(x=>x.name))&&f.complete_trace_readback===true&&f.profile_context_closed_normally===true&&f.original_profile_qualification_unchanged===true&&f.error===null,"smoke: complete original three-case group "+fn);
  need(same(f.profile_qualification_before,f.profile_qualification_after)&&f.actual_Torch_execution===false&&f.full_PyTorch_qualification===false&&f.complete_native_workload_qualification===false&&f.source506_qualification===false&&f.new_protocol_test_cases===false&&f.new_memory_stress_cases===false,"scope: original finite public example boundary "+fn);

  byIdentity(f.profile_binary,image);
  const programPin=prefixName?W.programs.wheel_functional:W.programs.functional;
  const loaderPin=prefixName?W.programs.wheel_init:W.files.find(x=>x.path==="tools/current_operator_profile_v1/python/heptatorch_profiles/__init__.py");
  need(f.program.path===repository+"/"+programPin.path&&same(small(f.program),small(programPin)),"smoke: actual whole original worker identity "+fn);
  need(f.loader.path===(prefixName?site+"/heptatorch_bundled/__init__.py":scope+"/installation/heptatorch_profiles/__init__.py")&&same(small(f.loader),small(loaderPin)),"smoke: actual original installed public loader "+fn);

  need(f.profile_binary.path===(prefixName?bundled.binary.path:oldBinary.path)&&f.installation===(prefixName?site:scope+"/installation"),"smoke: original or installed image path "+fn);
  for(let j=0;j<3;j++){
   const spec=expected[j],name=prefixName+spec.name,r=whole(name+"-case"),v=r.value,transport=json(name+"-transport");
   const fixed=Object.fromEntries(Object.entries(spec).filter(([k])=>!["frames","backward"].includes(k)));
   need(v.name===spec.name&&same(v.expected,fixed)&&v.status==="PASS"&&v.error===null&&same(v.retention_errors,[])&&v.session_closed_after_context===true&&allTrue(v.checks)&&allTrue(v.transport.checks),"smoke: entire original case and checks "+name);
   const parent=f.cases[j],parentOriginal=Object.fromEntries(Object.entries(parent).filter(([k])=>k!=="complete_case_report"));
   const caseDirectory=scope+(prefixName?"/wheel-functional/":"/functional/")+spec.name;
   need(parent.complete_case_report.path===caseDirectory+"/case.json"&&v.transport.original_transport.path===caseDirectory+"/native/transport.json","smoke: exact distinct original evidence directories "+name);

   need(same(parentOriginal,v)&&same(small(parent.complete_case_report),small(r.identity)),"smoke: complete per-case report embedded without alteration "+name);
   need(same(v.binary_before,small(image))&&same(v.transport.original_report,transport)&&same(small(v.transport.original_transport),small(whole(name+"-transport").identity)),"smoke: complete original native transport binding "+name);
   need(transport.pid===v.pid&&Number.isInteger(v.pid)&&v.pid>0&&transport.process_stopped===true&&transport.exit_code===0&&transport.clean_eof===true&&transport.error===null&&same(transport.cleanup_errors,[])&&transport.automatic_request_retry===false&&transport.attempted_frames===spec.frames&&transport.completed_frames===spec.frames,"smoke: actual native PID clean stop and exact frame population "+name);
   need(same(transport.binary_before,small(image))&&same(transport.binary_after,small(image)),"smoke: same whole native identity before and after "+name);
   distinctPids.push(v.pid);
   const mapping={"requests.frames.bin":"requests.frames.bin","responses.frames.bin":"responses.frames.bin","frames.jsonl":"frames.jsonl","stderr.bin":"stderr","stdout-after-responses.bin":"stdout_after_responses"};
   for(const [filename,field] of Object.entries(mapping)){const body=whole(name+"-"+filename);need(same(small(body.identity),transport[field])&&same(small(body.identity),v.transport.complete_trace_files[filename]),"smoke: whole original stream cross-bound "+name+"/"+filename);}
   need(whole(name+"-stderr.bin").identity.bytes===0&&whole(name+"-stdout-after-responses.bin").identity.bytes===0,"smoke: no omitted error or stdout tail "+name);
   const width=spec.dtype==="float64"?8:4,code=width===8?"4":"0",lossHex=floatHex([spec.loss],width),gradHex=floatHex(spec.gradient,width);
   const observation={backward_returned_none:true,gradient_bytes_hex:gradHex,gradient_dtype:spec.dtype,gradient_present:true,gradient_shape:[spec.values.length],gradient_values_repr:"["+spec.gradient.map(pyRepr).join(", ")+"]",loss_bytes_hex:lossHex,loss_dtype:spec.dtype,loss_item_repr:pyRepr(spec.loss),loss_shape:[]};
   need(same(v.observed,observation)&&spec.values.reduce((a,x)=>a+x*x,0)===spec.loss&&same(spec.values.map(x=>2*x),spec.gradient),"smoke: exact finite mathematical values metadata and original bytes "+name);
   const frames=inspect(whole(name+"-requests.frames.bin").bytes,whole(name+"-responses.frames.bin").bytes,whole(name+"-frames.jsonl").text,H);
   need(frames.frames===spec.frames,"frames: all original complete frames "+name);
   decodedFrames[name]=frames;
   const flat=frames.records.flatMap(x=>x.rows.map((row,k)=>({frame:x.frame,command:x.commands[k],row})));
   const created=flat.filter(x=>x.command[0]==="97"),square=flat.filter(x=>x.command[0]==="3"),sumRows=flat.filter(x=>["4","20"].includes(x.command[0]));
   need(created.length===1&&square.length===1&&sumRows.length===1,"frames: exactly existing constructor square sum "+name);
   const inputHandle=created[0].row.value,squared=square[0].row.value,lossHandle=sumRows[0].row.value;
   need(created[0].command[1]===code&&square[0].command[1]==="16"&&square[0].command[2]===inputHandle&&sumRows[0].command[2]===squared,"frames: original native operations and result chain "+name);
   need(width===8?same(sumRows[0].command.slice(0,5),["20","274",squared,"17","0"]):same(sumRows[0].command.slice(0,3),["4","7",squared]),"frames: exact dtype-specific original sum route "+name);
   const g=flat.filter(x=>x.command[0]==="91");need(g.length===1&&g[0].command[1]===inputHandle&&g[0].row.value!=="0","frames: actual public leaf gradient result "+name);const gradHandle=g[0].row.value;
   const back=flat.filter(x=>["57","58","142"].includes(x.command[0]));
   need(back.length===1&&back[0].command[0]===String(spec.backward)&&back[0].command[1]===lossHandle,"frames: exact ordinary backward channel "+name);
   if(spec.backward===142)need(same(back[0].command,["142",lossHandle,"0",inputHandle,"0","1","0","1"])&&back[0].row.value==="0"&&back[0].row.payload_bytes===0,"frames: exact selected single-leaf mode1 "+name);
   else need(same(back[0].command,[String(spec.backward),lossHandle,"0","0","0","0","0","0"]),"frames: default seed and retain normalization "+name);
   if(spec.backward===58)need(back[0].row.value==="0"&&same(back[0].row.payload_u64,["0","3","1","0"]),"frames: original complete partial-success four words "+name);
   if(spec.backward===57)need(back[0].row.value==="1"&&back[0].row.payload_bytes===0,"frames: original atomic backward success "+name);
   const values=flat.filter(x=>x.command[0]==="98");
   need(values.length===4&&values.filter(x=>x.command[1]===lossHandle).length===2&&values.filter(x=>x.command[1]===gradHandle).length===2,"frames: all four original complete public value observations "+name);
   for(const x of values){const loss=x.command[1]===lossHandle;need(x.command[2]==="0"&&x.command[3]===String(loss?1:spec.gradient.length)&&x.row.value===x.command[3]&&x.row.payload_hex===(loss?lossHex:gradHex),"frames: full actual loss or gradient payload "+name+"/"+x.frame);}
   const metadata=[];
   for(const x of flat.filter(x=>x.command[0]==="13")){
    const words=x.row.payload_u64,handle=x.command[1],isLoss=handle===lossHandle,isGrad=handle===gradHandle,count=isLoss?1:spec.values.length,rank=isLoss?0:1;
    need(x.row.value===handle&&words.length===16&&words[0]===String(rank)&&words[1]===String(count)&&words[2]===(isGrad?"0":"1")&&words[13]==="0"&&words[14]==="0"&&words[15]===String(count*width),"frames: full metadata count dtype-width version offset extent "+name+"/"+x.frame);
    need(rank===0?words.slice(3,11).every(v=>v==="0"):words[3]===String(count)&&words[7]==="1"&&words.slice(4,7).every(v=>v==="0")&&words.slice(8,11).every(v=>v==="0"),"frames: full original shape and stride words "+name+"/"+x.frame);
    metadata.push({frame:x.frame,handle,words});
   }
   for(const x of flat.filter(x=>x.command[0]==="96")){
    const w=x.row.payload_u64,leaf=x.command[1]===gradHandle||x.command[1]===inputHandle;
    need(x.row.value===code&&w[0]===code&&w[1]===String(width)&&BigInt(w[2])>0n&&w[3]===(leaf?"1":"0"),"frames: actual complete dtype incarnation leaf metadata "+name+"/"+x.frame);
    need(x.command[2]==="6"?w.length===5&&w[4]==="0":x.command[2]==="0"&&w.length===4,"frames: original physical or ordinary dtype metadata extent "+name+"/"+x.frame);
   }
   const requestBytes=Uint8Array.from(whole(name+"-requests.frames.bin").bytes),creatorFrame=frames.records.find(x=>x.frame===created[0].frame);
   const body=requestBytes.slice(creatorFrame.request_offset+16,creatorFrame.request_offset+creatorFrame.request.bytes);
   const wordAt=o=>{let z=0n;for(let a=7;a>=0;a--)z=z*256n+BigInt(body[o+a]);return z.toString();};
   const configAt=Number(created[0].command[2]),configWords=Array.from({length:8},(_,k)=>wordAt(configAt+8*k)),inputAt=Number(configWords[6]);
   need(same(configWords,["1","1",String(spec.values.length),"0","0","0",String(160),String(spec.values.length*width)])&&Array.from(body.slice(inputAt),x=>x.toString(16).padStart(2,"0")).join("")===floatHex(spec.values,width),"frames: entire existing literal shape and input data "+name);
   caseResults.push({role:name+"-case",report:r.identity,pid:v.pid,expected:v.expected,observed:v.observed,actual_backward_opcode:spec.backward,complete_transport:whole(name+"-transport").identity,transport,checks:v.checks,transport_checks:v.transport.checks,exact_metadata:metadata,all_frames:frames.frames,binary_identity_before_after:small(image)});
  }
 }
 need(new Set(distinctPids).size===6,"smoke: all six actual native process PIDs are distinct");
 const pairs=[];
 for(const spec of expected)for(const suffix of ["requests.frames.bin","responses.frames.bin","frames.jsonl"]){const a=whole(spec.name+"-"+suffix),b=whole("wheel-"+spec.name+"-"+suffix);need(same(a.bytes,b.bytes)&&same(a.identity,b.identity),"pairs: complete base/fresh bytes identical "+spec.name+"/"+suffix);pairs.push({case:spec.name,stream:suffix,identity:a.identity,whole_byte_equality:true});}
 for(const spec of expected)need(same(json(spec.name+"-case").observed,json("wheel-"+spec.name+"-case").observed),"pairs: all finite observed values and metadata equal "+spec.name);
 const allFrames=Object.values(decodedFrames).reduce((n,x)=>n+x.frames,0);
 need(allFrames===222,"frames: exactly222 actual original frame pairs");
 const inventory=D.roles.map(x=>({role:x.role,path:scope+"/"+W.emission_roles.find(y=>y.role===x.role).path,kind:x.kind,identity:x.kind==="COMPLETE"?x.identity:x.kind==="INDEX_ONLY"?x.header.fact.identity:null,complete_bytes_available:x.kind==="COMPLETE",encoding:x.kind==="COMPLETE"?(x.binary?"binary":"UTF8"):null}));
 return {
  schema:"heptatorch.actual-wheel.independent-observed-finding.v1",
  status:"PASS_INDEPENDENT_SAVED_ORIGINAL775_WHEEL_OBSERVATIONS",
  review_mode:I.review_mode,original_run:I.original_run,
  actual_run_metadata:{run_status:intent.run_metadata.status,run_conclusion:intent.run_metadata.conclusion,job_status:intent.job_metadata.status,job_conclusion:intent.job_metadata.conclusion,recorded_steps:intent.job_metadata.steps.map(x=>({name:x.name,number:x.number,status:x.status,conclusion:x.conclusion}))},
  terminal:{identity:I.terminal,parts:T.parts,packets:D.packet_count,role_counts:D.counts,whole_UTF8:115,whole_binary:12,complete_decoded_bytes:D.roles.filter(x=>x.kind==="COMPLETE").reduce((s,x)=>s+x.identity.bytes,0)},
  whole_fixed_inputs:physical,whole_fixed_input_count:physical.length,whole_fixed_input_bytes:physical.reduce((s,x)=>s+x.bytes,0),
  complete_emission_inventory:inventory,index_only_boundaries:indexed,success_absent_failure_roles:missing,
  check_count:checkCount,checks_by_category:checks,
  original_context:context,preflight:{report:whole("preflight-report-json").identity,files:84,compiled_python:41,complete_file_bytes:18817939,all_original_reported_input_identities_cross_checked:true,peer_independently_read_all84_runtime_bodies:false},
  original_workflow:{report:whole("workflow-report-json").identity,summary:whole("workflow-summary").identity,phase_order:phases,caps:W.phase_seconds,serial_phase_seconds:10200,workflow_seconds:10620,step_minutes:179,job_minutes:220,observed_phase_elapsed_seconds:report.phases.reduce((n,p)=>n+p.terminal.value.elapsed_seconds,0),all_eleven_complete_final_stopped_readbacks_equal:true},
  all_complete_original_supervisor_receipts:stopped,original_recovery:{report:whole("recovery-report").identity,driver:whole("recovery-driver-readback").identity,status:recovery.status},
  original_cold_builds:cold,
  package_observations:{wheel:exported.wheel,binary:image,source_runtime:runtime,profile:I.expected_scope.profile,original_whole25_member_identities:members,installed_whole28_file_identities:installed,pip_created_members:extras,original_RECORD:members[dist+"/RECORD"],installed_RECORD:installed[dist+"/RECORD"],complete_client14:exported.complete_client14,export_report:whole("wheel-export-report").identity,full_original_inspection_report:whole("wheel-inspection-report").identity,fresh_full_readback_report:whole("wheel-readback-report").identity,inspection_and_readback_byte_equal:true,pip_report:whole("offline-pip-report").identity,offline_pip_argv:json("stage-offline-pip-runner.json").argv,venv_argv:json("stage-venv-runner.json").argv,venv_configuration:whole("wheel-venv-configuration").text,local_wheel_direct_body_available_to_peer:false,installed_MEMBER_bodies_available_to_peer:false,original_inspector_whole_member_and_RECORD_checks_preserved:true},
  six_complete_case_observations:caseResults,complete_decoded_frames:decodedFrames,paired_complete_streams:pairs,
  precise_scope:{actual_native_processes:6,actual_complete_frames:222,base_cases:3,fresh_wheel_cases:3,actual_native_processes_started_by_this_review:0,CPython_or_HIA_executed_by_this_review:false,new_tests_or_inputs:false,original_Torch_execution:false,reference:"Only original exact finite sum-of-squares values and gradients.",whole_PyTorch_qualification:false,integrated_profile_qualification:false,F64_private_leaf_fix_qualification:false,Heaviside_or_power_qualification:false,original506_SOURCE_population_reexecuted:false,full_backward28_46_or_inputs35_48_population_executed_here:false,original_qualification_flags_not_promoted:true,all_eight_Owner_tables_zero_was_not_a_smoke_observation:true},
  limitations:["This peer reads only previously sealed Git blobs. It performs no new log or artifact request and starts no native, Python, build, installation or protocol process.","The three INDEX_ONLY source/profile/install readbacks have no complete body in the saved terminal; no body or field is reconstructed.","The ZIP, binary image, installed members and cold object bodies are bound by the complete original producer/inspection reports. Their bytes were not independently downloaded by this peer.","All seventeen original supervisor receipts, six native transport reports and all222 complete native request/response frames are directly decoded and checked. Current-host PID inspection is not repeated.","This observed success is confined to the original775ed source and original14 client package and the three original examples before and after installation. It does not migrate later integrated, F64-private-leaf, Heaviside, power, full-SOURCE or full-PyTorch qualification.","Unsafe-size metadata integers in the original JSON are retained through exact original byte identities; native u64 words are decoded with BigInt and emitted as decimal strings."],
  no_ref_write:true,no_actions_log_or_artifact_fetch:true
 };
}
