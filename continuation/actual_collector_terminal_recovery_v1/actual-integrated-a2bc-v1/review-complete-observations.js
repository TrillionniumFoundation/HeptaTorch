const FIXED={
  "schema": "heptatorch.actual-integrated-a2bc.complete-observations.v1",
  "captures": [
    {
      "name": "heaviside",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v765/11d3efe610c1c6584f2e31ac846cc951d878b03a/159862915832capture.json",
        "blob_sha": "d2b79718c27adb597f0ebaa3828d2c0529894d51",
        "bytes": 6388,
        "sha256": "9870591973396f97931c0f7f293d90e3dda7102546d4be715c609066ea9746d1"
      },
      "job": 159862915832,
      "counts": [
        56,
        0,
        3,
        213
      ],
      "supervisors": 11
    },
    {
      "name": "f64",
      "pin": {
        "path": "continuation/actual_collector_terminal_recovery_v1/activation-v765/11d3efe610c1c6584f2e31ac846cc951d878b03a/159862916392capture.json",
        "blob_sha": "3fdbd99f38f239f4331d42f958e67f2ac73aff3a",
        "bytes": 8232,
        "sha256": "a92a34c01a6b607f47a1537d81b5f94d414d496a52549180f345630a80d62f47"
      },
      "job": 159862916392,
      "counts": [
        169,
        0,
        54,
        117
      ],
      "supervisors": 16
    }
  ],
  "decoder": {
    "path": "continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js",
    "blob_sha": "c68f14a0fbaecd5320ea9d30a325b64d85ce5265",
    "bytes": 4185,
    "sha256": "6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"
  },
  "strict": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-integrated-a2bc-v1/exact-integer-json-codec.js",
    "blob_sha": "d71afe3c33ec76534d196951a98409513fd7d636",
    "bytes": 9309,
    "sha256": "be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"
  },
  "cases": {"blob_sha":"0e7c7995a148ef176d83c7976a3e38522d693ed7","bytes":13332,"path":"continuation/public_backward_retain_none_v1/native-v1/cases.py","sha256":"6918eb54889ad46afc5e19e95e51eda46f7c18ddfb8b14032c1b2cd2546ed1e1"},
  "run": 51713476124,
  "attempt": 1,
  "head": "11d3efe610c1c6584f2e31ac846cc951d878b03a",
  "workflow": ".github/workflows/hia-integrated-operator-profile.yml",
  "profile": "operator-inputs-gc-f64-leaf-heaviside-power-v1",
  "runtime": {
    "blob_sha": "a2bc0a6b6c001b4ec84d220f84dd51704541d3b1",
    "bytes": 14698981,
    "sha256": "19e4bb07b0f2b3d487a07bc83d0e8d1b3cf53ee90063312d4b1220bd2ee4ce03"
  },
  "binary": {
    "blob_sha": "5674e279f77a1e81736bf620a85d7b31241d3f2d",
    "bytes": 16236544,
    "sha256": "ee620023096739a987dc35333662030c0e15dd2a6c6e36e5de88400f57a85f31"
  },
  "manifest_sha256": "b6e70793d9a804b3bf4b6c298a20343d09cdd6f42728851468558d0657a84ba9",
  "reference_build": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
  "source_semantics": "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
  "limits": {
    "blocks": 2560,
    "blocks_per_function": 256,
    "functions": 256,
    "image_bytes": 16777216,
    "instructions": 8192,
    "link_bytes": 33554432,
    "object_bytes": 1048576,
    "objects": 64,
    "parameters": 16,
    "results": 3,
    "source_bytes": 1048576,
    "stack_bytes": 8388608,
    "stack_path_bytes": 8384512,
    "stack_reserve_bytes": 4096
  }
};
return (async function reviewCompleteObservations(IO,H){
 "use strict";
 let checks=0;const readFiles=[],readSet=new Set(),checkGroups={};
 function need(v,m,g="observation"){checks++;checkGroups[g]=(checkGroups[g]||0)+1;if(!v)throw Error("actual-a2bc-observation: "+m);}
 function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
 const same=(a,b)=>canon(a)===canon(b),identity=v=>({blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256});
 function equalID(a,b){return ["blob_sha","bytes","sha256"].every(k=>b[k]===undefined||a[k]===b[k]);}
 async function read(pin){
   need(pin&&typeof pin.path==="string"&&pin.bytes<=1048576,"complete immutable pin within read bound","custody");
   const raw=await IO.read(pin);need(equalID(H.identity(raw),pin),"whole three-ID "+pin.path,"custody");
   if(!readSet.has(pin.path+"@"+pin.blob_sha)){readSet.add(pin.path+"@"+pin.blob_sha);readFiles.push(pin);}return raw;
 }
 const decoderRaw=await read(FIXED.decoder),codecRaw=await read(FIXED.strict);
 const Decoder=Function(decoderRaw+";return decoderFactory")()(H);
 const Codec=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 const parse=raw=>Codec.parseBody(raw);
 const casesRaw=await read(FIXED.cases);
 const comparableBody='def comparable(record):\n    need(record["status"] == "PASS_ACTUAL_PUBLIC_BACKWARD_CASE", "complete actual public case")\n    return {name: record[name] for name in ("case", "status", "snapshots", "steps")}\n';
 need(casesRaw.split(comparableBody).length===2,"complete fixed cases source contains exact original comparable function","case-source");
 function comparable(record){
   need(record.status==="PASS_ACTUAL_PUBLIC_BACKWARD_CASE","complete original case status before comparison","case-values");
   return Object.fromEntries(["case","status","snapshots","steps"].map(k=>[k,record[k]]));
 }
 let metadataSnapshots=0;
 function validateMetadata(value){
   if(!value||typeof value!=="object")return;
   if(!Array.isArray(value)&&Object.hasOwn(value,"logical_hex")&&Object.hasOwn(value,"physical_hex")){
     const names=["dtype","width","shape","strides","offset","storage_bytes","numel","logical_hex","physical_hex","requires_grad","is_leaf","version"];
     need(same(Object.keys(value).sort(),names.sort()),"original complete twelve snapshot fields","case-values");
     need((value.dtype===0&&value.width===4)||(value.dtype===4&&value.width===8),"observed fixed F32/F64 snapshot width","case-values");
     need(Array.isArray(value.shape)&&Array.isArray(value.strides)&&value.shape.length===value.strides.length&&value.shape.length<=1&&value.shape.concat(value.strides).every(x=>Number.isSafeInteger(x)&&x>=0),"observed fixed scalar/vector shape and strides","case-values");
     need(["offset","storage_bytes","numel","version"].every(k=>Number.isSafeInteger(value[k])&&value[k]>=0)&&typeof value.requires_grad==="boolean"&&typeof value.is_leaf==="boolean","exact observed snapshot metadata scalar types","case-values");
     need(typeof value.logical_hex==="string"&&typeof value.physical_hex==="string"&&/^(?:[0-9a-f]{2})*$/.test(value.logical_hex)&&/^(?:[0-9a-f]{2})*$/.test(value.physical_hex)&&value.logical_hex.length===value.numel*value.width*2&&value.physical_hex.length===value.storage_bytes*2&&value.shape.reduce((p,x)=>p*x,1)===value.numel,"entire observed logical/physical byte lengths and count","case-values");
     metadataSnapshots++;
   }
   if(Array.isArray(value))for(const v of value)validateMetadata(v);else for(const v of Object.values(value))validateMetadata(v);
 }

 function diff(a,b,p="$",out=[]){
   if(same(a,b))return out;
   if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b)){out.push({path:p,actual:a,expected:b});return out;}
   const keys=[...new Set([...Object.keys(a),...Object.keys(b)])].sort((x,y)=>Array.isArray(a)?Number(x)-Number(y):x.localeCompare(y));
   for(const k of keys){if(!Object.hasOwn(a,k)||!Object.hasOwn(b,k))out.push({path:p+(Array.isArray(a)?"["+k+"]":"."+k),actual_present:Object.hasOwn(a,k),expected_present:Object.hasOwn(b,k),actual:a[k]??null,expected:b[k]??null});else diff(a[k],b[k],p+(Array.isArray(a)?"["+k+"]":"."+k),out);}
   return out;
 }
 const complete=[];
 for(const spec of FIXED.captures){
   const captureRaw=await read(spec.pin),capture=parse(captureRaw).value;
   need(capture.run===FIXED.run&&capture.job===spec.job&&capture.head===FIXED.head&&capture.run_attempt===FIXED.attempt,"exact original run/job/head/attempt","capture");
   need(capture.workflow_path===FIXED.workflow&&capture.qualification_claimed===false&&capture.log_GET_count===1,"original capture boundary","capture");
   need(capture.original_job_conclusion==="failure"&&capture.original_run_conclusion==="failure","both original jobs failed","capture");
   const tm=capture.terminal,manifestRaw=await read(tm.manifest),manifest=parse(manifestRaw).value;
   need(tm.storage==="complete-UTF8-parts"&&same(manifest.whole_identity,tm.identity)&&same(manifest.parts,tm.parts),"complete terminal manifests agree","capture");
   need(tm.parts.length===(spec.name==="heaviside"?4:6),"fixed original part population","capture");
   let offset=0;const pieces=[];
   for(let j=0;j<tm.parts.length;j++){const row=tm.parts[j];need(row.ordinal===j&&row.byte_offset===offset,"ordered contiguous terminal byte offsets","capture");const raw=await read(row.pin);pieces.push(raw);offset+=H.utf8(raw).length;}
   const terminal=pieces.join("");need(offset===tm.identity.bytes&&equalID(H.identity(terminal),tm.identity),"complete joined original terminal three-ID","capture");
   const decoded=Decoder.decode(terminal,"OWNED_LEAF");
   need(same([decoded.rows.length,decoded.binary.length,decoded.indexes.length,decoded.missing.length],spec.counts),"exact whole/binary/index/missing census","frames");
   const wholeMap=new Map(decoded.rows.map(r=>[r.role,r])),frameLedger=[],frameTokens=[],roles=new Set(),exactIndexes=[],exactMissing=[];
   let protocolBytes=0,active=null,partsSeen=0;
   for(const [lineNo,original] of terminal.split("\n").entries()){
     const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
     if(!line.startsWith("OWNED_LEAF-"))continue;
     const at=line.indexOf(" "),kind=line.slice("OWNED_LEAF-".length,at);
     need(at>0&&["COMPLETE","PART","INDEX_ONLY","MISSING"].includes(kind),"all protocol frames have recognized kind","frames");
     const packetRaw=line.slice(at+1),parsed=parse(packetRaw),v=parsed.value;
     need(v&&typeof v.role==="string","strict packet role","frames");
     need(kind==="INDEX_ONLY"||parsed.unsafe_integer_lexemes.length===0,"safe packet counters outside retained stat metadata","integers");
     if(parsed.unsafe_integer_lexemes.length)frameTokens.push({line:lineNo+1,kind,role:v.role,packet_identity:H.identity(packetRaw),unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});
     protocolBytes+=H.utf8(line+"\n").length;
     if(kind==="PART"){
       need(active&&v.role===active.role&&v.index===active.seen&&v.index<active.parts,"parts belong to current role in exact order","frames");
       active.seen++;partsSeen++;if(active.seen===active.parts)active=null;
       continue;
     }
     need(active===null&&!roles.has(v.role),"complete prior role and unique current role","frames");roles.add(v.role);
     if(kind==="COMPLETE"){
       const row=wholeMap.get(v.role);need(row&&equalID(row.identity,v.identity)&&row.part_count===v.parts,"whole decoded role equals strict header","frames");
       active={role:v.role,parts:v.parts,seen:0};
       frameLedger.push({line:lineNo+1,role:v.role,mode:"whole-utf8",identity:row.identity,parts:row.part_count});
     }else if(kind==="INDEX_ONLY"){
       need(v.complete_local_file_retained===true&&v.complete_file_read===true&&v.partial_payload_emitted===false&&v.console_bytes_limit===2097152,"index is metadata only; no payload recovered","frames");
       exactIndexes.push(v);frameLedger.push({line:lineNo+1,role:v.role,mode:"index-only",packet:v});
     }else{
       need(v.complete_file_retained===false&&typeof v.path==="string","missing role remains missing","frames");
       exactMissing.push(v);frameLedger.push({line:lineNo+1,role:v.role,mode:"missing",packet:v});
     }
   }
   need(active===null&&protocolBytes<=2097152,"all frame parts complete within original emission budget","frames");
   need(roles.size===spec.counts.reduce((a,b)=>a+b,0)&&exactIndexes.length===spec.counts[2]&&exactMissing.length===spec.counts[3],"complete non-overlapping role ledger","frames");
   need(same(exactIndexes.map(x=>x.role),decoded.indexes.map(x=>x.role))&&same(exactMissing.map(x=>x.role),decoded.missing.map(x=>x.role)),"strict lossless packet census equals original decoder","frames");
   const docs={},parsedInventory=[],bodyTokens=[],jsonSequences=[],textEmbedded=[];
   const sequenceRoles=new Set(["recovery-parent-runner.stdout","recovery-driver-runner.stdout","profile-recovery-parent-runner.stdout","profile-recovery-driver-runner.stdout"]);
   const textRoles=new Set(["stage-reference-prepare-runner.stdout","stage-native-a-runner.stderr","stage-native-b-runner.stderr","prepare-evidence-complete-reference-dependencies.lock"]);
   for(const row of decoded.rows){
     need(equalID(H.identity(row.raw),row.identity),"complete role raw identity "+row.role,"whole-body");
     let format="empty",value=null,unsafe=[];
     if(row.raw.trim()){
       if(sequenceRoles.has(row.role)){
         format="json-lines";const lines=row.raw.split("\n"),values=[];
         for(let line=0;line<lines.length;line++)if(lines[line].trim()){const parsed=parse(lines[line]);values.push(parsed.value);if(parsed.unsafe_integer_lexemes.length)bodyTokens.push({role:row.role,line:line+1,raw_identity:H.identity(lines[line]),unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});}
         need(values.length===2,"original recovery stdout contains two complete JSON documents","whole-body");
         jsonSequences.push({role:row.role,identity:row.identity,values});value=values;
       }else if(textRoles.has(row.role)){
         format="complete-text";const embedded=[];
         for(const [line,l]of row.raw.split("\n").entries())if(/^\s*[\[{]/.test(l)){
           const parsed=parse(l);embedded.push({line:line+1,identity:H.identity(l),value:parsed.value});
           if(parsed.unsafe_integer_lexemes.length)bodyTokens.push({role:row.role,line:line+1,raw_identity:H.identity(l),unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});
         }
         if(embedded.length)textEmbedded.push({role:row.role,identity:row.identity,complete_json_lines:embedded});
       }else{
         const parsed=parse(row.raw);format="complete-json";value=parsed.value;unsafe=parsed.unsafe_integer_lexemes;docs[row.role]=value;
         if(unsafe.length)bodyTokens.push({role:row.role,raw_identity:row.identity,unsafe_integer_lexemes:unsafe});
       }
     }
     parsedInventory.push({role:row.role,identity:row.identity,format,top_level_keys:value&&typeof value==="object"&&!Array.isArray(value)?Object.keys(value):null,schema:value?.schema??null,status:value?.status??null,unsafe_integer_count:unsafe.length});
   }
   const receipts=[];
   for(const row of decoded.rows.filter(r=>r.role.endsWith("-runner.json")||r.role==="private-reference-child-json")){
     const v=docs[row.role];need(v&&v.started===true&&Number.isSafeInteger(v.pid)&&v.pid>0,"original process started with exact PID","stops");
     need(v.exit_code===0||v.exit_code===1,"recorded permitted terminal exit including real failure","stops");
     need(v.stdout_EOF===true&&v.stderr_EOF===true&&same(v.cleanup_errors,[])&&same(v.running_descendants_after_cleanup,[])&&v.forced_cleanup===false&&same(v.terminated_process_groups,[]),"original process group and streams fully stopped","stops");
     need(v.termination_method==="exact-PID-starttime-and-pidfd-signals"&&Array.isArray(v.tracked_processes)&&v.tracked_processes.some(p=>p.pid===v.pid&&Number.isSafeInteger(p.start_ticks)),"original exact-incarnation stop method","stops");
     need(!v.timed_out&&!v.execution_error&&Number.isFinite(v.elapsed_seconds)&&v.elapsed_seconds>=0&&v.elapsed_seconds<=v.timeout_seconds,"original child did not time out","stops");
     const base=row.role==="private-reference-child-json"?"private-reference-child":row.role.slice(0,-5);
     const stdoutRole=base+(row.role==="private-reference-child-json"?"-stdout":".stdout"),stderrRole=base+(row.role==="private-reference-child-json"?"-stderr":".stderr");
     const stdout=wholeMap.get(stdoutRole),stderr=wholeMap.get(stderrRole);
     need(stdout&&stderr&&stdout.identity.bytes===v.stdout_bytes&&stdout.identity.sha256===v.stdout_sha256&&stderr.identity.bytes===v.stderr_bytes&&stderr.identity.sha256===v.stderr_sha256,"complete original receipt streams bind whole bytes","stops");
     const mirror=row.role.endsWith("-runner.json")?wholeMap.get(row.role.replace(/-runner\.json$/,"-supervisor-mirror.stdout")):null;
     if(mirror)need(mirror.raw===stdout.raw,"complete supervisor stdout mirror is exact","stops");
     receipts.push({role:row.role,identity:row.identity,argv:v.argv,pid:v.pid,tracked_processes:v.tracked_processes,exit_code:v.exit_code,timeout_seconds:v.timeout_seconds,elapsed_seconds:v.elapsed_seconds,stdout:stdout.identity,stderr:stderr.identity,forced_cleanup:false,cleanup_errors:[],running_descendants_after_cleanup:[],stdout_EOF:true,stderr_EOF:true,termination_method:v.termination_method});
   }
   need(receipts.length===spec.supervisors,"all available complete supervisor receipts accounted for","stops");
   const reportRole=spec.name==="heaviside"?"workflow-report-json":"workflow-report",wf=docs[reportRole];
   need(wf.status===(spec.name==="heaviside"?"FAIL_ACTUAL_PUBLIC_HEAVISIDE_PROFILE_PRESERVED":"FAIL_ACTUAL_F64_PRIVATE_LEAF_PRESERVED")&&wf.profile===FIXED.profile&&wf.full_PyTorch_qualification===false,"failed old integrated workflow scope","workflow");
   const phaseExpected=spec.name==="heaviside"?[["python-source",300,"PASS"],["build",4200,"PASS"],["read",600,"PASS"],["install",600,"PASS"],["functional",600,"FAIL"]]:[["client-source",600,"PASS"],["reference-source",600,"PASS"],["runtime-controls",600,"PASS"],["build",4200,"PASS"],["read",600,"PASS"],["reference-prepare",2040,"PASS"],["actual-reference",2040,"PASS"],["native-a",600,"FAIL"],["native-b",600,"FAIL"]];
   need(same(wf.phases.map(p=>[p.label,p.seconds,p.status]),phaseExpected),"exact executed phase sequence and original budgets","workflow");
   const phases=[];
   for(const p of wf.phases){
     const role="stage-"+p.label+"-runner.json",receipt=docs[role],whole=wholeMap.get(role);
     need(same(p.argv,receipt.argv)&&p.seconds===receipt.timeout_seconds,"phase actual argv and original timeout","workflow");
     need(receipt.exit_code===(p.status==="PASS"?0:1),"phase status agrees with stopped child exit","workflow");
     if(p.terminal){
       need(p.terminal.all_exact_incarnations_stopped===true&&same(p.terminal.value,receipt)&&equalID(whole.identity,p.terminal.receipt),"phase embeds exact complete original stop receipt","workflow");
       for(const stream of ["stdout","stderr"])need(equalID(wholeMap.get("stage-"+p.label+"-runner."+stream).identity,p.terminal.complete_streams[stream]),"phase complete stream identity","workflow");
     }else need(spec.name==="heaviside"&&p.label==="functional","only original failing smoke has no successful parent stop wrapper","workflow");
     phases.push({label:p.label,status:p.status,seconds:p.seconds,receipt:whole.identity,actual_argv:p.argv,exit_code:receipt.exit_code,complete_original_receipt_validated:true,parent_embedded_stop_available:!!p.terminal});
   }
   need(docs["workflow-exit"]===1&&docs["preflight-exit"]===0,"original preflight success and workflow failure exit files","workflow");
   const modeByRole=Object.fromEntries(frameLedger.map(r=>[r.role,r.mode]));
   complete.push({spec,capture,terminal_identity:tm.identity,terminal_manifest:tm.manifest,terminal_parts:tm.parts,frameLedger,frameTokens,protocolBytes,partsSeen,decoded,wholeMap,docs,parsedInventory,bodyTokens,jsonSequences,textEmbedded,receipts,phases,modeByRole,workflow_report_role:reportRole});
 }
 const hv=complete[0],fv=complete[1],hd=hv.docs,fd=fv.docs;
 const cold=[];
 for(const image of ["a","b"]){
   const role="cold-"+image+"-build",report=hd[role];
   need(report.status==="PASS_NATIVE_BUILD_ONLY"&&report.source_sha256===FIXED.runtime.sha256&&report.manifest_sha256===FIXED.manifest_sha256,"complete original cold source and manifest","cold");
   need(same([report.functions,report.blocks,report.instructions,report.units_planned],[4230,43460,199784,53]),"exact old a2bc counts; not root-seed successor","cold");
   need(same(report.limits,FIXED.limits)&&report.units.length===53&&new Set(report.units.map(x=>x.name)).size===53&&report.processes.length===54,"all original cold units and fourteen limits","cold");
   need(report.native_bytes===FIXED.binary.bytes&&report.native_sha256===FIXED.binary.sha256&&report.link_exit===0,"original cold native binary identity","cold");
   need(report.all_inputs_unchanged===true&&report.objects_reused===false&&report.result_executable_executed===false&&report.runtime_qualified===false&&report.torch_executed===false,"cold compilation remains build-only observation","cold");
   for(const u of report.units){
     const p=report.processes.find(p=>p.name===u.name);
     need(p&&p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.stderr_bytes===0,"complete recorded module compiler exit/streams","cold");
     need(u.compiler_exit===0&&u.compiler_stderr_bytes===0&&u.source_sha256===p.input_sha256&&u.object_bytes===p.stdout_bytes&&u.object_sha256===p.stdout_sha256,"whole build records source/object process binding","cold");
   }
   const link=report.processes[53];need(link.name==="link"&&link.started===true&&link.exit_code===0&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stderr_bytes===0&&link.stdout_bytes===FIXED.binary.bytes&&link.stdout_sha256===FIXED.binary.sha256,"complete original link receipt","cold");
   const summary=hd["cold-"+image+"-runner.stdout"],fsummary=fd["profile-cold-"+image+"-runner.stdout"];
   need(same(summary,fsummary)&&summary.native_sha256===FIXED.binary.sha256&&summary.source_sha256===FIXED.runtime.sha256&&summary.runtime_qualified===false,"both jobs' original cold stdout identities agree","cold");
   cold.push({image,whole_report_identity:hv.wholeMap.get(role).identity,counts:{functions:report.functions,blocks:report.blocks,instructions:report.instructions,units:report.units_planned},limits:report.limits,units:report.units,tool_processes:report.processes,recorded_native:FIXED.binary,f64_corresponding_build_report_mode:fv.modeByRole["profile-cold-"+image+"-build"],f64_whole_stdout_identity:fv.wholeMap.get("profile-cold-"+image+"-runner.stdout").identity});
 }
 need(same(hd["cold-a-build"].units,hd["cold-b-build"].units),"complete cold unit/object reports exactly equal across images","cold");
 for(const item of [hv,fv]){
   for(const label of ["build","read"]){const summary=item.docs["stage-"+label+"-runner.stdout"];need(summary.profile===FIXED.profile&&equalID(summary.binary,FIXED.binary)&&summary.qualification.native_numeric_qualification===false,"complete build/read stdout exact old binary and nonqualification","cold");}
 }
 const smoke=hd["functional-report"],smokeReceipt=hd["stage-functional-runner.json"];
 need(smoke.status==="FAIL"&&smoke.cases.length===0&&smoke.passed_cases===0&&smoke.native_processes_observed===0&&smoke.actual_Torch_execution===false,"original standard-library smoke failed before any observed case/native","heaviside");
 need(smoke.error.type==="ValueError"&&smoke.error.message==="integrated SOURCE runs under actual CPython3.12 -I -S -B","precise original SOURCE flag assertion","heaviside");
 need(smokeReceipt.argv.slice(0,3).join(" ")==="/usr/bin/python3.12 -I -B"&&!smokeReceipt.argv.includes("-S")&&smokeReceipt.exit_code===1,"actual smoke argv lacks -S","heaviside");
 for(const token of ["functional_smoke.py","loader.open_profile","_profile.py","_read_full_profile","read_profile","read_source","source_value","source_controls.py","verify_source"])need(smoke.error.traceback.includes(token),"complete original traceback includes "+token,"heaviside");
 need(hd["workflow-report-json"].actual_fixed_Torch52===false&&hd["workflow-report-json"].actual_public_Heaviside52===false&&hd["workflow-report-json"].original_private_preparation_complete===false&&hd["workflow-report-json"].case_results.completed_cases.length===0&&hd["workflow-report-json"].case_results.original_native_report_absent===true,"Heaviside reference and native 52 never started","heaviside");
 need(hv.modeByRole["profile-report"]==="index-only"&&hv.modeByRole["materialized-source-report"]==="index-only"&&hv.modeByRole["install-complete-readback"]==="index-only","large Heaviside reports remain index-only","heaviside");
 const reference=fd["reference-child-report"],referenceCases=[];
 need(reference.status==="PASS_ACTUAL_FIXED_TORCH_BACKWARD28_46_CHILD"&&reference.actual_Torch_executed===true&&reference.native_HIA_executed===false&&reference.primary_failure===null&&same(reference.retention_failures,[]),"original complete actual reference child success","reference");
 need(reference.actual_oracle_build_commit===FIXED.reference_build&&reference.source_semantics_commit===FIXED.source_semantics&&reference.torch_identity.git_version===FIXED.reference_build&&FIXED.reference_build!==FIXED.source_semantics,"actual wheel identity distinct from source label and exact CPU31a build","reference");
 need(reference.cases.length===28&&reference.case_files.length===28&&same(reference.cases_source,FIXED.cases),"all original reference cases retained with whole exact cases source","reference");
 let attempts=0;
 for(let n=0;n<28;n++){
   const role="reference-case-"+String(n).padStart(2,"0"),v=fd[role],row=fv.wholeMap.get(role);
   need(v&&same(reference.cases[n],v)&&equalID(row.identity,reference.case_files[n]),"whole reference case matches complete child report/file identity","reference");
   need(v.status==="PASS_ACTUAL_PUBLIC_BACKWARD_CASE"&&Array.isArray(v.steps),"reference case terminal result","reference");validateMetadata(v);
   attempts+=v.case.steps.filter(x=>x.kind==="backward").length;
   referenceCases.push({ordinal:n,id:v.case.id,identity:row.identity,steps:v.steps.length,backward_attempts:v.case.steps.filter(x=>x.kind==="backward").length});
 }
 need(attempts===46,"original fixed 28 cases / 46 backward attempts","reference");
 const actualProcess=fd["reference-private-readback"].actual_process,referenceReceipt=fd["private-reference-child-json"];
 need(actualProcess.flags.no_site===0&&actualProcess.flags.isolated===1&&actualProcess.flags.dont_write_bytecode===1&&actualProcess.pid===referenceReceipt.pid&&same(actualProcess.argv,referenceReceipt.argv),"actual site-enabled Torch process bound to original stopped receipt","reference");
 const before=[],positive=[],failures=[],afterCases=[],transports=[];
 function cleanup(v,role){
   need(v.actual_public_audit===true&&same(v.empty_eight_tables,[0,0,0,0,0,0,0,0]),"original complete cleanup reports eight zero tables "+role,"native");
   need(v.owner&&v.owner.length===436880&&v.owner.raw.bytes===436880,"complete cleanup raw Owner descriptor retained","native");
 }
 for(const image of ["a","b"]){
   const beforeRole="native-"+image+"-before-report",v=fd[beforeRole];
   need(v.status==="PASS_COMPLETE_ACTUAL_BACKWARD_SESSION"&&v.original_before_client===true&&v.actual_native_HIA===true&&v.primary_failure===null&&same(v.retention_failures,[])&&v.cases.length===2&&v.complete_records.length===20&&v.complete_owners.length===47,"original two-before-client complete session","native");
   for(let n=0;n<2;n++){
     const role="native-"+image+"-before-case-"+String(n).padStart(2,"0"),c=fd[role];
     need(same(c,v.cases[n])&&c.error.type==="TypeError"&&c.error.message==="retain_graph must be bool"&&c.new_frames===0&&c.whole_owner_unchanged===true&&same(c.owner_before.raw,c.owner_after.raw),"original old-None refusal preserves complete reported Owner identity","native");
     cleanup(c.cleanup,role);before.push({image,ordinal:n,id:c.case.id,identity:fv.wholeMap.get(role).identity,error:c.error,new_frames:c.new_frames,whole_owner_unchanged:c.whole_owner_unchanged,cleanup:c.cleanup});
   }
   for(const phase of ["before","after"]){
     const role="native-"+image+"-"+phase+"-transport",t=fd[role],count=phase==="before"?21:750;
     need(t.attempted_frames===count&&t.completed_frames===count&&t.process_stopped===true&&t.clean_eof===true&&t.exit_code===0&&t.error===null&&t.automatic_request_retry===false&&same(t.cleanup_errors,[]),"complete original native transport reports clean stop","native");
     need(equalID(FIXED.binary,t.binary_before)&&equalID(FIXED.binary,t.binary_after),"native transport before/after binary identity","native");
     need(t.stderr.bytes===0&&t.stdout_after_responses.bytes===0,"native transport has no trailing output","native");
     transports.push({image,phase,report_identity:fv.wholeMap.get(role).identity,original_complete_report:t,payload_bytes_available_in_this_terminal:false});
   }
   const comparisonRole="native-"+image+"-after-comparison-at-failure",c=fd[comparisonRole],aliasRole="native-"+image+"-after-comparison-14";
   need(same(c,fd[aliasRole])&&fv.wholeMap.get(comparisonRole).raw===fv.wholeMap.get(aliasRole).raw,"current failure observation and ordinal14 alias whole-byte equal","native");
   need(c.ordinal===14&&c.case.id==="float64/implicit-default"&&c.case.graph==="scalar-square"&&c.complete_comparable_equality===false&&c.original_assertion_unchanged===true,"original case14 failure and unchanged strict assertion","native");
   need(same(c.expected,fd["reference-case-14"]),"failure expected result equals complete actual reference case14","native");
   need(same(c.actual_comparable,comparable(c.actual))&&same(c.expected_comparable,comparable(c.expected)),"complete failure comparable is exact original four-field projection","native");validateMetadata(c.actual);validateMetadata(c.expected);
   const differences=diff(c.actual_comparable,c.expected_comparable);
   need(same(differences,[{path:"$.steps[0].gradients.x.version",actual:0,expected:1}]),"entire complete comparable differs only gradient version0/1","native");
   need(c.actual_comparable.steps[0].gradients.x.logical_hex==="0000000000001040"&&c.expected_comparable.steps[0].gradients.x.logical_hex==="0000000000001040","both scalar gradients equal4.0 bytes","native");
   need(fv.modeByRole["native-"+image+"-after-report"]==="index-only"&&fv.modeByRole["native-"+image+"-after-case-27"]==="missing","after full report unavailable and case27 never retained","native");
   const failure=fd["native-"+image+"-after-failure"],outer=fd["native-"+image+"-failure"];
   need(failure.type==="ValueError"&&outer.type==="ValueError"&&failure.message==="all complete actual public results, gradients, layout, version and lifecycle equal fixed Torch"&&outer.message===failure.message,"original strict numeric failure preserved","native");
   failures.push({image,ordinal:14,case:c.case,comparison_identity:fv.wholeMap.get(comparisonRole).identity,alias_identity:fv.wholeMap.get(aliasRole).identity,complete_comparable_differences:differences,actual_comparable:c.actual_comparable,expected_comparable:c.expected_comparable,actual_complete_result:c.actual,expected_complete_result:c.expected,inner_failure:failure,outer_failure:outer,case27_native_reached:false});
   for(const row of fv.decoded.rows.filter(r=>new RegExp("^native-"+image+"-after-comparison-\\d\\d$").test(r.role))){
     const p=fd[row.role];if(p.ordinal===14)continue;
     need(p.complete_comparable_equality===true&&same(p.actual_comparable,p.expected_comparable)&&same(p.expected,fd["reference-case-"+String(p.ordinal).padStart(2,"0")]),"all available complete positive comparison values agree with original reference","native");
     need(same(p.actual_comparable,comparable(p.actual))&&same(p.expected_comparable,comparable(p.expected)),"positive comparable is exact original four-field projection","native");
     positive.push({image,ordinal:p.ordinal,id:p.case.id,identity:row.identity,complete_comparable_equality:true});
   }
   for(const row of fv.decoded.rows.filter(r=>new RegExp("^native-"+image+"-after-case-\\d\\d$").test(r.role))){
     const ordinal=Number(row.role.slice(-2)),p=fd[row.role];
     need(p.full_comparable_equality===true&&same(p.actual_reference,fd["reference-case-"+String(ordinal).padStart(2,"0")]),"whole retained successful native case references complete original case","native");
     need(same(comparable(p.case_result),comparable(p.actual_reference)),"all complete native case values/metadata/version/lifecycle match exact original comparable","native");validateMetadata(p.case_result);
     cleanup(p.cleanup,row.role);
     afterCases.push({image,ordinal,id:p.case_result.case.id,identity:row.identity,full_comparable_equality:true,original_errors:p.case_result.original_errors,cleanup:p.cleanup});
   }
 }
 need(positive.length===16&&same(positive.filter(x=>x.image==="a").map(x=>x.ordinal),[0,1,2,3,4,5,11,12])&&same(positive.filter(x=>x.image==="b").map(x=>x.ordinal),[0,1,2,3,4,5,11,12]),"sixteen available complete positive comparisons; indexes excluded","native");
 need(afterCases.length===23&&before.length===4&&transports.length===4,"available original case/transport census only","native");
 need(fd["workflow-report"].native_image_observations["native-a"]===true&&fd["workflow-report"].native_image_observations["native-b"]===true&&fd["workflow-report"].native_image_qualified["native-a"]===false&&fd["workflow-report"].native_image_qualified["native-b"]===false&&fd["workflow-report"].native_numeric_qualification===false,"both actual images observed and unqualified","native");
 for(const image of ["a","b"]){
   const phase=fd["workflow-report"].phases.find(x=>x.label==="native-"+image);
   need(phase.argv.slice(1,4).join(" ")==="-I -S -B","actual native child uses strict source flags","native");
   const bp=phase.argv.indexOf("--binary-pin"),pin=parse(phase.argv[bp+1]).value;need(equalID(pin,FIXED.binary),"native actual argv fixed binary pin","native");
   need(phase.post_child_complete_profile_and_reference&&fv.modeByRole["native-"+image+"-post-profile"]==="index-only"&&fv.modeByRole["native-"+image+"-post-reference"]==="index-only","post-child readback metadata present; whole payload not claimed","native");
 }
 const publicJobs=complete.map(x=>({
   name:x.spec.name,capture:x.spec.pin,run:x.capture.run,job:x.capture.job,attempt:x.capture.run_attempt,head:x.capture.head,workflow:x.capture.workflow_path,original_job_name:x.capture.job_name,original_job_conclusion:x.capture.original_job_conclusion,original_failure_steps:x.capture.original_failure_steps,
   terminal_identity:x.terminal_identity,terminal_manifest:x.terminal_manifest,terminal_parts:x.terminal_parts,
   census:{whole_utf8:x.decoded.rows.length,whole_binary:x.decoded.binary.length,index_only:x.spec.counts[2],missing:x.spec.counts[3],complete_decoded_bytes:x.decoded.rows.reduce((s,r)=>s+r.identity.bytes,0),protocol_bytes:x.protocolBytes,part_frames:x.partsSeen},
   complete_role_ledger:x.frameLedger,whole_body_inventory:x.parsedInventory,
   exact_integer_lexemes:{frame_packets:x.frameTokens,whole_bodies:x.bodyTokens,never_coerced_to_rounded_Number:true},
   complete_json_sequences:x.jsonSequences,complete_json_lines_in_text:x.textEmbedded,
   complete_original_supervisor_observations:x.receipts,phases:x.phases,
   workflow_report_identity:x.wholeMap.get(x.workflow_report_role).identity
 }));
 return {
   schema:FIXED.schema,status:"PASS_COMPLETE_ORIGINAL_OBSERVATION_READ_WITH_BOTH_ORIGINAL_JOBS_FAILED",
   checks,check_groups:checkGroups,original_case_comparable_source:{pin:FIXED.cases,complete_function:comparableBody,validated_metadata_snapshot_occurrences:metadataSnapshots},read_custody:{whole_files:readFiles.length,whole_bytes:readFiles.reduce((s,r)=>s+r.bytes,0),files:readFiles,actions_log_GETs_this_review:0,artifact_GETs_this_review:0,refs_written:0,new_runtime_or_protocol_executions:0},
   scope:{observed_profile:FIXED.profile,source_identity_declared_in_complete_builds:FIXED.runtime,binary_identity_declared_in_complete_builds_and_native_receipts:FIXED.binary,all_original_whole_text_bodies_read:true,index_only_payloads_reconstructed:false,missing_payloads_reconstructed:false,actual_process_table_requeried:false},
   author_role:{observation_reader_author:"native_held_review",also_author_of_later_smoke_caller_single_literal_fix:true,that_fix_is_not_executed_or_qualified_by_this_observation:true,subsequent_86_SOURCE_authorship_does_not_transfer_qualification:true},
   jobs:publicJobs,cold_build_observations:cold,
   heaviside_observation:{original_complete_functional_failure:smoke,failed_argv:smokeReceipt.argv,complete_functional_receipt_identity:hv.wholeMap.get("stage-functional-runner.json").identity,installed_readback_mode:"index-only",actual_standard_library_smoke_cases_completed:0,actual_Torch52_started:false,actual_public_Heaviside52_started:false,diagnosis:"The original standard-library three-case smoke was launched with -I -B. Its installed loader re-entered the unchanged strict SOURCE reader, which required actual CPython3.12 -I -S -B and rejected the current flags before any native smoke or Torch52 case. The independent observation does not demonstrate the later caller fix."},
   f64_observation:{reference:{complete_child_report_identity:fv.wholeMap.get("reference-child-report").identity,actual_build_commit:reference.actual_oracle_build_commit,source_semantics_label:reference.source_semantics_commit,exact_31a_CPU_build_proven:false,cases:referenceCases,backward_attempts:attempts,actual_process:actualProcess,recorded_eleven_checks:reference.torch_identity.original_eleven_predicates.checks},original_before_cases:before,whole_positive_comparisons:positive,whole_success_case_carriers:afterCases,current_failures:failures,complete_original_transport_reports:transports,case27_native_results_available:false},
   qualification:{both_original_jobs_success:false,old_a2bc_full_native_regression_pass:false,Heaviside52_pass:false,F64_28_46_pass:false,root_seed86_qualified:false,root_seed273f_qualified:false,integrated_current_qualified:false,exact_CPU31a_qualified:false,whole_PyTorch_qualified:false,new_fix_executed:false},
   limitations:[
     "Every whole emitted UTF8 body is identity-checked and parsed where it is JSON. Complete JSON sequences and complete JSON lines inside preparation stdout are retained separately.",
     "INDEX_ONLY packets retain exact integer lexemes and full metadata, but their file bytes are unavailable to this review. MISSING roles remain absent.",
     "The two complete Heaviside cold build reports include all53 module records and54 recorded compiler/link processes per image. F64 cold build reports are INDEX_ONLY; its complete supervisor receipts and stdout declarations are inspected without substituting the Heaviside reports for them.",
     "Native frame binaries, complete after REPORT files, and raw/compressed Owner files are not whole payloads here. Only complete transport reports, available case carriers, and their recorded identities/zero-table claims are verified.",
     "The reference is the recorded d0f2 wheel build. A 31a source-semantics label or recorded release-equivalence text is not a successful exact31a CPU build receipt.",
     "Original observed stop proofs are read; this review does not execute processes, query old process tables, fetch logs/artifacts, run new cases, or qualify later fixes."
   ]
 };
});
