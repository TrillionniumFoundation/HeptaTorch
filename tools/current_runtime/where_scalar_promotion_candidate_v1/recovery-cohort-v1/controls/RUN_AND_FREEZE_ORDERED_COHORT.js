async function(start,end){
 const root="/tmp/heptatorch-where-scalar-promotion-recovery-v1";
 const freeze=eval("("+load("where-freeze-case")+")");
 for(let i=start;i<=end;i++){
  if(load("where-recovery-case-"+String(i).padStart(2,"0")))throw Error("already completed case");
  let z=await tools.exec_command({cmd:"python3 "+root+"/controls/RUN_ONE.py --label recovery-case"+String(i).padStart(2,"0")+" --script CHECK_PUBLIC_CASE.recovery-v1.py "+i,yield_time_ms:1000,max_output_tokens:1800});
  let output=z.output;
  while(z.session_id){z=await tools.write_stdin({session_id:z.session_id,chars:"",yield_time_ms:30000,max_output_tokens:1800});output+=z.output;}
  if(z.exit_code!==0){store("where-recovery-batch-failure",{index:i,phase:"original_VM_case",exit_code:z.exit_code,output});throw Error("actual case failed "+i+": "+output);}
  const terminal=JSON.parse(output.trim());store("where-recovery-terminal-observation-"+i,terminal);
  let sealed=await tools.exec_command({cmd:"python3 "+root+"/controls/SEAL_CASE.v2.py "+i,yield_time_ms:10000,max_output_tokens:6000});
  if(sealed.exit_code!==0){store("where-recovery-batch-failure",{index:i,phase:"seal",...sealed});throw Error("seal failed "+i+": "+sealed.output);}
  const data=JSON.parse(sealed.output.trim());
  const rec=await freeze(i,data.index);
  for(const row of rec.files.filter(x=>/\/PART/.test(x.path)))store("raw:"+row.git_blob_sha,null);
  text({index:i,status:rec.source_case_status,wall_seconds:rec.case_wall_seconds,CPU_seconds:rec.case_CPU_seconds,original_files:rec.original_files,archive_bytes:rec.archive.bytes,report_git:rec.files.find(x=>x.path.endsWith("/REPORT.json")).git_blob_sha,all_Git_custody:true});
  await yield_control();
 }
}
