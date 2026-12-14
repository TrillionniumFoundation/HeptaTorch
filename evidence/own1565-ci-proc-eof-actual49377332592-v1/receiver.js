return function receiveProcEnvironmentRepair(log, run, jobs, expectedHead, U, lossless, pyJSON, sourceFiles){
  "use strict";
  function need(v,m){if(!v)throw Error(m);}
  function same(a,b){return U.canonical(a)===U.canonical(b);}
  need(typeof log==="string"&&U.utf8(log).length<=16777216,"bounded complete original repair log");
  need(run.head_sha===expectedHead&&/^[0-9a-f]{40}$/.test(expectedHead)
    &&run.path===".github/workflows/own1565-ci-proc-environment-repair-v1.yml"
    &&run.event==="push"&&run.run_attempt===1&&run.status==="completed","one exact new push attempt");
  need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].run_id===run.id
    &&jobs.jobs[0].head_sha===expectedHead&&jobs.jobs[0].name==="complete-environment-reader",
    "one exact original job");
  need(sourceFiles&&typeof sourceFiles["source-lock.json"]==="string","complete reviewed source files");
  const lock=JSON.parse(sourceFiles["source-lock.json"]);
  need(lock.schema==="heptatorch.own1565.proc-environment-repair-source-lock.v1"
    &&same(Object.keys(lock.files).sort(),Object.keys(sourceFiles).filter(k=>k!=="source-lock.json").sort()),
    "all reviewed independent source inputs");
  for(const [name,pin] of Object.entries(lock.files))need(same(U.pin(sourceFiles[name]),pin),"source input "+name);
  const originalMembers=JSON.parse(sourceFiles["original-artifact-members.json"]);
  const baseline=JSON.parse(sourceFiles["baseline.json"]);
  const frames=[];
  for(const line of log.split("\n")){
    const match=line.match(/^\uFEFF?\d{4}-\d{2}-\d{2}T[0-9:.]+Z HT_OWN1565_PROC_ENV_REPAIR_V1 (.*)\r?$/);
    if(match)frames.push(lossless(match[1].replace(/\r$/,"")));
  }
  if(!frames.length||frames.at(-1).kind!=="complete")
    return {result:{status:"INCOMPLETE_OR_FAILED_REPAIR_READBACK",run:run.id,job:jobs.jobs[0].id,
      workflow_conclusion:run.conclusion,original_log:U.pin(log),received_markers:frames.length,
      no_missing_body_inferred:true,new_product_qualification:false},bodies_base64:{}};
  const first=frames[0],manifest=frames[1],last=frames.at(-1);
  need(first.kind==="start"&&manifest.kind==="manifest"&&last.kind==="complete"
    &&first.run_id===String(run.id)&&first.attempt==="1"&&first.head===expectedHead
    &&first.product_executed===false&&first.original_product_conclusion==="failure",
    "complete scoped repair framing");
  need(frames.filter(x=>x.kind==="start").length===1&&frames.filter(x=>x.kind==="manifest").length===1
    &&frames.filter(x=>x.kind==="complete").length===1,"unique top-level framing");
  const known={};
  for(const row of originalMembers.files)known["artifact/original/"+row.path]={
    bytes:row.bytes,sha256:row.sha256,git_blob_sha1:row.git_blob_sha1,
    mode:row.path==="after/tools/compiler"||row.path==="after/tools/linker"?320:384};
  for(const [name,rel] of [["compiler","hepta-stack-budget/native/stack-module-compiler"],
    ["linker","hepta-current-entropy/generator-session-linker"]])
    known["tools-root/"+rel]=baseline.expected_tool_identities[name];
  const byName={},bodies={},offsets={},completed=new Set();
  let allBytes=0,selectedBytes=0,knownCount=0;
  need(Array.isArray(manifest.files)&&manifest.files.length<=128,"bounded complete output census");
  for(const row of manifest.files){
    need(typeof row.path==="string"&&row.path&&!row.path.startsWith("/")
      &&!row.path.includes("\\")&&!row.path.split("/").some(p=>!p||p==="."||p==="..")
      &&!Object.hasOwn(byName,row.path),"unique relative exact output path");
    need(Number.isSafeInteger(row.bytes)&&row.bytes>=0&&row.bytes<=2097152
      &&/^[a-f0-9]{64}$/.test(row.sha256)&&/^[a-f0-9]{40}$/.test(row.git_blob_sha1),
      "bounded complete output identity");
    need(row.physical_metadata.bytes===row.bytes&&row.physical_metadata.mode===row.mode
      &&row.physical_metadata.nlink===1,"independent original ordinary-file metadata");
    byName[row.path]=row;allBytes+=row.bytes;
    if(row.body_transport==="known-fixed-original-artifact"){
      need(Object.hasOwn(known,row.path)
        &&["bytes","sha256","git_blob_sha1","mode"].every(k=>row[k]===known[row.path][k]),
        "every omitted body is one fixed complete original artifact member");
      knownCount++;
    }else{
      need(row.body_transport==="full-log"&&row.mode===384,"all new full bodies with0600");
      bodies[row.path]=new Uint8Array(row.bytes);offsets[row.path]=0;selectedBytes+=row.bytes;
    }
  }
  need(allBytes<=16777216&&selectedBytes<=8388608&&manifest.all_file_count===manifest.files.length
    &&manifest.all_bytes===allBytes&&manifest.known_original_body_count===knownCount
    &&manifest.selected_file_count===Object.keys(bodies).length&&manifest.selected_bytes===selectedBytes,
    "complete census sums and exact scope");
  for(const frame of frames.slice(2,-1)){
    need(Object.hasOwn(bodies,frame.path)&&!completed.has(frame.path),"declared unfinished full body");
    if(frame.kind==="chunk"){
      const raw=U.unbase64(frame.base64),row=byName[frame.path];
      need(frame.offset===offsets[frame.path]&&raw.length===Math.min(8192,row.bytes-frame.offset)
        &&frame.bytes===raw.length&&U.sha256(raw)===frame.sha256&&raw.length>0,
        "every original part ordered exact bounds and hash");
      bodies[frame.path].set(raw,frame.offset);offsets[frame.path]+=raw.length;
    }else{
      need(frame.kind==="file-complete"&&offsets[frame.path]===byName[frame.path].bytes,
        "complete original file extent");
      const p=U.pin(bodies[frame.path]);
      need(["bytes","sha256","git_blob_sha1"].every(k=>p[k]===frame[k]&&p[k]===byName[frame.path][k]),
        "entire body complete Git and SHA identity");
      completed.add(frame.path);
    }
  }
  need(completed.size===Object.keys(bodies).length&&last.files===manifest.files.length
    &&last.selected_files===completed.size&&last.selected_bytes===selectedBytes
    &&last.new_product_qualification===false,"every new body complete");
  const parse=path=>{need(bodies[path],"required original JSON body "+path);return lossless(U.decode(bodies[path]));};
  const finalPath=last.status==="PASS_INDEPENDENT_REPAIRED_ENVIRONMENT_READERS_ONLY"?"result.json":"failure.json";
  need(same(last.result_pin,U.pin(bodies[finalPath])),"exact final result bytes");
  const report=parse(finalPath);
  need(report.status===last.status&&report.original_run===49344264769
    &&report.original_product_conclusion==="failure"&&report.product_SOURCE_executed===false
    &&report.product_cold_executed===false&&report.product_native_or_Torch_executed===false
    &&report.compiler_linker_executed===false&&report.historical_qualification_added===false,
    "new environment-only outcome and original failure preserved");
  need(report.head===expectedHead&&report.run_id===String(run.id)&&report.attempt==="1",
    "original complete result belongs to this exact new run");
  const lockPin=U.pin(sourceFiles["source-lock.json"]);
  need(["bytes","sha256","git_blob_sha1"].every(k=>report.input_lock[k]===lockPin[k])
    &&report.input_lock.mode===420&&report.input_lock.physical_metadata.nlink===1,
    "actual source lock identity");
  need(same(Object.keys(report.inputs).sort(),Object.keys(lock.files).sort()),"complete actual source scope");
  for(const [name,pin] of Object.entries(lock.files))
    need(["bytes","sha256","git_blob_sha1"].every(k=>report.inputs[name][k]===pin[k])
      &&report.inputs[name].mode===420&&report.inputs[name].physical_metadata.nlink===1,
      "actual complete source content and mode "+name);
  const pass=report.status==="PASS_INDEPENDENT_REPAIRED_ENVIRONMENT_READERS_ONLY";
  if(pass){
    need(run.conclusion==="success"&&jobs.jobs[0].conclusion==="success"
      &&knownCount===25&&report.full_compatibility_equal&&report.both_maps_actual_EOF,
      "successful exact independent scope and all originals accounted");
    const firstResult=parse("first/result.json"),lastResult=parse("last/result.json");
    need(same(firstResult.runtime.compatibility,lastResult.runtime.compatibility)
      &&firstResult.runtime.compatibility_sha256===lastResult.runtime.compatibility_sha256
      &&report.complete_runtime_compatibility_sha256===firstResult.runtime.compatibility_sha256,
      "entire new environment equality, no map projection");
    for(const [label,current] of [["first",firstResult],["last",lastResult]]){
      need(current.status==="PASS_COMPLETE_REPAIRED_RUNTIME_OBSERVATION_ONLY"
        &&current.product_executed===false&&current.tools_executed===false
        &&U.sha256(U.utf8(pyJSON(current.runtime.compatibility)))===current.runtime.compatibility_sha256,
        "full new environment canonical digest");
      for(const key of ["python","stdlib_sha256","tools"])
        need(same(current.runtime.compatibility[key],baseline.frozen_original_compatibility[key]),
          "original complete non-map content identity "+key);
      need(U.sha256(bodies[label+"/python-stdlib.json"])===current.runtime.compatibility.stdlib_sha256,
        "entire new stdlib text");
      const calls=parse(label+"/proc-read-calls.json");
      need(same(calls,current.proc_read_calls),"full original read records body");
      for(const call of calls){
        need(call.reads.length>0&&call.reads.at(-1).EOF===true&&call.reads.at(-1).bytes===0
          &&call.reads.slice(0,-1).every(x=>x.bytes>0&&!x.EOF)
          &&call.reads.every(x=>Number.isSafeInteger(x.requested)&&x.requested>0&&x.requested<=65536
            &&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&x.bytes<=x.requested)
          &&call.bytes===call.reads.reduce((n,x)=>n+x.bytes,0),"true original bounded EOF trace");
      }
      const pathMap={"/proc/self/maps":"python-process-maps.txt","/proc/meminfo":"meminfo.txt",
        "/proc/cpuinfo":"cpuinfo.txt","/proc/self/cgroup":"self-cgroup.txt"};
      for(const [proc,file] of Object.entries(pathMap)){
        const call= calls.find(x=>x.path===proc);
        need(call&&calls.filter(x=>x.path===proc).length===1,"one actual original proc call");
        const raw=bodies[label+"/"+file];need(raw&&raw.length===call.bytes,"full proc body extent");
        let at=0;for(const read of call.reads){
          const chunk=raw.subarray(at,at+read.bytes);
          need(same(U.pin(chunk),{bytes:read.bytes,sha256:read.sha256,git_blob_sha1:read.git_blob_sha1}),
            "every actual proc read binds the original full body");
          at+=read.bytes;
        }
        need(at===raw.length,"entire original proc stream");
      }
      for(const name of ["compiler","linker"])
        need(["bytes","sha256","git_blob_sha1","mode"].every(k=>
          current.compiler_and_linker[name][k]===baseline.expected_tool_identities[name][k]),"full unexecuted tools");
    }
  }
  return{result:{schema:"heptatorch.own1565.proc-repair-log-readback.v1",
    status:pass?"PASS_COMPLETE_INDEPENDENT_ENVIRONMENT_REPAIR_READBACK_ONLY":"COMPLETE_FAILED_ENVIRONMENT_REPAIR_READBACK",
    run:run.id,job:jobs.jobs[0].id,head:expectedHead,original_log:U.pin(log),
    files:manifest.files.length,all_bytes:allBytes,full_bodies:completed.size,full_body_bytes:selectedBytes,
    known_complete_original_bodies:knownCount,physical_integer_tokens_preserved:true,
    new_product_qualification:false,original_product_run:49344264769,original_product_conclusion:"failure",
    report:report.status},bodies_base64:Object.fromEntries(Object.entries(bodies).map(([k,v])=>[k,U.b64(v)])),
    manifest};
};