async function(start,end){
 const root="/tmp/heptatorch-where-scalar-promotion-recovery-attempt2-v1";
 const freeze=eval("("+load("where-freeze-attempt2-case")+")");
 for(let i=start;i<=end;i++){
  if(load("where-recovery-attempt2-case-"+String(i).padStart(2,"0")))throw Error("already completed attempt2 case");
  if(load("where-owner-pause-new-models")===true){store("where-attempt2-pause",{next_index:i,reason:"coordinator pause"});text({paused:true,next_index:i});return;}
  const check="from pathlib import Path\nimport json,os,hashlib\nm=dict(line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines());v=os.statvfs('/tmp');available=int(m['MemAvailable'].split()[0])*1024;free=v.f_bavail*v.f_frsize\nr={'case':"+i+",'MemAvailable_bytes':available,'tmp_available_bytes':free,'minimum_MemAvailable_bytes':1073741824,'minimum_tmp_available_bytes':268435456,'admit_new_process':available>=1073741824 and free>=268435456,'snapshot_not_hard_resource_enforcement':True};b=(json.dumps(r,sort_keys=True,indent=2)+'\\n').encode();p=Path('"+root+"/actual/PRELAUNCH_CASE"+String(i).padStart(2,"0")+".json');p.write_bytes(b);print(json.dumps({'report':{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()},**r}))\n";
  const pc=await tools.exec_command({cmd:"python3 -I -S -B - <<'PY'\n"+check+"PY",yield_time_ms:10000,max_output_tokens:1200});
  if(pc.exit_code!==0)throw Error("resource observation failed "+pc.output);
  const pre=JSON.parse(pc.output);store("where-attempt2-prelaunch-"+i,pre);
  if(!pre.admit_new_process){store("where-attempt2-pause",{next_index:i,reason:"resource snapshot below fixed conservative threshold",pre});text({paused:true,next_index:i,pre});return;}
  let z=await tools.exec_command({cmd:"python3 "+root+"/controls/RUN_ONE.py --label recovery-case"+String(i).padStart(2,"0")+" --script CHECK_PUBLIC_CASE.recovery-v1.py "+i,yield_time_ms:1000,max_output_tokens:1800});
  let output=z.output;store("where-attempt2-running",{index:i,session_id:z.session_id||null});
  while(z.session_id){z=await tools.write_stdin({session_id:z.session_id,chars:"",yield_time_ms:30000,max_output_tokens:1800});output+=z.output;}
  store("where-attempt2-running",null);
  if(z.exit_code!==0){store("where-attempt2-failure",{index:i,phase:"original_VM_case",exit_code:z.exit_code,output});throw Error("actual attempt2 case failed "+i+": "+output);}
  const terminal=JSON.parse(output.trim());store("where-attempt2-terminal-observation-"+i,terminal);
  const sealed=await tools.exec_command({cmd:"python3 "+root+"/controls/SEAL_CASE.v2.py "+i,yield_time_ms:10000,max_output_tokens:6000});
  if(sealed.exit_code!==0){store("where-attempt2-failure",{index:i,phase:"seal",...sealed});throw Error("attempt2 seal failed "+i+": "+sealed.output);}
  const data=JSON.parse(sealed.output.trim()),rec=await freeze(i,data.index);
  for(const row of rec.files.filter(x=>/\/PART/.test(x.path)))store("raw:"+row.git_blob_sha,null);
  const L=eval("("+load("where-read-local-utf8")+")"),U=eval("("+load("upload")+")");
  const praw=(await L(root+"/actual/PRELAUNCH_CASE"+String(i).padStart(2,"0")+".json",pre.report)).text;
  const prow=await U("tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-"+String(i).padStart(2,"0")+"/PRELAUNCH.json",praw);
  store("where-attempt2-prelaunch-row-"+i,prow);
  text({index:i,status:rec.source_case_status,wall_seconds:rec.case_wall_seconds,CPU_seconds:rec.case_CPU_seconds,original_files:rec.original_files,archive_bytes:rec.archive.bytes,report_git:rec.files.find(x=>x.path.endsWith("/REPORT.json")).git_blob_sha,all_Git_custody:true});
  await yield_control();
 }
}
