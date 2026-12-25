const PINS={
  "capture": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1479/a568b0177024bcdc4e8347d92558da99a3df55b5/160117497156/capture.json",
    "blob_sha": "c8c1f915664de05074fc574fd93bdfd2c3cad7bf",
    "bytes": 8271,
    "sha256": "7d02860e88338b3f145bf06a64aadc3f2c23dd245566cd2935d2cc7589d8b79b"
  },
  "manifest": {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v1479/a568b0177024bcdc4e8347d92558da99a3df55b5/160117497156/complete-terminal.txt.complete-manifest.json",
    "blob_sha": "fef8334a0fc66d105bd77f8251423e695591735d",
    "bytes": 3132,
    "sha256": "bf7827d722b48839e5e14f39854c0427c752e3387cd5a79554621117d6ab9a1c"
  },
  "console": {
    "blob_sha": "530240b2e16903718fa0d9f3b27ac82278c58690",
    "bytes": 6160,
    "path": "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/decode_complete_console.js",
    "sha256": "7494f9a8de06d4a5ad8a1c657ae858261901ba52acc7dda97c556e0f3da7f6a6"
  },
  "gzip": {
    "blob_sha": "004596938dc3331a1357e644cb56e78acadb3e8a",
    "bytes": 10717,
    "path": "continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js",
    "sha256": "31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"
  },
  "strict": {
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js",
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "Q": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
    "bytes": 50659,
    "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
  },
  "QI": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
    "bytes": 289043,
    "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
  },
  "W": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "e05cc3d9d17113015b596d49b46fbae5711f6e29",
    "bytes": 43416,
    "sha256": "563c7cd74cd6ffb237a24bafc16671b4616b62a174668448b66d9b98e4a5d900"
  },
  "WI": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "ce40f9e37944883156245feaf2baf07e26260354",
    "bytes": 361258,
    "sha256": "0270dd4039d21a74cb965ddab719157ccf795d25a1bbbc9041570ae65fcdadf7"
  },
  "B": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py",
    "blob_sha": "9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36",
    "bytes": 26346,
    "sha256": "3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa"
  },
  "BI": {
    "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/input.json",
    "blob_sha": "fd69170cb6c7f1fe0836f079904e04a2698e4972",
    "bytes": 249076,
    "sha256": "7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4"
  },
  "utility": {
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
  },
  "emitter": {
    "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
    "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
    "bytes": 17618,
    "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
  }
};

function createObservedFailureReader() {
 const EXPECTED={run:51792683849,job:160117497156,head:"a568b0177024bcdc4e8347d92558da99a3df55b5",
   whole:77,index:17,missing:440,protocol_bytes:1998226,original_bytes:11813689};
 function stable(v){if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";return JSON.stringify(v);}
 function analyze(H,raws,terminal,decoded,reads){
  let checks=0;function need(ok,msg){checks++;if(!ok)throw Error("actual-4396-batch-timeout: "+msg);}
  function same(a,b,msg){need(stable(a)===stable(b),msg);}
  function three(x){return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
  const strict=Function(raws.strict+";return createStoppedDiagnosticSourceDecoder")()(H);
  const cap=strict.parseBody(raws.capture).value,manifest=strict.parseBody(raws.manifest).value;
  const WI=strict.parseBody(raws.WI).value,QI=strict.parseBody(raws.QI).value;
  same([cap.run,cap.job,cap.head],[EXPECTED.run,EXPECTED.job,EXPECTED.head],"exact actual run/job/head");
  need(cap.log_GET_count===1&&cap.maximum_log_GETs===1&&cap.original_job_conclusion==="failure"&&!cap.qualification_claimed,"fixed completed capture only");
  same(H.identity(terminal),cap.terminal.identity,"whole terminal identity");
  same(manifest.whole_identity,cap.terminal.identity,"manifest whole terminal");
  const frames=[],heads=[],partsByRole=new Map(),headersByRole=new Map();let packetBytes=0,metadataUnsafe=0;
  for(const original of terminal.split("\n")){
   const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
   if(!line.startsWith("OWNED_LEAF-"))continue;
   const at=line.indexOf(" "),kind=line.slice("OWNED_LEAF-".length,at);
   need(["COMPLETE","PART","INDEX_ONLY","MISSING"].includes(kind),"known fixed evidence frame");
   const parsed=strict.parseBody(line.slice(at+1)),v=parsed.value;
   packetBytes+=H.utf8(line+"\n").length;
   frames.push({kind,raw:line.slice(at+1),value:v,unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});
   metadataUnsafe+=parsed.unsafe_integer_lexemes.length;
   if(kind==="PART"){const a=partsByRole.get(v.role)||[];a.push({index:v.index,bytes:v.bytes,sha256:v.sha256});partsByRole.set(v.role,a);}
   else {need(!headersByRole.has(v.role),"one original evidence role");headersByRole.set(v.role,{kind,parsed});heads.push(v.role);}
  }
  same(heads,WI.emission_roles.map(r=>r.role),"all original534 ordered emission roles");
  need(packetBytes===EXPECTED.protocol_bytes&&packetBytes<=WI.console_bytes&&WI.console_bytes===2097152,"whole emitted packet within original2MiB");
  same([decoded.rows.length,decoded.binary.length,decoded.indexes.length,decoded.missing.length],[77,0,17,440],"whole/index/missing population");
  need(decoded.rows.reduce((n,r)=>n+r.identity.bytes,0)===EXPECTED.original_bytes,"all whole original file bytes");
  const rows=new Map(decoded.rows.map(r=>[r.role,r])),parsed=new Map(),parseByHash=new Map();
  const formats={},inventory=[];let unsafeWhole=0;
  const scope="/home/runner/work/HeptaTorch/HeptaTorch/main4396-source-cold-51792683849-1";
  const repo="/home/runner/work/HeptaTorch/HeptaTorch/.main4396-source-cold-current";
  for(const descriptor of WI.emission_roles){
   const role=descriptor.role,h=headersByRole.get(role),v=h.parsed.value,physical=scope+"/"+descriptor.path;
   const row={role,relative_path:descriptor.path,physical_path:physical,visibility:h.kind};
   if(h.kind==="COMPLETE"){
    const body=rows.get(role);need(!!body,"complete body exists");
    same(three(body.identity),three(v.identity),"whole original three identity "+role);
    need((partsByRole.get(role)||[]).length===body.part_count,"all whole parts "+role);
    row.identity=body.identity;row.parts=body.part_count;row.encoding=body.wire_encoding||"raw";
    if(body.encoded_identity)row.encoded_identity=body.encoded_identity;
    let p=parseByHash.get(body.identity.sha256);
    if(!p){
     if(!body.raw.trim())p={format:"empty",values:[],unsafe_integer_lexemes:[]};
     else if(/^\s*[\{\[]/.test(body.raw)){
      try{const a=strict.parseBody(body.raw);p={format:"json",value:a.value,unsafe_integer_lexemes:a.unsafe_integer_lexemes};}
      catch(error){
       need(["build-retained-runner-stdout","build-retained-supervisor-mirror-stdout","retained-driver-runner-stdout"].includes(role),"only original two-record retained stdout uses JSONL");
       const lines=body.raw.trimEnd().split("\n"),records=lines.map(s=>strict.parseBody(s));
       need(records.length===2,"two original complete retained stdout records");
       p={format:"json-lines",values:records.map(x=>x.value),unsafe_integer_lexemes:records.flatMap((x,i)=>x.unsafe_integer_lexemes.map(y=>({line:i+1,...y})))};
      }
     }else p={format:"text",values:[],unsafe_integer_lexemes:[]};
     parseByHash.set(body.identity.sha256,p);
    }
    parsed.set(role,p);row.body_format=p.format;row.unsafe_integer_count=p.unsafe_integer_lexemes.length;
    if(p.value&&typeof p.value==="object"){if(p.value.schema)row.report_schema=p.value.schema;if(p.value.status)row.report_status=p.value.status;}
    formats[p.format]=(formats[p.format]||0)+1;unsafeWhole+=p.unsafe_integer_lexemes.length;
   }else if(h.kind==="INDEX_ONLY"){
    need(v.complete_file_read===true&&v.complete_local_file_retained===true&&v.partial_payload_emitted===false,"original INDEX is metadata, not body");
    need(v.fact.path===physical&&v.console_bytes_limit===2097152,"INDEX fixed physical path/bound");
    row.identity=v.fact.identity;row.physical=v.fact.physical;row.reason=v.reason;
    row.unsafe_integer_lexemes=h.parsed.unsafe_integer_lexemes;
   }else{
    need(v.path===physical&&v.complete_file_retained===false,"original MISSING role");
   }
   inventory.push(row);
  }
  function value(role){const p=parsed.get(role);need(p?.format==="json","whole JSON role "+role);return p.value;}
  function bodyId(role){need(rows.has(role),"whole bytes required "+role);return rows.get(role).identity;}
  const context=value("current-job-json");
  same([context.GITHUB_RUN_ID,context.GITHUB_RUN_ATTEMPT,context.GITHUB_SHA,context.GITHUB_JOB,context.GITHUB_REPOSITORY],
       ["51792683849","1",EXPECTED.head,"main4396-source-cold","TrillionniumFoundation/HeptaTorch"],"actual original context");
  const pre=value("preflight-report-json");
  same(pre.input.identity,three(PINS.WI),"actual preflight exact whole W");
  same([pre.files,pre.compiled_python,pre.full_file_bytes],[WI.file_count,WI.python_count,WI.full_file_bytes],"all declared preflight counts");
  same([pre.files,pre.compiled_python,pre.full_file_bytes],[872,137,99664293],"actual preflight reported population");
  need(pre.actual_CPython===true&&pre.actual_HIA===false&&pre.actual_Torch===false&&pre.actual_SOURCE_controls===false&&pre.failures.length===0,"actual source compile only");
  same(pre.records.map(r=>r.path),WI.files.map(r=>r.path),"all preflight report descriptors");
  for(let i=0;i<WI.files.length;i++){const r=pre.records[i],pin=WI.files[i];need(r.status==="PASS","actual fullfile preflight status");same(r.whole_file.identity,three(pin),"actual declared wholefile identity");if(pin.path.endsWith(".py"))need(r.compiled===true,"actual Python compiled");}
  const ordered=["retained","main-recovery","source","source-read","client","client-read","adamw","adamw-read","fourteen","fourteen-read","conv","conv-read","source-batch","source-batch-read","cold-a","cold-b"];
  const descriptors=new Map(WI.files.map(r=>[r.path,r]));
  function evidenceStream(role,receipt,name){
   const h=headersByRole.get(role);need(!!h,"declared stream role");
   if(h.kind==="MISSING")return {role,visibility:"MISSING"};
   const id=h.kind==="COMPLETE"?bodyId(role):h.parsed.value.fact.identity;
   same([id.bytes,id.sha256],[receipt[name+"_bytes"],receipt[name+"_sha256"]],"recorded full stream identity "+role);
   return {role,visibility:h.kind,identity:id};
  }
  const phases=[];
  for(let i=0;i<ordered.length;i++){
   const label=ordered[i],role="build-"+label+"-runner-json",h=headersByRole.get(role);
   need(!!h,"whole declared phase role");
   if(i>=13){need(h.kind==="MISSING","subsequent phase has no receipt");phases.push({ordinal:i+1,label,receipt_visibility:"MISSING",execution:"NOT_REACHED_BY_ORDERED_ABORT"});continue;}
   const v=value(role),expectedCap=i===0?2040:600;
   need(v.started===true&&v.timeout_seconds===expectedCap,"actual original phase cap");
   same(v.argv.slice(0,4),["/usr/bin/python3.12","-I","-S","-B"],"actual strict child flags");
   need(v.argv[4].startsWith(repo+"/"),"actual checked-out script");
   const program=descriptors.get(v.argv[4].slice(repo.length+1));need(!!program,"argv program within exact preflight roster");
   const inputIndex=v.argv.indexOf("--input"),shaIndex=v.argv.indexOf("--input-sha256");
   need(inputIndex>0&&shaIndex>0&&v.argv[inputIndex+1].startsWith(repo+"/"),"exact child input path");
   const pin=descriptors.get(v.argv[inputIndex+1].slice(repo.length+1));need(!!pin&&pin.sha256===v.argv[shaIndex+1],"exact child input SHA");
   need(v.stdout_EOF===true&&v.stderr_EOF===true&&v.stderr_bytes===0&&!v.stderr_mirrored,"whole stopped EOFs and empty stderr");
   need(v.cleanup_errors.length===0&&v.running_descendants_after_cleanup.length===0,"no leftover tracked descendants or cleanup error");
   need(v.tracked_processes.some(t=>t.pid===v.pid&&Number.isSafeInteger(t.start_ticks)),"actual tracked child incarnation");
   if(i<12)need(v.exit_code===0&&v.forced_cleanup===false&&!v.timed_out&&!v.execution_error&&v.terminated_process_groups.length===0,"first twelve strict phase successes");
   else need(v.exit_code===-9&&v.forced_cleanup===true&&v.timed_out===true&&v.elapsed_seconds>=600&&v.terminated_process_groups.length===1&&v.terminated_process_groups[0]===v.pid,"actual batch hard timeout and stopped PID");
   const stdout=evidenceStream("build-"+label+"-runner-stdout",v,"stdout"),stderr=evidenceStream("build-"+label+"-runner-stderr",v,"stderr");
   phases.push({ordinal:i+1,label,receipt_visibility:"COMPLETE",receipt:bodyId(role),program,input:pin,argv:v.argv,
    timeout_seconds:v.timeout_seconds,elapsed_seconds:v.elapsed_seconds,exit_code:v.exit_code,timed_out:v.timed_out===true,forced_cleanup:v.forced_cleanup,
    stdout_EOF:v.stdout_EOF,stderr_EOF:v.stderr_EOF,stdout,stderr,tracked_processes:v.tracked_processes,terminated_process_groups:v.terminated_process_groups,
    cleanup_errors:v.cleanup_errors,running_descendants_after_cleanup:v.running_descendants_after_cleanup,
    execution:i<12?"ACTUAL_STOPPED_SUCCESS_RECEIPT":"ACTUAL_SOURCE_BATCH_TIMEOUT"});
  }
  const batch=value("build-source-batch-runner-json");
  need(batch.argv[4]===repo+"/"+PINS.B.path&&batch.argv[batch.argv.indexOf("--input")+1]===repo+"/"+PINS.BI.path
       &&batch.argv[batch.argv.indexOf("--input-sha256")+1]===PINS.BI.sha256
       &&batch.argv[batch.argv.indexOf("--scope")+1]===scope+"/build"
       &&batch.argv[batch.argv.indexOf("--output")+1]===scope+"/build/source-cascade"
       &&batch.argv.slice(-2).join(" ")==="--mode run","exact real batch invocation");
  const failure=value("cold-worker-failure"),workflow=value("workflow-report-json"),summary=value("workflow-summary-json");
  need(failure.phase==="source-batch"&&failure.message==="stopped complete child and exact cleanup"&&failure.status==="FAIL","actual original rejecting phase");
  need(failure.traceback.includes("qualify_two_cold.py\", line 716")&&failure.traceback.includes("build.py\", line 761"),"exact whole rejecting call sites");
  same(workflow.job_context,context,"whole workflow context");
  need(workflow.status==="FAIL"&&workflow.phases.length===1&&workflow.phases[0].label==="run","run aborted before outer independent read");
  same(workflow.phases[0].complete_original_supervisor.value,value("phase-run-runner-json"),"whole outer/Q supervisor value");
  same(summary.complete_controller_supervisor.value,value("controller-parent-runner-json"),"whole parent supervisor value");
  same(three(summary.complete_workflow_report),bodyId("workflow-report-json"),"whole summary report pin");
  for(const role of ["phase-run-runner-json","controller-parent-runner-json"]){
   const v=value(role);need(v.started&&v.exit_code===1&&v.forced_cleanup===false&&!v.timed_out&&v.stdout_EOF&&v.stderr_EOF,"ordinary parent failure after stopped child");
   need(v.cleanup_errors.length===0&&v.terminated_process_groups.length===0&&v.running_descendants_after_cleanup.length===0,"parent exact cleanup");
   evidenceStream(role.replace(/json$/,"stdout"),v,"stdout");evidenceStream(role.replace(/json$/,"stderr"),v,"stderr");
  }
  const retention=value("failed-tool-retention-json");
  need(retention.records.length===0&&retention.original_failures_preserved===true,"no native tool failure bodies to retain");
  same(retention.observing_SOURCE_evidence.map(x=>[x.path,x.state]),[
    [scope+"/build/observing-source/SOURCE-ADMISSION.json","MISSING"],[scope+"/build/observing-source/FAILURE.json","MISSING"]],"M evidence absent");
  need(headersByRole.get("source-cascade-source-failure").kind==="MISSING"&&headersByRole.get("source-cascade-complete-source-report").kind==="MISSING","no exact internal death-stage report");
  for(const row of inventory)if(/^cold-[ab]-|^build-cold-[ab]-/.test(row.role))need(row.visibility==="MISSING","no cold products or tool records");
  const sourceStages=[
   ["retained","original-retained-report"],["main-recovery","main-source-recovery-report"],["source","current-source-report"],
   ["client","client-complete-source-report"],["adamw","adamw-complete-source-report"],["fourteen","fourteen-complete-source-report"],
   ["conv","conv-complete-source-report"],["remaining","remaining-complete-source-report"],
   ["parameters","parameters-complete-source-report"],["pool","pool-complete-source-report"],["dropout","dropout-complete-source-report"],
   ["gather","gather-complete-source-report"],["pure-shrink","pure-shrink-complete-source-report"],["batchnorm","batchnorm-complete-source-report"],
   ["closed-round","closed-round-complete-source-report"],["source-cascade","source-cascade-complete-source-report"]
  ].map(([stage,role])=>{const r=inventory.find(x=>x.role===role);return {stage,role,visibility:r.visibility,physical_path:r.physical_path,
     ...(r.identity?{identity:r.identity}:{}),...(r.report_status?{whole_reported_status:r.report_status}:{}),
     semantics:r.visibility==="COMPLETE"?"WHOLE_REPORT_OBSERVED_NOT_SOURCE_BODY_REEXECUTION":r.visibility==="INDEX_ONLY"?"EXISTING_FILE_METADATA_ONLY_NO_STATUS_OR_FULL_READBACK_CLAIM":"NO_FILE_AT_EMISSION"};});
  need(value("remaining-complete-source-report").status==="PASS_COMPLETE_REMAINING_CFG_PUBLIC_SOURCE_ONLY","last fully visible batch SOURCE report");
  const remaining=value("remaining-complete-source-report");
  need(remaining.source82_count===82&&remaining.client14_count===14&&remaining.native_executed===false&&remaining.numerical_qualification===false,"remaining SOURCE domain only");
  function fn(raw,name){const a=raw.indexOf("def "+name+"(");need(a>=0,"whole function "+name);const b=raw.indexOf("\ndef ",a+5);return raw.slice(a,b<0?undefined:b);}
  const qRun=fn(raws.Q,"run"),qCommands=fn(raws.Q,"commands"),pRun=fn(raws.utility,"run_process"),bRun=fn(raws.B,"run_source"),bMain=fn(raws.B,"main"),emit=fn(raws.W,"emit_workflow");
  need(qCommands.includes('("source-batch", batch + ["--mode", "run"], 600)')&&qCommands.includes('("source-batch-read", batch + ["--mode", "read"], 600)'),"fixed two600 batch commands");
  need(qRun.indexOf('if label == STAGES[0]:')<qRun.indexOf('M.run_source(')&&qRun.indexOf('M.read_source(')<qRun.indexOf('P.run_process('),"M only immediately before first cold");
  need(qRun.includes('phase = label')&&qRun.includes('except BaseException as error:')&&qRun.includes('raise\n'),"ordered abort preserves actual phase");
  need(pRun.includes('and value["forced_cleanup"] is False')&&pRun.includes('and not value.get("timed_out")')&&pRun.includes('and not value["terminated_process_groups"]'),"original strict process failure predicates intact");
  need(bRun.includes('phase = row["name"] + "-run"')&&bRun.includes('phase = row["name"] + "-independent-read"')&&bRun.indexOf('S.run_source(')<bRun.indexOf('checked_read('),"original sequential stage run/read");
  need(bMain.includes("with deadline():")&&bMain.indexOf("bound = bind(")>bMain.indexOf("with deadline():"),"full600 includes bind and all stages");
  need(emit.includes("if success:")&&emit.includes('W["required_success_whole_roles"]'),"required whole gate conditional on successful workflow");
  const required=WI.required_success_whole_roles.map(role=>({role,visibility:headersByRole.get(role).kind}));
  const wholeReports=sourceStages.filter(x=>x.visibility==="COMPLETE");
  const finding={schema:"heptatorch.actual-final4396-source-batch-timeout.observed.v1",status:"OBSERVED_SOURCE_BATCH_TIMEOUT_NO_NATIVE_QUALIFICATION",
   actual:{run:cap.run,job:cap.job,head:cap.head,workflow_path:cap.workflow_path,job_name:cap.job_name,run_attempt:cap.run_attempt,job_context:context,conclusion:cap.original_job_conclusion,failed_steps:cap.original_failure_steps},
   conclusion:{first_failed_outer_phase:"source-batch",last_confirmed_successful_outer_phase:"conv-read",cap_seconds:600,elapsed_seconds:batch.elapsed_seconds,exit_code:-9,
    forced_cleanup:true,stdout_bytes:0,stderr_bytes:0,both_EOF:true,no_remaining_tracked_descendants:true,cleanup_errors:[],
    rejecting_predicates:["forced_cleanup must be false","timed_out must be absent/false","terminated_process_groups must be empty"],
    failure_type:"PROCESS_TIME_LIMIT",not_a_linker_or_compiler_failure:true,
    last_whole_batch_report:"remaining",latest_indexed_report:"pure-shrink",
    internal_stage_at_death:"UNKNOWN: no batch FAILURE/progress body; pure-shrink run-return/read versus later batchnorm work is not distinguished",
    M_O_admission:"NOT_REACHED",cold_a:"NOT_REACHED",cold_b:"NOT_REACHED",compiler:"NOT_REACHED",linker:"NOT_REACHED",
    image_size:"NOT_OBSERVED_FOR_THIS_JOB",numerical_execution:"NOT_REACHED"},
   terminal:cap.terminal.identity,parsers:{console:PINS.console,gzip:PINS.gzip,strict_integer:PINS.strict},
   observed_transport:{complete_UTF8:77,complete_binary:0,index_only:17,missing:440,ordered_roles:534,frames:frames.length,
     original_whole_bytes:11813689,wire_gzip_files:decoded.rows.filter(x=>x.wire_encoding==="gzip").length,
     protocol_bytes:packetBytes,console_bytes_limit:2097152,whole_formats:formats,unsafe_integer_tokens_in_complete_bodies:unsafeWhole,unsafe_integer_tokens_in_frame_metadata:metadataUnsafe,
     missing_or_INDEX_body_reconstruction:false,all_original_whole_three_identities_verified:true,raw_reports_not_reserialized:true},
   actual_preflight:{status:pre.status,files:pre.files,compiled_python:pre.compiled_python,full_file_bytes:pre.full_file_bytes,input:pre.input.identity,
     all_reported_file_identities_match_original_W:true,actual_CPython:pre.actual_CPython,actual_HIA:pre.actual_HIA,actual_SOURCE_controls:pre.actual_SOURCE_controls,actual_Torch:pre.actual_Torch},
   phases,source_report_coverage:sourceStages,
   effective_capacity_observation:{M_admission_32MiB_first_write:"NOT_REACHED",Q_64MiB_full_report:"NOT_REACHED",output_tree_1GiB_gate:"NOT_REACHED",
    emission_2MiB:{bytes:packetBytes,limit:2097152,within_bound:true},required_success_whole_roles:required,
    success_only_required_gate_not_invoked_because_workflow_failed:true,whole_report_bytes:wholeReports.map(x=>({role:x.role,bytes:x.identity.bytes})),
    report_sizes_from_INDEX_are_metadata_not_body_validation:sourceStages.filter(x=>x.visibility==="INDEX_ONLY").map(x=>({role:x.role,identity:x.identity}))},
   critical_evidence:["build-source-batch-runner-json","cold-worker-failure","phase-run-runner-stderr","workflow-report-json","workflow-summary-json"].map(role=>({role,identity:bodyId(role)})),
   code_order:{Q:PINS.Q,batch:PINS.B,utility:PINS.utility,outer:PINS.W,
     complete_functions:[["Q.run",qRun],["Q.commands",qCommands],["P.run_process",pRun],["B.run_source",bRun],["B.main",bMain],["W.emit_workflow",emit]].map(([name,raw])=>({name,identity:H.identity(raw)})),
     sequence:"12 successful prerequisites; source-batch run; source-batch read; M.run plus M.read; cold-a; cold-b; calculate and independent read"},
   boundaries:{author_is_prior_M_and_emission_and_successor_Q_outer_author:true,review_scope:"fixed actual old4396 captured evidence and small source-order review",
    original_source_or_native_body_reexecuted:false,actual4397_qualification:false,whole_source82_bodies_read:false,artifact_downloaded:false,
    additional_Actions_log_GETs:0,ref_writes:0,new_test_cases:0,fixed_limits_modified:false,
    old_compiler_linker_exit2_or_text_sizes_not_transferred:true,exact_internal_hotspot_or_timeout_stack_unknown:true},
   whole_reader_inputs:reads,verification_checks:checks};
  const listing={schema:"heptatorch.actual-final4396-source-batch-timeout.complete-role-inventory.v1",actual:{run:cap.run,job:cap.job,head:cap.head},
    terminal:cap.terminal.identity,role_count:inventory.length,whole:77,index_only:17,missing:440,integer_codec:"unsafe decimal integer tokens retained as __exact_decimal_integer__; original raw bytes remain in complete terminal",
    files:inventory};
  return {finding,inventory:listing};
 }
 async function run(IO,H){
  const raws={},reads=[];async function read(name,pin){const raw=await IO.read(pin);if(stable(H.identity(raw))!==stable({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}))throw Error("reader input identity "+name);raws[name]=raw;reads.push(pin);return raw;}
  for(const name of ["capture","manifest","console","gzip","strict","Q","QI","W","WI","B","BI","utility","emitter"])await read(name,PINS[name]);
  const cap=JSON.parse(raws.capture),manifest=JSON.parse(raws.manifest);if(stable(manifest.parts)!==stable(cap.terminal.parts))throw Error("complete manifest parts");
  const chunks=[];let offset=0;
  for(let i=0;i<manifest.parts.length;i++){const row=manifest.parts[i];if(row.ordinal!==i||row.byte_offset!==offset)throw Error("whole ordered part offsets");const raw=await IO.read(row.pin);if(stable(H.identity(raw))!==stable({blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256}))throw Error("whole terminal part");chunks.push(raw);offset+=row.pin.bytes;reads.push(row.pin);}
  const terminal=chunks.join("");
  const G=Function("return "+raws.gzip)()(H),D=Function(raws.console+";return decoderFactory")()(H,G);
  const decoded=D.decode(terminal,"OWNED_LEAF");
  return analyze(H,raws,terminal,decoded,reads);
 }
 return {run,analyze};
}
return createObservedFailureReader();
