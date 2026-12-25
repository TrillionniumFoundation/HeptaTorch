async function reviewActualPowerSource(IO,H) {
const INPUTS=[
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869capture.json",
    "blob_sha": "d4866dbe6ed54261ed6d6475cdbb4b5ca0019d3e",
    "bytes": 7954,
    "sha256": "59dba9db83ce6a809e30e27146e1845643bae21563653c7129186e1e1c682680"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869capture-intent.json",
    "blob_sha": "a8f39d7f37ee72c9b96557581f0ec625ea1d6663",
    "bytes": 20231,
    "sha256": "865f0fc417b67806917c39ac7c26f4d22141b0a52861fc520351b6ee67d90e28"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.complete-manifest.json",
    "blob_sha": "02c63d651f1d6406bb31aefc18e89a8c0b953aa0",
    "bytes": 3118,
    "sha256": "4b25d2852d951bf9ee4fe3b7a9a3f022b64e3214c5c661ffe2ecb75568152007"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  {
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/workflow-input.json",
    "blob_sha": "2ee6f81813c8f29ff034b295a19432fc7c480113",
    "bytes": 52524,
    "sha256": "69fb4726514119db9fa9f5c747bc13cec9fed3ee664ef329d44d11f82f4cc676"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/input.json",
    "blob_sha": "fc1a5417ad4107f08dd70e3e1ba98a19b2c77756",
    "bytes": 125434,
    "sha256": "cf81ef179a88cef6640fff2c2046cabfb8fea390d4312560b30e047b061a365f"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/build.py",
    "blob_sha": "7b54f20e76698a9a0092af3519b3652462708050",
    "bytes": 70224,
    "sha256": "c41a903c9c6a94ce6f43aee73b09e1df56f3656b824a9d1233e124d8af9bb78e"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/read_source.py",
    "blob_sha": "e72a4aeaf3a44e76207e20b9502411d1c14e2953",
    "bytes": 12751,
    "sha256": "5d875990122f5aa6fc7c43bd097450960a0ca9c37b5a3b841a063fb24013f88a"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/workflow.py",
    "blob_sha": "4eff50220aabcc80e2a7812273ba1debf44e799d",
    "bytes": 22236,
    "sha256": "8f5e2ad50dabe7a9a502d144ce51f1cac2db781dd3fe4b57323964ebe7276076"
  },
  {
    "path": ".github/workflows/hia-i64-power-source-identity.yml",
    "blob_sha": "cafd7d4aeb8f3c55dfa5b401cf5528a1f59773e9",
    "bytes": 28578,
    "sha256": "eab1365331a30e3c8ec29bb4deb95881b2fe1d5998f65ed9171002d16d2e2ace"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0000.txt",
    "blob_sha": "483ee68cec3d2c8e79c565c27394f7ca73adbb65",
    "bytes": 400000,
    "sha256": "b246732e2890c0cd9b9d68eb2a50d66e3a392ee24b73356c95b1c5895e5bf474"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0001.txt",
    "blob_sha": "9dd474de76cdae6ed36f5eecc163b2106c0617f9",
    "bytes": 400000,
    "sha256": "d8c4732492add9607de313533fd822d745776110486ca834b6c3667fb020fdce"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0002.txt",
    "blob_sha": "f8d11f7fbc7ce54b39daab6f61737fc114de1906",
    "bytes": 400000,
    "sha256": "999db68ba1b5e59c54d74d0fcad47a593e78eebd9c16f3eddd416a7fb3af0c3d"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0003.txt",
    "blob_sha": "6c8ff133103ea38da7c8a381b1b94dcc9159dc73",
    "bytes": 400000,
    "sha256": "b21a916add50a2ec46367d8d754d5bd3c04e6c6f0bc03be427ee697682d74383"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0004.txt",
    "blob_sha": "c81481a6db99f1186a246b12561c0b4c00297f80",
    "bytes": 400000,
    "sha256": "551e34ae228edaec14136d105a2dc057d2a9e882fbbf1e1e67f2c625add7bdb4"
  },
  {
    "path": "continuation/actual_collector_terminal_recovery_v1/activation-v714/caac4dcf6417e405a4a3e8907bba05d2dcde31f2/159844597869complete-terminal.txt.parts/0005.txt",
    "blob_sha": "4f241f3bb522b92d543e9cb53d5f826e51a05d35",
    "bytes": 117234,
    "sha256": "d75de488c5fdc2504af13f5f2aa605a6c7452fc33ffa89200a6c8a4051271138"
  },
  {
    "path": "continuation/i64_tensor_power_v1/source-identity-v1/preflight.py",
    "blob_sha": "cc2b1c70ea67a8306ec9c7bae73dc52f39ac7838",
    "bytes": 7496,
    "sha256": "17c4a30b453d73306acb5f23fa5101e53d722e18da482e083f8ca158e10ee5bc"
  },
  {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "path": "tests/current_runtime_process.py",
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  {
    "blob_sha": "0674e2c030754c9d96a2f783c1c8309dee6e77f2",
    "bytes": 19291,
    "path": "continuation/i64_tensor_power_v1/source_controls.py",
    "sha256": "eb1588731da0cb88683b77d61cf5e9c7e564f3903fcff7a86278638f4fe261fa"
  },
  {
    "blob_sha": "740db937f47c6d843815531562d13539a62f625b",
    "bytes": 82600,
    "path": "continuation/i64_tensor_power_v1/complete-source-delta.json",
    "sha256": "4e548580a0881c9adb34c9e99b6c2e71b7a8f97dd23bbac77fc13fea37bcce24"
  },
  {
    "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
    "bytes": 18797,
    "path": "continuation/dtype_metadata_readonly_owner_v1/after/build.py",
    "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
  },
  {
    "path": "continuation/i64_tensor_power_v1/profile-v1/build.py",
    "blob_sha": "05bc6cb5cf459c3a428eccc2ed9eb6301f43da7b",
    "bytes": 69885,
    "sha256": "90ccdc871305e79f796cf7726dfa8a24428541b40f8e73f95e18d9432a635086"
  },
  {
    "blob_sha": "fb88c198b157e29f4fb35192c63645e95b31cae3",
    "bytes": 38984,
    "path": "continuation/retained_r46_hardsigmoid_source_v1/recovery-input.json",
    "sha256": "389dd353a2f8abf675005356958030a6fcfb942d46f7aa4205cb2c8be3d5782d"
  },
  {
    "blob_sha": "46309b8de65323eb5e9f1a07dbd4b848dc0526d8",
    "bytes": 10345,
    "path": "continuation/i64_tensor_power_v1/after/tools/current_runtime/source/manifest.json",
    "sha256": "dfaae2ca491bca6182747341630060c39fe27c900ff58b4a4e09b1bbedf1bed0"
  }
];

  const checked=[],raws={},whole=[];
  const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  const need=(ok,label)=>{if(!ok)throw Error("actual-power-source-peer: "+label);checked.push(label);};
  const id=v=>({blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256});
  const validId=v=>v&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&/^[a-f0-9]{64}$/.test(v.sha256);
  const p=sha=>INPUTS.find(v=>v.blob_sha===sha);
  for(const pin of INPUTS){
    need(pin.bytes<=1048576,"bounded fixed input "+pin.blob_sha);
    const raw=await IO.read(pin);need(same(H.identity(raw),id(pin)),"whole fixed input "+pin.blob_sha);
    raws[pin.blob_sha]=raw;whole.push(pin);
  }
  const parse=Function(raws["d71afe3c33ec76534d196951a98409513fd7d636"]+";return createStoppedDiagnosticSourceDecoder")()(H).parseBody;
  const json=sha=>parse(raws[sha]).value;
  const C=json("d4866dbe6ed54261ed6d6475cdbb4b5ca0019d3e");
  const INT=json("a8f39d7f37ee72c9b96557581f0ec625ea1d6663");
  const M=json("02c63d651f1d6406bb31aefc18e89a8c0b953aa0");
  const W=json("2ee6f81813c8f29ff034b295a19432fc7c480113");
  const I=json("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756");
  const D=json("740db937f47c6d843815531562d13539a62f625b");
  const RI=json(I.fixed.recovery_input.blob_sha);
  const MF=json("46309b8de65323eb5e9f1a07dbd4b848dc0526d8");
  let offset=0,terminal="";
  need(M.parts.length===6,"six complete immutable terminal parts");
  for(let i=0;i<M.parts.length;i++){
    const part=M.parts[i];need(part.ordinal===i&&part.byte_offset===offset,"terminal ordinal/byte offset "+i);
    const body=raws[part.pin.blob_sha];need(typeof body==="string"&&same(H.identity(body),id(part.pin)),"terminal part body "+i);
    offset+=part.pin.bytes;terminal+=body;
  }
  need(offset===2117234&&same(H.identity(terminal),M.whole_identity),"entire 2117234-byte terminal identity");
  const decoder=Function(raws["c68f14a0fbaecd5320ea9d30a325b64d85ce5265"]+";return decoderFactory")()(H);
  const decoded=decoder.decode(terminal,"OWNED_LEAF");
  need(decoded.rows.length===31&&decoded.binary.length===0&&decoded.indexes.length===2&&decoded.missing.length===3,"complete31/index2/missing3 census");
  const byRole=Object.fromEntries(decoded.rows.map(row=>[row.role,row]));
  const metadata=[],frameRoles=[],seenRole=new Set(),partIndexes={},unsafeMetadata=[];
  let protocolBytes=0;
  for(const original of terminal.split("\n")){
    const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
    const m=/^OWNED_LEAF-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);
    if(!m)continue;
    protocolBytes+=H.utf8(line+"\n").length;
    const parsed=parse(m[2]),v=parsed.value;unsafeMetadata.push(...parsed.unsafe_integer_lexemes);
    need(typeof v.role==="string","frame role type "+metadata.length);
    if(m[1]!=="PART"){
      need(!seenRole.has(v.role),"unique observed role "+v.role);seenRole.add(v.role);frameRoles.push(v.role);
    }else{
      const set=partIndexes[v.role]||(partIndexes[v.role]=new Set());
      need(!set.has(v.index),"unique complete part "+v.role+":"+v.index);set.add(v.index);
      const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
      if(v.base64.endsWith("=="))need((alphabet.indexOf(v.base64.at(-3))&15)===0,"canonical base64 pad bits "+v.role+":"+v.index);
      else if(v.base64.endsWith("="))need((alphabet.indexOf(v.base64.at(-2))&3)===0,"canonical base64 pad bits "+v.role+":"+v.index);
    }
    metadata.push({kind:m[1],value:v});
  }
  need(metadata.filter(x=>x.kind==="PART").length===91&&metadata.length===127,"all91 parts and127 frames");
  need(protocolBytes<=2097152,"single two-MiB emitted-frame budget");
  need(same(frameRoles,W.emission_roles.map(v=>v.role))&&frameRoles.length===W.emission_role_count,"all original36 roles in original order");
  const indexes=metadata.filter(x=>x.kind==="INDEX_ONLY").map(x=>x.value),missing=metadata.filter(x=>x.kind==="MISSING").map(x=>x.value);
  for(const row of indexes)need(row.complete_file_read===true&&row.complete_local_file_retained===true&&row.partial_payload_emitted===false&&row.console_bytes_limit===2097152,"index-only semantics "+row.role);
  need(same(indexes.map(v=>v.role),["source-report","original-recovery-report"]),"two exact indexed raw reports");
  need(same(missing.map(v=>v.role),["failure-originals-json","source-failure","source-cli-failure"]),"only three absent failure artifacts");
  for(const row of missing)need(row.complete_file_retained===false&&!byRole[row.role],"missing has no materialized payload "+row.role);
  const values={},unsafePayloads=[];
  for(const row of decoded.rows){
    need(same(H.identity(row.raw),row.identity),"decoded whole bytes "+row.role);
    if(row.role.endsWith("-json")||row.role==="original-driver-readback"){
      const parsed=parse(row.raw);values[row.role]=parsed.value;
      unsafePayloads.push({role:row.role,count:parsed.unsafe_integer_lexemes.length});
    }
  }
  const V=values["source-read-json"],S=V.complete_source_report.value,R=values["workflow-report-json"],PF=values["preflight-report-json"],CTX=values["current-job-json"],SUM=values["workflow-summary-json"],REG=values["identity-regression-summary-json"],DR=values["original-driver-readback"];
  const root=CTX.GITHUB_WORKSPACE+"/.i64-power-source-current",retained=CTX.GITHUB_WORKSPACE+"/.i64-power-source-retained";
  const scope=CTX.GITHUB_WORKSPACE+"/i64-power-source-51707861502-1",recovery=scope+"/materialized/recovery",source=scope+"/materialized/source",py="/usr/bin/python3.12";
  need(C.run===51707861502&&C.job===159844597869&&C.head==="caac4dcf6417e405a4a3e8907bba05d2dcde31f2"&&C.run_attempt===1,"fixed actual run job head attempt");
  need(C.log_GET_count===1&&C.maximum_log_GETs===1&&C.original_run_conclusion==="success"&&C.original_job_conclusion==="success"&&C.original_failure_steps.length===0,"existing single-capture completed success");
  need(INT.run===C.run&&INT.job===C.job&&INT.head===C.head,"complete metadata intent binds capture");
  need(INT.run_metadata.id===C.run&&INT.run_metadata.head_sha===C.head&&INT.run_metadata.status==="completed"&&INT.run_metadata.conclusion==="success"&&INT.run_metadata.run_attempt===1,"complete original run metadata");
  need(INT.job_metadata.id===C.job&&INT.job_metadata.run_id===C.run&&INT.job_metadata.head_sha===C.head&&INT.job_metadata.name==="i64-power-source"&&INT.job_metadata.status==="completed"&&INT.job_metadata.conclusion==="success","complete original job metadata");
  need(INT.job_metadata.steps.length===11&&INT.job_metadata.steps.every(v=>v.status==="completed"&&v.conclusion==="success"),"all eleven recorded Actions steps succeeded");
  need(same(CTX,{GITHUB_ACTIONS:"true",GITHUB_JOB:"i64-power-source",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"51707861502",GITHUB_SHA:C.head,GITHUB_WORKFLOW:"Actual I64 power source identity and insertion repair",GITHUB_WORKSPACE:"/home/runner/work/HeptaTorch/HeptaTorch",RUNNER_OS:"Linux"}),"complete ten-field actual context");
  need(same(R.current_job,CTX)&&same(id(R.input),id(p("2ee6f81813c8f29ff034b295a19432fc7c480113"))),"workflow whole input and actual context");
  need(PF.status==="PASS_ACTUAL_COMPLETE_POWER_SOURCE_PREFLIGHT"&&PF.actual_CPython===true&&PF.files===93&&PF.compiled_python===39&&PF.full_file_bytes===20736527&&same(PF.failures,[]),"actual preflight93/39/20736527");
  need(W.file_count===93&&W.python_count===39&&W.full_file_bytes===20736527&&W.files.length===93,"fixed preflight closure census");
  need(W.files.reduce((a,v)=>a+v.bytes,0)===20736527&&W.files.filter(v=>v.path.endsWith(".py")).length===39,"independent fixed closure byte/Python sums");
  need(PF.records.length===93&&same(id(PF.input.identity),id(p("2ee6f81813c8f29ff034b295a19432fc7c480113"))),"complete preflight records and W identity");
  const preflightByPath=Object.fromEntries(PF.records.map(v=>[v.path,v]));
  need(Object.keys(preflightByPath).length===93,"unique preflight paths");
  for(const pin of W.files){
    const row=preflightByPath[pin.path];
    need(row&&row.status==="PASS"&&(pin.path.endsWith(".py")?row.compiled===true:!Object.hasOwn(row,"compiled"))&&row.whole_file.path===root+"/"+pin.path&&same(id(row.whole_file.identity),id(pin)),"whole preflight binding "+pin.path);
  }
  need(byRole["preflight-stderr"].raw===""&&byRole["preflight-exit"].raw==="0\n"&&byRole["workflow-stderr"].raw===""&&byRole["workflow-exit"].raw==="0\n","outer success streams and exits");
  need(R.status==="PASS_ACTUAL_COMPLETE_POWER_SOURCE_REPAIR"&&SUM.status===R.status&&SUM.error===null&&R.actual_CPython_SOURCE===true,"whole workflow and summary actual SOURCE success");
  need(same(R.preflight, {path:scope+"/preflight-report.json",...byRole["preflight-report-json"].identity}),"workflow binds whole actual preflight");
  need(same(R.phases.map(v=>[v.label,v.seconds,v.status]),[["recovery",2040,"PASS"],["source",600,"PASS"],["source-read",600,"PASS"]]),"three exact successful stages and old limits");
  need(same(W.phase_seconds,{recovery:2040,source:600,"source-read":600})&&W.workflow_seconds===3600&&W.job_minutes===100,"fixed original workflow budgets");
  need(same(SUM.phases,R.phases.map(v=>({label:v.label,status:v.status}))),"summary phases equal complete original report");
  const cmd={
    "recovery":[py,"-I","-S","-B",root+"/"+W.programs.recovery.path,"--repository",root,"--input",root+"/"+I.fixed.recovery_input.path,"--input-sha256",I.fixed.recovery_input.sha256,"--retained-root",retained,"--scope",recovery],
    "source":[py,"-I","-S","-B",root+"/"+I.programs.build.path,"--mode","source","--profile",I.profile,"--repository",root,"--input",root+"/"+p("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756").path,"--input-sha256",p("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756").sha256,"--recovery-scope",recovery,"--output",source],
    "source-read":[py,"-I","-S","-B",root+"/"+W.programs.source_reader.path,"--repository",root,"--input",root+"/"+p("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756").path,"--input-sha256",p("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756").sha256,"--recovery",recovery,"--source",source,"--output",scope+"/source-read.json"],
    "recovery-driver":[py,"-I","-S","-B",root+"/"+RI.programs.recover.path,"--repository",root,"--input",root+"/"+I.fixed.recovery_input.path,"--input-sha256",I.fixed.recovery_input.sha256,"--retained-root",retained,"--output",recovery+"/recovered"],
    "original-restore":[py,"-I","-S","-B",retained+"/"+RI.fixed.restore.path,"--archive","public","--archive-index-sha256",RI.fixed.index.sha256,"--output",recovery+"/recovered/original-restore"]
  };
  const nested=R.phases[0].complete_nested_recovery_terminals;
  const specs=[
    ["recovery",2040,R.phases[0].terminal],["source",600,R.phases[1].terminal],["source-read",600,R.phases[2].terminal],
    ["recovery-driver",900,nested.driver],["original-restore",RI.retained_restore_timeout_seconds,nested.restore]
  ],processes=[];
  for(const[label,seconds,record]of specs){
    const role=label+"-runner-json",receipt=values[role],stdout=byRole[label+"-runner-stdout"],stderr=byRole[label+"-runner-stderr"];
    need(same(receipt,record.value)&&same(id(record.receipt),byRole[role].identity),"whole stopped receipt is identical "+label);
    need(same(receipt.argv,cmd[label])&&receipt.timeout_seconds===seconds&&receipt.elapsed_seconds>=0&&receipt.elapsed_seconds<seconds,"exact original command and bound "+label);
    need(receipt.started===true&&Number.isInteger(receipt.pid)&&receipt.pid>0&&receipt.exit_code===0,"actual started and exit zero "+label);
    need(receipt.stdout_EOF===true&&receipt.stderr_EOF===true&&receipt.forced_cleanup===false&&receipt.stderr_mirrored===false&&!Object.hasOwn(receipt,"timed_out")&&!Object.hasOwn(receipt,"execution_error"),"both EOF/no timeout/no execution error "+label);
    need(same(receipt.cleanup_errors,[])&&same(receipt.terminated_process_groups,[])&&same(receipt.running_descendants_after_cleanup,[])&&receipt.termination_method==="exact-PID-starttime-and-pidfd-signals"&&record.all_exact_incarnations_stopped===true,"complete successful stop record "+label);
    need(receipt.tracked_processes.length>0&&new Set(receipt.tracked_processes.map(v=>v.pid)).size===receipt.tracked_processes.length&&receipt.tracked_processes.some(v=>v.pid===receipt.pid&&Number.isInteger(v.start_ticks)),"complete exact PID/starttime census "+label);
    for(const[stream,data]of [["stdout",stdout],["stderr",stderr]]){
      need(receipt[stream+"_bytes"]===data.identity.bytes&&receipt[stream+"_sha256"]===data.identity.sha256&&same(id(record.complete_streams[stream]),data.identity),"complete stopped "+stream+" identity "+label);
    }
    need(stderr.raw===""&&receipt.stderr_bytes===0,"empty actual stderr "+label);
    if(["recovery","source","source-read"].includes(label))need(byRole[label+"-supervisor-mirror-stdout"].raw===stdout.raw,"complete supervisor mirror "+label);
    processes.push({label,seconds,receipt:byRole[role].identity,value:receipt,stdout:stdout.identity,stderr:stderr.identity,original_stopped_validation:record.all_exact_incarnations_stopped});
  }
  const mainRecovery=values["recovery-runner-json"],driverReceipt=values["recovery-driver-runner-json"],restoreReceipt=values["original-restore-runner-json"];
  for(const child of [driverReceipt,restoreReceipt])need(mainRecovery.tracked_processes.some(v=>v.pid===child.pid&&v.start_ticks===child.tracked_processes.find(t=>t.pid===child.pid).start_ticks),"original outer recovery tracks nested incarnation "+child.pid);
  need(driverReceipt.tracked_processes.some(v=>v.pid===restoreReceipt.pid&&v.start_ticks===restoreReceipt.tracked_processes[0].start_ticks),"driver tracks exact original restore incarnation");
  need(DR.status==="PASS_ACTUAL_SUPERVISED_SOURCE_RECOVERY_ONLY"&&DR.actual_HIA_execution===false&&same(DR.complete_original_supervisor.value,driverReceipt)&&DR.complete_original_supervisor.stopped_exact_PID_incarnations===true,"whole original recovery readback and child stop");
  need(same(id(DR.complete_original_supervisor.fact.identity),byRole["recovery-driver-runner-json"].identity)&&same(id(DR.complete_recovery_report.identity),indexes.find(v=>v.role==="original-recovery-report").fact.identity),"driver original receipt and indexed recovery report identities");
  need(nested.original_external_retained_inputs_not_relabelled_as_current_installed_files===true&&same(id(nested.original_recovery_report),id(DR.complete_recovery_report.identity)),"original retained recovery domain remains distinct");
  for(let n=0;n<3;n++)need(same(R.phases[n].argv,cmd[R.phases[n].label]),"whole report exact phase argv "+n);
  need(same(id(R.phases[0].evidence),byRole["original-driver-readback"].identity),"recovery phase evidence binds whole driver readback");
  need(same(id(R.phases[1].evidence),indexes.find(v=>v.role==="source-report").fact.identity),"source phase binds indexed original report");
  need(same(id(R.phases[2].evidence),byRole["source-read-json"].identity),"reader phase binds complete original readback");
  need(same(R.phases[1].stdout,parse(byRole["source-runner-stdout"].raw).value)&&same(R.phases[2].stdout,parse(byRole["source-read-runner-stdout"].raw).value),"complete source and reader CLI values");
  need(V.status==="PASS_ACTUAL_COMPLETE_POWER_SOURCE_IDENTITY_REPAIR"&&REG.status===V.status&&V.actual_CPython===true,"complete actual independent Python reader succeeded");
  need(same(id(V.complete_source_report),indexes.find(v=>v.role==="source-report").fact.identity)&&V.complete_source_report.path===source+"/SOURCE.json","nested whole parsed SOURCE value binds indexed raw report identity");
  need(same(id(REG.whole_readback),byRole["source-read-json"].identity),"regression summary binds complete reader bytes");
  need(same(V.actual_original_program,W.original_program)&&same(id(V.actual_revised_program),id(I.programs.build)),"original/revised producer identities");
  need(same(id(V.input),id(p("fc1a5417ad4107f08dd70e3e1ba98a19b2c77756")))&&same(id(S.input),id(V.input)),"reader and source fixed full input");
  need(V.actual_original_rejection.type==="ValueError"&&V.actual_original_rejection.message==="complete frozen775ed source71 and ordered9bf client14 before power"&&typeof V.actual_original_rejection.traceback==="string"&&V.actual_original_rejection.traceback.includes("apply_power"),"actual old mixed-field identity rejection");
  need(V.actual_revised_apply_power_completed===true&&V.both_full_source_comparisons_reached===true&&V.complete_materialized_outputs_equal===true,"actual revised producer and independent physical85 output comparison");
  for(const field of ["parent_source71","source71"]){
    const actual=field==="parent_source71"?V.complete_parent_source_identities:V.complete_final_source_identities,expected=I[field];
    need(Object.keys(actual).length===71&&same(Object.keys(actual).sort(),Object.keys(expected).sort()),"complete71 identity domain "+field);
    const two=[],three=[];
    for(const[path,pin]of Object.entries(expected)){
      need(validId(actual[path])&&same(Object.fromEntries(Object.keys(pin).map(k=>[k,actual[path][k]])),pin),"all fixed identity fields retained "+field+":"+path);
      if(same(Object.keys(pin).sort(),["bytes","sha256"]))two.push(path);
      else{need(same(Object.keys(pin).sort(),["blob_sha","bytes","sha256"]),"only original full Git key domain "+field+":"+path);three.push(path);}
    }
    two.sort();three.sort();need(two.length===60&&three.length===11&&same(V.fixed_field_shapes[field],{two_field_paths:two,three_field_paths:three})&&same(V.original_three_key_comparison_mismatches[field],two),"exact original60 two-field/11 three-field shapes "+field);
  }
  need(same(V.complete_final_source_identities,S.after_source71)&&same(V.complete_final_client_identities,I.client14),"complete output/source reader equality");
  need(Object.keys(S.complete_client14).length===14&&Object.keys(V.complete_final_client_identities).length===14,"all14 final public client identities");
  for(const[name,pin]of Object.entries(I.client14))need(same(id(S.complete_client14[name]),pin)&&S.complete_client14[name].path===S.client_root+"/"+name,"actual complete client binding "+name);
  need(V.complete_client_inverse_controls.length===3&&same(REG.complete_client_inverse_controls,V.complete_client_inverse_controls),"all three original inverse controls retained");
  for(const row of V.complete_client_inverse_controls){
    const route=D.client_routes.find(v=>v.name===row.name);
    need(route&&same(row.before,id(route.before))&&same(row.after,id(route.after))&&row.fixed_complete_inverse_equal===true&&same(row.actual_original_rejection,{type:"ValueError",message:"one complete replacement preimage: power client inverse"}),"complete original inverse rejection and fixed equality "+row.name);
  }
  need(S.status==="PASS_COMPLETE_OPERATOR_PROFILE_SOURCE_IDENTITY_ONLY"&&S.profile===I.profile&&S.profile==="operator-inputs-gc-i64-tensor-power-v1"&&S.source_root===source+"/source71"&&S.client_root===source+"/client14","exact pow source profile and physical roots");
  need(same(S.runtime,I.after_runtime)&&same(S.runtime,D.after_runtime)&&S.runtime.blob_sha==="36fe59216779bb70e2650e021ea97acd44a3275f","complete original pow36fe runtime identity");
  need(same(Object.fromEntries(Object.keys(I.after_counts).map(k=>[k,S.summary[k]])),I.after_counts)&&same(I.after_counts,{functions:4230,blocks:43460,instructions:199784})&&S.summary.complete_core_bodies_matched===4230&&S.summary.global_exports===4241&&S.summary.units_planned===53&&S.summary.source_sha256===I.after_runtime.sha256,"full runtime/source summary");
  need(same(S.all14_limits,I.limits)&&Object.keys(S.all14_limits).length===14,"all fourteen original limits exact");
  need(S.complete_source_files===71&&S.complete_client_files===14&&S.external_call_sites===22463&&I.external_calls===22463&&same(S.unchanged_original_objects,I.unchanged_objects)&&Object.keys(I.unchanged_objects).length===45,"71 source14 client22463 calls45 original objects");
  need(MF.units.length===53&&MF.runtime.sha256===S.runtime.sha256&&["functions","blocks","instructions"].every(k=>MF.runtime[k]===S.summary[k]),"whole fixed manifest runtime and53 units");
  const units=Object.entries(S.unit_records),core=units.filter(([n])=>!["rng03","owners"].includes(n)),owners={};let exportsCount=0;
  need(units.length===53&&core.length===51&&Object.keys(S.ownership).length===4230,"source53/core51/ownership4230");
  const compactUnits=[];
  for(const[name,u]of units){
    const entry=MF.units.find(v=>v.name===name);need(entry&&entry.sha256===u.identity.sha256&&same(u.identity,S.after_source71["tools/current_runtime/source/"+entry.path]),"whole unit identity in source71 and manifest "+name);
    need(u.signatures===u.functions+u.imports&&u.signatures<=I.limits.functions&&u.blocks<=I.limits.blocks&&u.instructions<=I.limits.instructions&&u.identity.bytes<=I.limits.source_bytes,"original unit capacity/signature counts "+name);
    need(new Set(u.exports).size===u.exports.length,"unique reported exports "+name);exportsCount+=u.exports.length;
    if(!["rng03","owners"].includes(name)){
      need(u.exports.length===u.functions,"whole core functions all exported "+name);
      for(const fn of u.exports){need(!Object.hasOwn(owners,fn),"unique complete core owner "+fn);owners[fn]=name;}
    }
    compactUnits.push({name,identity:u.identity,functions:u.functions,blocks:u.blocks,instructions:u.instructions,signatures:u.signatures,imports:u.imports,exports:u.exports.length,external_call_sites:u.external_call_sites});
  }
  need(same(owners,S.ownership)&&exportsCount===4241,"complete reported ownership and global exports");
  for(const key of ["functions","blocks","instructions"])need(core.reduce((a,[n,v])=>a+v[key],0)===S.summary[key],"independent core unit sum "+key);
  need(units.reduce((a,[n,v])=>a+v.external_call_sites,0)===22463&&core.reduce((a,[n,v])=>a+v.external_call_sites,0)===22405,"complete external call sums including58 owners calls");
  const deps=S.summary.module_dependencies,done=new Set(),layers=[];
  need(same(Object.keys(deps).sort(),units.map(v=>v[0]).sort()),"complete53 module dependency domain");
  while(done.size<53){const ready=Object.entries(deps).filter(([n,ds])=>!done.has(n)&&ds.every(v=>done.has(v))).map(v=>v[0]).sort();need(ready.length>0,"acyclic observed module layer "+layers.length);for(const n of ready)done.add(n);layers.push(ready);}
  need(S.complete_compiled_python_files.length===29,"all29 emitted client/source Python files compiled");
  const pyPaths=[...Object.keys(I.source71).filter(n=>n.endsWith(".py")).map(n=>S.source_root+"/"+n),...Object.keys(I.client14).filter(n=>n.endsWith(".py")).map(n=>S.client_root+"/"+n)].sort();
  need(same(S.complete_compiled_python_files.map(v=>v.path).sort(),pyPaths),"complete emitted Python compile domain");
  for(const row of S.complete_compiled_python_files){const pin=row.path.startsWith(S.source_root+"/")?S.after_source71[row.path.slice(S.source_root.length+1)]:I.client14[row.path.slice(S.client_root.length+1)];need(same(id(row),pin),"compiled whole emitted file "+row.path);}
  const selected=S.complete_selected_input_and_output_facts,original=S.original_selected86_facts,custody=V.complete_regression_custody;
  need(Object.keys(original).length===86&&Object.keys(selected).length===260&&Object.keys(custody).length===263,"complete original86/selected260/regression263 physical facts");
  const expectedSelected=[...I.files.map(v=>root+"/"+v.path),V.input.path,...Object.keys(original),...Object.keys(I.source71).map(v=>S.source_root+"/"+v),...Object.keys(I.client14).map(v=>S.client_root+"/"+v),S.recovery_report.path].sort();
  need(new Set(expectedSelected).size===260&&same(Object.keys(selected).sort(),expectedSelected),"exact source selected domain without report self-reference");
  for(const[path,fact]of Object.entries(selected))need(fact.path===path&&validId(fact.identity)&&same(fact,custody[path]),"complete unchanged physical readback fact "+path);
  need(same(Object.keys(custody).filter(v=>!Object.hasOwn(selected,v)).sort(),[root+"/"+V.actual_original_program.path,root+"/"+V.actual_original_input.path,source+"/SOURCE.json"].sort()),"only old producer/input and SOURCE report extend regression custody");
  const controls=S.complete_power_SOURCE_controls;
  need(controls.status==="PASS_COMPLETE_I64_TENSOR_POWER_SOURCE_ONLY"&&controls.complete_scalar_power_observations.length===437&&controls.complete_public_client_routes.length===9,"whole437 scalar and9 public route observations");
  for(let n=0;n<controls.complete_scalar_power_observations.length;n++){
    const row=controls.complete_scalar_power_observations[n];need(/^-?[0-9]+$/.test(row.base)&&/^-?[0-9]+$/.test(row.exponent)&&/^[a-f0-9]{16}$/.test(row.actual_word)&&row.actual_word===row.expected_word,"existing scalar observation full64-bit equality "+n);
  }
  const routes=[["Tensor.pow",8],["torch.pow-equivalent",8],["Tensor.__pow__",8],["original-add",1],["original-sub",2],["original-mul",3],["original-floor-divide",4],["original-remainder",5],["original-fmod",6]];
  for(let n=0;n<routes.length;n++){const row=controls.complete_public_client_routes[n],spec=routes[n];need(row.name===spec[0]&&same(row.commands,[[150,1,spec[1],11,22]])&&row.result_handle===33&&row.result_rankn===true&&row.actual_native===false,"original client SOURCE route "+spec[0]);}
  need(controls.complete_ordinary_command_observations.length===8&&controls.complete_ordinary_fill_observations.length===8,"eight original command/eight fill SOURCE observations");
  for(let n=0;n<8;n++){
    const row=controls.complete_ordinary_command_observations[n],target=row.result.calls.filter(v=>v[0]==="rankn_i64_default_tensor");
    need(row.action===n+1&&row.result.error===0&&row.result.result===512&&target.length===1&&target[0][1][3]===(n+1).toString(16).padStart(16,"0"),"original action dispatch SOURCE observation "+(n+1));
    const fill=controls.complete_ordinary_fill_observations[n],ob=fill.observation;
    need(fill.base.length===fill.exponent.length&&fill.expected_words.length===fill.base.length&&ob.result===1&&ob.error===0&&same(ob.complete_stores.map(v=>v.word_hex),fill.expected_words)&&same(ob.complete_combines.map(v=>v.result_word_hex),fill.expected_words),"existing full fill SOURCE observation "+n);
    need(ob.complete_combines.every(v=>v.action===8)&&ob.complete_stores.every((v,i)=>v.index===i),"fill ordered action8 combines/stores "+n);
  }
  need(controls.complete_original50_recipes.length===50&&controls.complete_original50_recipes.reduce((n,v)=>n+v.actions.length,0)===183&&controls.original_action_population===183&&controls.original_recipes_not_native_execution===true,"original50 recipes183 actions retained as SOURCE recipes only");
  const old=controls.original_actions_1_through_7;
  need(old.original_nonzero_comparisons===39123&&old.original_internal_zero_guards===243&&old.heaviside_comparisons===6561&&old.source_contract_not_Torch_observation===true&&old.complete_transcript_sha256==="4c0709bd02f4a74b01293d1683424a27aab3213202e234aeb7f3d1e9799c4162","original45927 scalar SOURCE comparisons/guards unchanged");
  need(controls.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&controls.dtype==="int64"&&controls.requires_grad===false&&controls.overload==="pow.Tensor_Tensor"&&controls.pure_source_block_bound===256&&controls.original_scalar_parser_unchanged===true,"explicit fixed source I64 Tensor/Tensor domain");
  need(same(S.qualification,I.qualification)&&S.source_identity_and_structure_only===true&&S.original506_functional_admission_not_relabelled===true&&S.actual_HIA_compilation===false,"source qualification remains the exact fixed scope");
  for(const key of ["actual_HIA_compilation","actual_native_execution","actual_Torch","numerical_qualification","historical_qualification_transferred"])need(V[key]===false&&R[key]===false,"no execution qualification transfer "+key);
  need(R.full_PyTorch_qualification===false&&R.default_main800_changed===false&&controls.actual_HIA_compilation===false&&controls.actual_Torch_executed===false&&controls.actual_native_executed===false&&controls.all_previous_numerical_qualification_transferred===false,"no compiled/native/Torch/default/integrated qualification");
  const builder=raws["75f3101e540c4ea23386a9810b0a5f86e5a6b61a"],producer=raws["7b54f20e76698a9a0092af3519b3652462708050"],reader=raws["e72a4aeaf3a44e76207e20b9502411d1c14e2953"];
  need(builder.includes("external signature/effect mismatch: ")&&builder.includes('require(actual == sig and provider != entry["name"]')&&builder.includes("cyclic module imports")&&producer.includes("builder.check_sources(manifest, root, bind)"),"actual producer retains complete ABI/effects/DAG source checker");
  need(producer.includes('raw == encode(expected), "entire source report equals independent physical reconstruction"')&&reader.includes("observed == after_source and observed_client == after_client"),"actual complete readback/reconstruction gates remain exact");
  need(unsafePayloads.find(v=>v.role==="preflight-report-json").count===188&&unsafePayloads.find(v=>v.role==="source-read-json").count===140,"all unsafe physical timestamp integers preserved as exact lexemes");
  const unitTotals={core_functions:4230,core_blocks:43460,core_instructions:199784,all_unit_functions:units.reduce((n,[k,v])=>n+v.functions,0),all_unit_blocks:units.reduce((n,[k,v])=>n+v.blocks,0),all_unit_instructions:units.reduce((n,[k,v])=>n+v.instructions,0),global_exports:4241,physical_units:53,core_units:51,external_calls:22463,core_external_calls:22405,owners_external_calls:58,dependency_layers:layers.length};
  return {schema:"heptatorch.actual-power-source.independent-observed-review.v1",status:"PASS_COMPLETE_FIXED_ACTUAL_SOURCE_EVIDENCE_ONLY",check_count:checked.length,checks:checked,
    fixed_inputs:whole,fixed_input_count:whole.length,fixed_input_bytes:whole.reduce((n,v)=>n+v.bytes,0),
    origin:{run:C.run,job:C.job,head:C.head,attempt:C.run_attempt,workflow:C.workflow_path,job_name:C.job_name,context:CTX,steps:INT.job_metadata.steps.map(v=>({number:v.number,name:v.name,status:v.status,conclusion:v.conclusion}))},
    terminal:{identity:M.whole_identity,manifest:p("02c63d651f1d6406bb31aefc18e89a8c0b953aa0"),parts:M.parts,whole_text_roles:31,whole_binary_roles:0,index_only_roles:2,missing_failure_roles:3,part_count:91,frame_count:127,emitted_frame_bytes:protocolBytes,console_limit:2097152},
    availability:frameRoles.map(role=>byRole[role]?{role,mode:"whole-UTF8",identity:byRole[role].identity,parts:byRole[role].part_count}:indexes.some(v=>v.role===role)?{role,mode:"index-only",metadata:indexes.find(v=>v.role===role)}:{role,mode:"missing",metadata:missing.find(v=>v.role===role)}),
    unsafe_integer_handling:{original_bytes_preserved:true,method:"fixed strict JSON codec preserves unsafe integer lexemes as decimal strings within explicit marker objects",payloads:unsafePayloads,frame_metadata_unsafe_integers:unsafeMetadata.length},
    process_observations:processes,actual_preflight:{files:93,python_files:39,bytes:20736527,status:PF.status},source_readback_identity:byRole["source-read-json"].identity,
    source_observation:{profile:S.profile,runtime:S.runtime,totals:unitTotals,manifest:p("46309b8de65323eb5e9f1a07dbd4b848dc0526d8"),unit_records:compactUnits,module_dependency_layers:layers,complete_source71:V.complete_final_source_identities,complete_client14:V.complete_final_client_identities,limits:S.all14_limits,unchanged_original_objects:S.unchanged_original_objects,complete_compiled_output_python:29,original86_facts:86,selected260_facts:260,regression263_facts:263},
    observed_regressions:{actual_original_rejection:V.actual_original_rejection,exact_fixed_field_shapes:V.fixed_field_shapes,complete_client_inverse_controls:V.complete_client_inverse_controls,both_full_source_comparisons_reached:V.both_full_source_comparisons_reached,complete_materialized_outputs_equal:V.complete_materialized_outputs_equal},
    source_controls:{scalar437:controls.complete_scalar_power_observations,public_routes9:controls.complete_public_client_routes,command8:controls.complete_ordinary_command_observations,fill8:controls.complete_ordinary_fill_observations,original_actions_1_through_7:old,original_recipes50:controls.complete_original50_recipes,original_action_population183:183},
    qualification:{actual_CPython_SOURCE_observed:true,actual_HIA_compilation:false,actual_Torch:false,actual_native_execution:false,numerical_qualification:false,whole_PyTorch_qualification:false,integrated_or_F64_or_root_seed_or_power111_qualification:false,new_runtime_tests_performed:false,new_Actions_or_log_or_artifact_reads:false,refs_changed:false},
    boundaries:["The original raw SOURCE.json and recovery report are INDEX_ONLY in the captured terminal; their omitted bytes are not reconstructed or claimed as whole originals.","The complete source-read.json contains the full parsed SOURCE report value and separately binds its original raw identity. All reported source/unit/client facts are checked as observed readback evidence; native compilation was not run.","The current review reads only immutable capture/part/code blobs and validates already existing observations. It does not rerun Python SOURCE, HIA, Torch, native arithmetic, or new test cases.","The source artifact is pow36fe derived from775ed, with45 original-object expectations. Integrateda2bc, F64 leaf successors,53 cold builds, portable37x3 native results and full PyTorch equivalence are outside this result.","The recorded PID/starttime and stop validations are historical observations, not a fresh inspection of the past runner process table."]};
}
