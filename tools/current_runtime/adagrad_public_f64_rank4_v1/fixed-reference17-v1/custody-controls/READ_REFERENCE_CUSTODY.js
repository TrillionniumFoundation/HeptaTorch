async function VERIFY_REFERENCE_CUSTODY(C,read,indexIdentity,manifestIdentity){
 const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha===b.git_blob_sha;
 const start=Date.now(),ir=await read(indexIdentity.git_blob_sha);need(eq(C.pin(C.bytes(ir)),indexIdentity),"whole frozen index");
 const index=JSON.parse(ir),zip=new Uint8Array(index.original_archive.bytes);let offset=0;
 const partRows=[];
 for(let i=0;i<index.parts.length;i++){
  const p=index.parts[i];need(p.index===i&&p.offset===offset,"ordered complete part placement");
  const raw=await read(p.encoded.git_blob_sha);need(eq(C.pin(C.bytes(raw)),p.encoded)&&raw.endsWith("\n"),"complete encoded part pin");
  const d=C.b64(raw.slice(0,-1));need(eq(C.pin(d),p.decoded),"complete decoded part pin");zip.set(d,offset);offset+=d.length;
  partRows.push({index:i,encoded:p.encoded,decoded:p.decoded});
 }
 need(offset===zip.length&&eq(C.pin(zip),index.original_archive),"whole original ZIP pin");
 const mr=await read(manifestIdentity.git_blob_sha);need(eq(C.pin(C.bytes(mr)),manifestIdentity),"whole original manifest");
 const m=JSON.parse(mr),want=new Map(m.members.map(x=>[x.name,x]));need(want.size===m.members.length,"unique manifest population");
 want.set("MANIFEST.json",{content:manifestIdentity,mode:420});
 let report=null,terminal=null,plan=null;const cases=[],stages=new Map();
 const rows=C.zip(zip,{ZIP_members:index.members,expanded_bytes:index.decoded_bytes},(name,raw,row)=>{
  const w=want.get(name);need(w&&eq(row.content,w.content)&&(row.mode&4095)===w.mode,"whole member content and mode "+name);
  if(name==="MANIFEST.json")need(C.string(raw)===mr,"whole archive manifest");
  if(name==="result-v1/REPORT.json")report=JSON.parse(C.string(raw));
  if(name==="process-v1/TERMINAL.json")terminal=JSON.parse(C.string(raw));
  if(name==="controls/PLAN_F64_ADAGRAD17.json")plan=JSON.parse(C.string(raw));
  if(/^result-v1\/case-\d\d.RESULT.json$/.test(name))cases.push(JSON.parse(C.string(raw)));
  if(/^result-v1\/case-\d\d\/stage-\d\d.json$/.test(name))stages.set(name,row.content);
 });
 need(rows.length===want.size&&report&&terminal&&plan,"complete all roles");
 need(report.status==="PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153"&&report.completed_cases===17&&report.passed_cases===17&&report.completed_stages===153,"actual complete fixed observations");
 need(terminal.status==="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL"&&terminal.protocol_pass&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF&&terminal.cleanup_complete&&terminal.retry_count===0,"complete original process terminal");
 need(eq(terminal.worker_report,want.get("result-v1/REPORT.json").content),"terminal report join");
 need(report.site_before.files===15400&&report.site_before.bytes===794430212&&JSON.stringify(report.site_before)===JSON.stringify(report.site_after),"actual whole fixed site before/after");
 need(cases.length===17&&stages.size===153,"all independent original case and stage bodies");
 cases.sort((a,b)=>a.case-b.case);
 for(let i=0;i<17;i++){
  const c=cases[i];need(c.case===i&&c.status==="PASS_COMPLETE_REFERENCE_CASE"&&c.stages.length===9&&c.stage_custody.length===9&&c.ordinary_operation_exceptions.length===0&&c.default_dtype_restored,"whole ordinary successful case");
  for(let j=0;j<9;j++){const r=c.stage_custody[j];need(r.case===i&&r.stage===j&&eq(stages.get("result-v1/"+r.path),r.content)&&c.stages[j].stage===plan.stages[j],"every actual stage pin and original order");}
 }
 return {schema:"heptatorch.f64-adagrad17.independent-whole-git-custody.v1",status:"PASS_ALL10_GIT_PARTS_ALL195_ORIGINAL_MEMBERS_AND17_153_ROLES",archive:index.original_archive,manifest:manifestIdentity,parts:partRows,members:rows,case_count:cases.length,stage_count:stages.size,terminal:want.get("process-v1/TERMINAL.json").content,original_report:want.get("result-v1/REPORT.json").content,reference_scope:"fixed17 F64 rank0..4 ordinary observations only",no_Torch_or_native_or_VM_reexecuted:true,elapsed_ms:Date.now()-start};
}
