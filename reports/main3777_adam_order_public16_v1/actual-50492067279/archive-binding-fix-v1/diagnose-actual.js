function diagnoseAdam16Actual50492067279(input,U){
 const checks=[],need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error("Adam16 actual log diagnosis: "+label);};
 const pinEq=(a,b)=>a?.bytes===b?.bytes&&a?.sha256===b?.sha256;
 const run=JSON.parse(input.run),jobs=JSON.parse(input.jobs),arts=JSON.parse(input.artifacts),contract=JSON.parse(input.contract),cases=JSON.parse(input.cases);
 need(run.id===50492067279&&run.head_sha==="b8019f2040c0902b457d20ef266fa64ae16a77cf"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","complete original failed run");
 need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===155796647099&&jobs.jobs[0].run_attempt===1&&jobs.jobs[0].head_sha===run.head_sha&&jobs.jobs[0].conclusion==="failure","complete original failed job");
 need(pinEq(U.identity(input.log),{bytes:3143128,sha256:"18292c917a4cc4e408b1f5b43205f444a277dd668786d1b0ec6a6c0d13fd2c11"}),"whole original job log bytes");
 need(pinEq(U.identity(input.cases),contract.files["cases.json"]),"whole unchanged original case fixture");
 const rows=[],status=[],chunks=[],errors=[];let byteOffset=0;
 for(const [i,line]of input.log.split("\n").entries()){
  const at=line.indexOf("{");
  if(at>=0){try{
   const value=JSON.parse(line.slice(at));
   if(value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK")chunks.push({member:value.original_member,role:value.role,chunk_index:value.chunk_index,chunk_count:value.chunk_count,identity:value.complete_identity});
   else if(Number.isInteger(value.index)&&typeof value.name==="string"&&["PASS_PUBLIC_NATIVE_OBSERVATION","FAIL"].includes(value.status))rows.push({line:i+1,utf8_byte_offset:byteOffset,complete_original_line:line,value});
   else if(["FAIL_PUBLIC_NATIVE","FAIL_RETAINED","INCOMPLETE_OR_FAILED"].includes(value.status))status.push({line:i+1,utf8_byte_offset:byteOffset,complete_original_line:line,value});
  }catch{}}
  if(/Traceback|ValueError|##\[error\]/.test(line)&&!line.includes("COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"))errors.push({line:i+1,complete_original_line:line});
  byteOffset+=U.utf8(line+"\n").length;
 }
 need(rows.length===32&&cases.cases.length===16,"two complete16-case stdout populations");
 const sides=[];
 for(let j=0;j<2;j++){
  const side=j===0?"a":"b",part=rows.slice(j*16,j*16+16),declared=cases.cases;
  for(let i=0;i<16;i++)need(part[i].value.index===i&&part[i].value.name===declared[i].name,"complete original "+side+" case ordinal/name "+i);
  const pass=part.filter(r=>r.value.status==="PASS_PUBLIC_NATIVE_OBSERVATION"),fail=part.filter(r=>r.value.status==="FAIL");
  need(JSON.stringify(pass.map(r=>r.value.index))===JSON.stringify([0,4,8,12])&&fail.length===12,"actual "+side+" four observation successes and12 failures");
  need(pass.every(r=>r.value.name.endsWith("_f32_f32_f32"))&&fail.every(r=>r.value.name.includes("f64")),"actual "+side+" complete stdout dtype labels");
  const observation=status.filter(r=>r.value.status==="FAIL_PUBLIC_NATIVE")[j],wrapper=status.filter(r=>r.value.status==="FAIL_RETAINED")[j];
  need(observation&&wrapper&&observation.line>part.at(-1).line&&wrapper.line>observation.line,"actual "+side+" observer failure precedes wrapper refusal");
  need(JSON.stringify(observation.value.failed_cases)===JSON.stringify(fail.map(r=>r.value.name)),"entire actual "+side+" failed-case list");
  const reported={snapshots:part.reduce((n,r)=>n+r.value.snapshots,0),frames:part.reduce((n,r)=>n+r.value.frames,0)};
  need(reported.snapshots===1030&&reported.frames===4994&&observation.value.snapshots===reported.snapshots&&observation.value.frames===reported.frames,"all reported actual "+side+" counts agree with the individual stdout rows");
  need(wrapper.value.error.includes("/"+side+"/source/native/run_native.py")&&wrapper.value.error.includes("complete unchanged original native observation terminal predicates"),"complete actual "+side+" wrapper traceback retained");
  sides.push({side,complete_case_status_stdout_records:part,passed_observation_indices:pass.map(r=>r.value.index),
   failed_observation_indices:fail.map(r=>r.value.index),complete_native_observer_summary:observation,
   complete_later_wrapper_refusal:wrapper,reported_snapshot_and_frame_counts:reported,
   individual_case_reports_received:false,raw_case_frames_received:false,actual_pure_reference_comparison_received:false});
 }
 need(chunks.length===250&&new Set(chunks.map(c=>c.member)).size===103,"full log exported stream metadata census");
 need(chunks.every(c=>!c.member.includes("adam16-application")&&!c.member.includes("applications/")),"no application case stream in the exact exported member list");
 const actualArchive=input.archive.match(/^BINDING=(\{[^\n]+\})$/m);need(!!actualArchive,"whole direct archive source binding");
 const stale=JSON.parse(actualArchive[1]),current=U.identity(input.build_admission);
 need(stale.bytes===12073&&stale.sha256==="41cd89298493c6cb83bd9d8f5d6e8ab22eb7e41bca9e279f6445f667377887c1","exact stale archive consumer");
 need(current.bytes===13308&&current.sha256==="3f2a34d73fabcbb436594ab67ef9bdae623036e9c45fbbdc145592bff0d64fbe"&&!pinEq(stale,current),"actual complete current reader differs from stale consumer");
 need(input.log.includes('archive.py", line 37, in main')&&input.log.includes('ValueError: entire current build reader'),"actual archive refusal is the exact direct pin check");
 need(input.archive.indexOf('raise ValueError("entire current build reader")')<input.archive.indexOf("output.mkdir(parents=True,exist_ok=False)"),"actual refusal precedes any application archive output construction");
 need(arts.total_count===1&&arts.artifacts.length===1&&arts.artifacts[0].id===17313096223&&arts.artifacts[0].name==="hia-main3777-adam-order-50492067279-1","official only native artifact and no application artifact");
 need(arts.artifacts[0].size_in_bytes===120784016&&arts.artifacts[0].digest==="sha256:269d7eedc36c00257d6d39b0daad194a2ab421501f00c29eec53cdaa6a1661ad","entire finalized native artifact identity");
 need(input.controller.includes("not output.is_relative_to(gate)")&&input.controller.includes('report["sides"][side]=result')&&input.native_archive.includes("names = files_below(root)"),"source evidence roots are separate and native archive walks only its own root");
 const final=status.filter(x=>x.value.status==="INCOMPLETE_OR_FAILED");need(final.length===1&&final[0].value.qualification==="HOLD"&&final[0].value.native_case_processes_actual===null,"complete actual final application HOLD and unknown successful-process count");
 return {schema:"heptatorch.main3777-adam16.actual50492067279.complete-log-diagnosis.v1",
 status:"PASS_COMPLETE_ORIGINAL_FAILURE_LOG_DIAGNOSIS_ONLY",checks:checks.length,complete_checks:checks,
 original_run:50492067279,original_job:155796647099,original_head:run.head_sha,original_attempt:1,
 official_run:U.identity(input.run),official_jobs:U.identity(input.jobs),official_artifacts:U.identity(input.artifacts),complete_log:U.identity(input.log),
 complete_sides:sides,first_reported_case_failure:rows[1],complete_final_application_outcome:final[0],
 complete_logged_errors:errors,complete_exported_stream_members:[...new Set(chunks.map(c=>c.member))],
 log_chunk_metadata_count:chunks.length,complete_stream_metadata_count:103,inner_streams_decoded:false,
 archive_binding_mismatch:{stale_expected:stale,complete_current_reader:current,whole_reader_sha_matches_contract:pinEq(current,contract.files["build_admission.py"]),actual_message:"entire current build reader"},
 native_TAR_downloaded:false,original_case_copies_in_native_TAR:"NOT_INDEPENDENTLY_OBSERVED; full source walks the separate native root only",
 case_internal_failure_reason:"UNKNOWN_WITHOUT_ORIGINAL_CASE_REPORTS_AND_WIRE",
 original_numeric_failure_not_inferred:true,original_failures_reclassified:false,
 numeric_HIA_changed:false,original16_fixtures_changed:false,new_native_or_Torch_executed:false,
 qualification:"FAILED_ORIGINAL_APPLICATION_PRESERVED; CASE_SEMANTICS_HOLD"};
}
