function verify(A,B){
 function need(v,m){if(!v)throw Error(m);}
 function obj(n){return JSON.parse(A.files[n]);}
 function pin(n){return B.pin(A.files[n]);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 for(const [name,row] of Object.entries(A.expected)){const p=pin(name);need(p.bytes===row.bytes&&p.sha256===row.sha256,"entire actual file "+name);}
 const R=obj("operator/RECEIPT.json"),F=obj("operator/FINAL_REPORT.json"),H=obj("operator/HANDOFF.json"),U=obj("operator/UNIT_AFTER.json"),C=obj("native/NEW_EXECUTION_CONTRACT.json"),I=obj("operator/ALL_ARTIFACTS.json");
 need(F.status==="FAIL_LOCAL_TASK_PREPARATION_OR_SUPERVISION"&&F.error==="actual service exited consistently"&&F.actual_exit_code===1,"recorded failure retained");
 need(H.status===F.status&&H.new318_qualification===null&&F.new318_qualification===null,"qualification remains null");
 need(R.timeout_seconds===1200&&R.memory_max_bytes===4294967296&&R.supervisor_timeout===false&&R.output_complete===true&&R.error===null&&R.exit_code===1,"original service authority");
 const unit=Object.fromEntries(U.stdout.trimEnd().split("\n").map(s=>{const i=s.indexOf("=");return[s.slice(0,i),s.slice(i+1)];}));
 need(U.exit_code===0&&unit.Result==="timeout"&&unit.ExecMainCode==="2"&&unit.ExecMainStatus==="15"&&unit.MainPID==="0"&&unit.RuntimeMaxUSec==="20min"&&unit.MemoryMax==="4294967296","actual systemd deadline");
 need(C.selected_population===3043&&C.reference_population===3043&&C.timeout_seconds===1200&&C.memory_max_bytes===4294967296&&C.unchanged_original_functions_and_classes===13&&C.whole_original_numerical_tail_equal===true,"original population and whole callable contract");
 need(A.files["native/REQUEST.raw.json"]===A.files["operator/stdin.bin"],"actual whole request equals actual stdin");
 need(Object.keys(I.files).length===14,"actual inventory cardinality");
 for(const [name,row] of Object.entries(I.files)){const p=pin("operator/"+name);need(p.bytes===row.bytes&&p.sha256===row.sha256,"entire inventoried operator file "+name);}
 const stdout=A.files["operator/stdout.log"].trimEnd().split("\n").map(s=>JSON.parse(s));
 need(stdout.length===3,"three completed batch lines");
 for(let i=0;i<3;i++)need(stdout[i].stage==="batch_complete"&&stdout[i].batch===i+1&&stdout[i].observed===(i+1)*128&&stdout[i].matched===(i+1)*128&&stdout[i].mismatched===0&&Object.keys(stdout[i]).sort().join(",")==="batch,matched,mismatched,observed,stage","exact completed stdout batch "+i);
 const times=A.files["operator/OBSERVED_CGROUP.json"].match(/"observed_time_ns"\s*:\s*([0-9]+)/g);
 need(times&&times.length===1,"one original timestamp lexeme");
 const observed=times[0].match(/([0-9]+)$/)[1],t0=BigInt(observed);
 function since(ns){const d=BigInt(ns)-t0;need(d>=0n,"nonnegative observation interval");return String(d/1000000000n)+"."+String(d%1000000000n).padStart(9,"0");}
 const transports=[],owner=[];
 const expectedFrames=[137645,137265,136939,137647];
 for(let b=0;b<4;b++){
  const rows=[];
  for(const role of (b<3?["native","replay"]:["native"])){
   const name="native/batches/"+String(b).padStart(4,"0")+"/"+role+"/transport.json",x=obj(name);
   need(x.attempted_frames===expectedFrames[b]&&x.completed_frames===expectedFrames[b]&&x.exit_code===0&&x.clean_eof===true&&x.process_stopped===true&&x.error===null&&same(x.cleanup_errors,[])&&x.automatic_request_retry===false,"complete recorded transport "+name);
   need(x.stderr.bytes===0&&x.stdout_after_responses.bytes===0,"clean complete transport "+name);
   need(Object.keys(x.binary_before).sort().join(",")==="bytes,sha256"&&Object.keys(x.binary_after).sort().join(",")==="bytes,sha256"&&x.binary_before.bytes===C.native.bytes&&x.binary_before.sha256===C.native.sha256&&x.binary_after.bytes===C.native.bytes&&x.binary_after.sha256===C.native.sha256,"actual native whole identity "+name);
   const record={name,...pin(name),version:A.versions[name],batch:b,role,frames:x.completed_frames,mtime_ns:A.versions[name].split(":")[3],seconds_since_observer:since(A.versions[name].split(":")[3]),frames_jsonl:x["frames.jsonl"],requests:x["requests.frames.bin"],responses:x["responses.frames.bin"]};
   transports.push(record);rows.push(x);
  }
  if(b<3){
   for(const name of ["frames.jsonl","requests.frames.bin","responses.frames.bin"])need(same(rows[0][name],rows[1][name]),"entire captured/replayed file pin "+b+" "+name);
   const name="native/batches/"+String(b).padStart(4,"0")+"/replay/full-owner-replay.json",x=obj(name);
   need(x.status==="PASS"&&x.expected_reads===1282&&x.reads===1282&&x.records.length===1282,"complete owner replay population "+b);
   let total=0,min=Infinity,max=0,last=-1,previous=null;
   for(const r of x.records){need(r.equal===true&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&Number.isSafeInteger(r.frame)&&r.frame>=last&&r.frame<=expectedFrames[b]&&/^[0-9a-f]{64}$/.test(r.sha256),"whole owner replay row "+b);if(r.frame===last)need(same(r,previous),"repeated unchanged frame preserves the complete checkpoint");last=r.frame;previous=r;total+=r.bytes;min=Math.min(min,r.bytes);max=Math.max(max,r.bytes);}
   need(Number.isSafeInteger(total),"safe length sum");
   owner.push({name,...pin(name),records:x.records.length,all_records_equal:true,sum_whole_owner_read_bytes:total,minimum_owner_bytes:min,maximum_owner_bytes:max,first_record:x.records[0],last_record:x.records.at(-1)});
  }
 }
 need(A.missing_report_original_mcp.includes("FileNotFoundError")&&A.missing_report_original_mcp.includes("REPORT.json"),"original final report absence");
 return {schema:"r54.c8fd.original3043.matching-timeout-small-actual-verification.v1",status:"PASS_COMPLETE_SMALL_ACTUAL_ARCHIVE_OF_FAILED_RUN",native_execution_status:"TIMEOUT",complete_original3043_qualification:false,source_qualification_transferred:false,matched_cases_reported:384,mismatched_cases_reported:0,completed_batch_stdout:stdout,original_timeout_seconds:R.timeout_seconds,original_memory_max_bytes:R.memory_max_bytes,recorded_elapsed_seconds:R.elapsed_seconds,actual_systemd_result:unit,operator_inventory_files:14,operator_total_files_with_inventory_and_handoff:16,observed_time_ns_original_decimal:observed,file_mtime_intervals_are_metadata_not_precise_function_durations:true,transports,owner_replay:owner,full_native_report_absent:true,complete_partial_directory_archive_pending:true};
}
