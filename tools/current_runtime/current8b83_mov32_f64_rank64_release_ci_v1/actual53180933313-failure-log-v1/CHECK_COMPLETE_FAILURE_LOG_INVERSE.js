function verify53180933313(input,C,H){
  const need=(v,m)=>{if(!v)throw Error(m);};
  const hash=b=>({bytes:b.length,sha256:H(b).sha256});
  const samePin=(b,p)=>b.length===p.bytes&&H(b).sha256===p.sha256;
  const exactSmall=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function compactJson(raw){
    JSON.parse(raw); let s="",q=false,esc=false;
    for(const c of raw){if(q){s+=c;if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')q=false;}
      else if(c==='"'){q=true;s+=c;}else if(!/\s/.test(c))s+=c;}
    return s;
  }
  function member(raw,key){
    JSON.parse(raw); let p=0; const ws=()=>{while(/\s/.test(raw[p]||"")&&p<raw.length)p++;};
    function endAt(a){let q=false,e=false,depth=0;
      for(let i=a;i<raw.length;i++){let c=raw[i];
        if(q){if(e)e=false;else if(c==="\\")e=true;else if(c==='"'){q=false;if(depth===0)return i+1;}}
        else if(c==='"')q=true;
        else if(c==="{"||c==="[")depth++;
        else if(c==="}"||c==="]"){if(depth===0)return i;depth--;if(depth===0)return i+1;}
        else if(depth===0&&(c===","||/\s/.test(c)))return i;
      }return raw.length;
    }
    ws();need(raw[p++]==="{","top object");const seen=new Set();
    while(true){ws();if(raw[p]==="}")break;const ke=endAt(p),k=JSON.parse(raw.slice(p,ke));need(!seen.has(k),"duplicate top key");seen.add(k);p=ke;ws();need(raw[p++]===":","colon");ws();const ve=endAt(p),v=raw.slice(p,ve);if(k===key)return v;p=ve;ws();if(raw[p]===","){p++;continue;}need(raw[p]==="}","object separator");break;}throw Error("missing member "+key);
  }
  const head="3823ffe62e87fa49dc7927f10a61f1add3d62112",runid=53180933313,jobid=164684265635;
  const run=JSON.parse(input.run),jobs=JSON.parse(input.jobs),arts=JSON.parse(input.artifacts);
  need(run.id===runid&&run.head_sha===head&&run.run_attempt===1&&run.run_number===1&&run.status==="completed"&&run.conclusion==="failure","official run");
  need(jobs.jobs.length===1,"one job");const job=jobs.jobs[0];
  need(job.id===jobid&&job.status==="completed"&&job.conclusion==="failure","job failure");
  const statuses=new Map(job.steps.map(x=>[x.number,x.conclusion]));
  for(const i of[1,2,3,4,5,6,7,8,12,13,26,27])need(statuses.get(i)==="success","successful step "+i);
  need(statuses.get(9)==="failure"&&statuses.get(10)==="skipped"&&statuses.get(11)==="skipped","failure then skipped machine/final");
  const a=arts.artifacts.find(x=>x.id===18416819240);
  need(a&&a.size_in_bytes===18544719&&a.digest==="sha256:f320b232f8b73b5794e4f60c14ecd08652705fd570d159bd773bb373cce8699f","artifact identity");
  const rawFiles={},carriers=[],seen=new Set();let summary=null;
  for(const line of input.log.split("\n")){
    const mark="CURRENT110_CI_FILE ",k=line.indexOf(mark);
    if(k>=0){
      const raw=line.slice(k+mark.length),j=JSON.parse(raw);
      need(j.schema==="heptatorch.current110.complete-ci-log-file.v1"&&j.native_tools_executed_during_readback===false,"carrier kind");
      need(typeof j.name==="string"&&/^[a-zA-Z0-9_.\/-]+$/.test(j.name)&&!j.name.startsWith("/")&&!j.name.split("/").some(x=>!x||x===".."||x==="."),"safe name");
      need(!seen.has(j.name),"duplicate carrier");seen.add(j.name);
      const z=C.b64(j.base64);need(C.to64(z)===j.base64&&samePin(z,j.gzip),"whole canonical compressed carrier "+j.name);
      need(Number.isSafeInteger(j.file.bytes)&&j.file.bytes>=0&&j.file.bytes<=1048576,"original bound");
      const b=C.gunzip(z,j.file.bytes);need(samePin(b,j.file),"whole raw file "+j.name);
      const text=C.utf8(b);need(C.to64(C.bytes(text))===C.to64(b),"exact UTF8 roundtrip");rawFiles[j.name]=text;
      carriers.push({name:j.name,file:hash(b),gzip:hash(z),raw_carrier_utf8:hash(C.bytes(raw)),strict_gzip_crc32_isize_and_single_stream_EOF:true});
    }
    const mark2="CURRENT110_CI_READBACK ",t=line.indexOf(mark2);
    if(t>=0){need(summary===null,"single summary");summary=JSON.parse(line.slice(t+mark2.length));}
  }
  need(carriers.length===25&&summary&&summary.complete_files.length===25,"all25 original log carriers");
  for(let i=0;i<25;i++){const c=carriers[i],s=summary.complete_files[i];need(c.name===s.name&&exactSmall(c.file,s.file)&&exactSmall(c.gzip,s.gzip),"summary complete sequence");}
  need(summary.runtime_qualified===false&&summary.full_pytorch_rewrite_complete===false&&summary.missing_files_are_not_passes===true,"summary scope");
  const root="/home/runner/work/_temp/heptatorch-current8b83-mov32-f64-rank64-release-v1-53180933313-1/";
  const stages=[];
  for(const [stage,status,exit,nice]of[["source","PASS_COMPLETE110_SOURCE_ONLY",0,0],["toolchain","PASS_NEW_EXACT_TOOLCHAIN_BUILD",0,19],["native","FAIL",1,0]]){
    const rr=rawFiles[stage+"/REPORT.json"],cr=rawFiles[stage+"/CHILD.json"],lr=rawFiles[stage+"/OBSERVED_LIMITS.json"];
    const r=JSON.parse(rr),c=JSON.parse(cr),l=JSON.parse(lr);
    need(r.stage===stage&&r.status===status&&r.head===head&&r.runtime_qualified===false&&r.full_pytorch_rewrite_complete===false,"stage status");
    need(compactJson(member(rr,"process"))===compactJson(cr),"entire lossless process JSON including all64bit ns");
    need(compactJson(member(rr,"limits"))===compactJson(lr),"entire lossless limits JSON");
    need(c.exit_code===exit&&c.child_reaped===true&&c.stdout_EOF===true&&c.stderr_EOF===true&&c.all_child_processes_terminated===true,"child terminal");
    need(l.aggregate_memory_max_bytes===4294967296&&l.runtime_max_seconds===600&&l.nice===nice&&l.service_CPU_quota===null,"actual stage limits");
    need(l.service==="heptatorch-current110-"+stage+"-53180933313-1"&&l.properties.MemoryMax==="4294967296"&&l.properties.RuntimeMaxUSec==="10min"&&l.properties.KillMode==="control-group"&&l.properties.Nice===String(nice)&&l.properties.User==="runner"&&l.properties.CPUQuotaPerSecUSec==="infinity","all actual service properties");
    need(l.cgroup===l.properties.ControlGroup&&l.cgroup_membership==="0::"+l.cgroup+"\n","actual membership");
    for(const which of["stdout","stderr"]){need(c[which].path===root+stage+"/child."+which,"stream original role path");need(samePin(C.bytes(rawFiles[stage+"/child."+which]),c[which]),"entire stream");}
    need(c.stderr.bytes===0,"empty original stderr");
    stages.push({stage,status,exit_code:exit,elapsed_seconds:c.elapsed_seconds,observed_memory_bytes:l.aggregate_memory_max_bytes,observed_runtime_seconds:l.runtime_max_seconds,nice,whole_streams_and_lossless_64bit_identity_join:true});
  }
  const nr=JSON.parse(rawFiles["native/result/REPORT.json"]),handoff=JSON.parse(rawFiles["native/result/HANDOFF.json"]);
  need(nr.status==="FAIL_CI_FRESH_ORIGINAL65_BUILD"&&nr.native_execution===false&&nr.children.length===0,"no native process started");
  need(nr.error.type==="AssertionError"&&nr.error.traceback.includes("assert imported_calls==26768"),"exact first failed source-population assertion");
  need(handoff.build===null&&handoff.native===null&&handoff.native_execution===false&&handoff.qualification===null&&samePin(C.bytes(rawFiles["native/result/REPORT.json"]),handoff.report),"failure handoff");
  need(!seen.has("machine/REPORT.json")&&!seen.has("final/REPORT.json"),"no absent stage fabricated");
  return {schema:"heptatorch.current8b83.failure-log-whole-original-inverse.v1",status:"PASS_ORIGINAL_FAILURE_CUSTODY_NOT_RUNTIME",execution:"pure JavaScript read-only original GitHub UTF8/log/gzip inverse; no Python or native process",run_id:runid,attempt:1,head,job_id:jobid,official_conclusion:"failure",carriers,original_bytes:carriers.reduce((a,x)=>a+x.file.bytes,0),stages,first_failure:{controller:"SUPERVISED65.py",original_line:142,assertion:"assert imported_calls==26768",native_execution:false,children:0,elapsed_seconds:nr.elapsed_seconds},machine:"skipped",final:"skipped",archive:{id:a.id,bytes:a.size_in_bytes,sha256:a.digest.slice(7),whole_archive_bytes_independently_read:false,full_ZIP_CRC_SHA_EOF_not_yet_observed:true},original_json_and_64bit_ns_preserved_verbatim:true,runtime_qualified:false,full_SOURCE_admission:null,full_pytorch_rewrite_complete:false};
}
