function parseOriginalPublicFailureArtifactDiagnostic(I,B,H) {
"use strict";
const checks=[];
function need(v,m){if(!v)throw Error(m);checks.push(m);}
function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","complete input "+p.path);const a=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>a[k]===p[k]),"whole input identity "+p.path);return raw;}
function equalID(a,b){return a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function b64encode(bytes){const out=[];for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((i+1<bytes.length?bytes[i+1]:0)<<8)|(i+2<bytes.length?bytes[i+2]:0);out.push(alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"="));}return out.join("");}
function b64decode(s){need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical complete base64 syntax");const pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let o=0;for(let i=0;i<s.length;i+=4){const n=(alphabet.indexOf(s[i])<<18)|(alphabet.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:alphabet.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:alphabet.indexOf(s[i+3]));if(o<out.length)out[o++]=(n>>>16)&255;if(o<out.length)out[o++]=(n>>>8)&255;if(o<out.length)out[o++]=n&255;}need(b64encode(out)===s,"base64 has canonical zero padding bits");return out;}
function strictUTF8(a){const out=[];for(let i=0;i<a.length;){const b=a[i++];let n,c,min;if(b<128){out.push(String.fromCharCode(b));continue;}if(b>=194&&b<=223){n=1;c=b&31;min=128;}else if(b>=224&&b<=239){n=2;c=b&15;min=2048;}else if(b>=240&&b<=244){n=3;c=b&7;min=65536;}else return null;if(i+n>a.length)return null;while(n--){const q=a[i++];if((q&192)!==128)return null;c=(c<<6)|(q&63);}if(c<min||c>1114111||(c>=55296&&c<=57343))return null;out.push(String.fromCodePoint(c));}return out.join("");}
need(I.schema==="heptatorch.original-public-failure-artifact-diagnostic-parser-input.v1","fixed parser schema");
const run=JSON.parse(read(I.run)),jobs=JSON.parse(read(I.jobs)),tool=JSON.parse(read(I.complete_tool_return)),terminal=read(I.complete_terminal),fixed=JSON.parse(read(I.fixed_original_input)),E=I.expected;
need(tool.isError===false&&tool.structuredContent.content===terminal,"whole original job tool response equals whole terminal");
need(run.id===E.run_id&&run.head_sha===E.head&&run.path===E.path&&run.status==="completed","exact completed diagnostic run");
need(jobs.jobs.length===1&&jobs.total_count===1,"one diagnostic job");
const job=jobs.jobs[0];need(job.id===E.job_id&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.status==="completed","exact completed diagnostic job");
need(fixed.run_id===51083455024&&fixed.job_id===157734332615&&fixed.artifact.id===17569901946&&fixed.original_head==="a455c31d95a7ee1aafd9c1c850b2c1312d66468c","only original combined artifact fixed input");
const marker="HEPTATORCH_ORIGINAL_PUBLIC_FAILURE_ARTIFACT_V1 ",files=[],byRole={},records=[],lines=terminal.split(/\r?\n/);
const roles=new Set(["metadata-run.json","metadata-job.json","metadata-artifact.json","complete-ZIP-identity.json","original135-complete-failure-projection.json","optimizer-a-runner.json","optimizer-a-runner.stdout","optimizer-a-runner.stderr","sub12-complete-failure-projection.json","sub12-reference-runner.json","sub12-reference-runner.stdout","sub12-reference-runner.stderr","optimizer-a-worker-report.json.complete-failure-projection.json","sub12-reference-worker-report.json.complete-failure-projection.json","reference-environment-difference.json","complete-diagnostic-report.json"]);
let pending=null;
for(let i=0;i<lines.length;i++){
 const m=/^\d{4}-\d\d-\d\dT\S+Z\s+(.*)$/.exec(lines[i]);if(!m||!m[1].startsWith(marker))continue;
 const text=m[1].slice(marker.length),v=JSON.parse(text);records.push({line_number:i+1,complete_original_JSON_text:text});
 need(roles.has(v.role),"exact fixed transport role "+v.role);
 if(v.event==="BEGIN"){
  need(pending===null&&!byRole[v.role],"one new complete role at a time");
  need(Number.isSafeInteger(v.identity.bytes)&&v.identity.bytes>=0&&v.identity.bytes<=8*1024*1024,"bounded original file length");
  need(v.part_bytes_bound===32768&&v.part_count===Math.max(1,Math.ceil(v.identity.bytes/32768)),"exact original part count and bound");
  need(v.original_member===null||(typeof v.original_member==="string"&&v.original_member.startsWith(fixed.member_prefix)&&!v.original_member.includes("\\")&&!v.original_member.split("/").some(x=>x==="."||x==="..")),"fixed canonical original member");
  pending={begin:v,parts:[],bytes:[],offset:0,begin_line:i+1};
 }else if(v.event==="PART"){
  need(pending&&pending.begin.role===v.role,"PART belongs to active role");
  need(v.ordinal===pending.parts.length&&v.offset_bytes===pending.offset,"ordered exact part ordinal and offset");
  const a=b64decode(v.base64);
  need(a.length<=32768&&equalID(H.identity(a),v.identity),"whole part three identities");
  const expected=Math.min(32768,pending.begin.identity.bytes-pending.offset);
  need(a.length===expected&&v.ordinal<pending.begin.part_count,"exact original part length");
  pending.parts.push(v);pending.bytes.push(a);pending.offset+=a.length;
 }else if(v.event==="END"){
  need(pending&&pending.begin.role===v.role&&v.original_member===pending.begin.original_member,"END same complete original role");
  need(pending.parts.length===pending.begin.part_count&&v.part_count===pending.begin.part_count&&v.complete_bytes===pending.offset&&equalID(v.identity,pending.begin.identity),"complete END population and identity");
  const a=new Uint8Array(pending.offset);let at=0;for(const piece of pending.bytes){a.set(piece,at);at+=piece.length;}
  need(equalID(H.identity(a),pending.begin.identity),"reassembled full original file three identities");
  const utf8=strictUTF8(a);if(utf8!==null)need(equalID(H.identity(utf8),pending.begin.identity),"lossless original UTF8 roundtrip");
  const file={role:v.role,original_member:v.original_member,identity:v.identity,part_count:v.part_count,complete_base64:b64encode(a),complete_UTF8_text:utf8,begin_line:pending.begin_line,end_line:i+1,parts:pending.parts};
  byRole[v.role]=file;files.push(file);pending=null;
 }else need(false,"known BEGIN PART END event only");
}
function JSONfile(role){const f=byRole[role];need(f&&f.complete_UTF8_text!==null,"whole UTF8 JSON role "+role);return JSON.parse(f.complete_UTF8_text);}
const reportFile=byRole["complete-diagnostic-report.json"];
let report=null,recovered=false,originalFailure=null;
const ids=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
function canon(x){if(Array.isArray(x))return x.map(canon);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));return x;}
function sameJSON(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
if(reportFile){
 report=JSONfile("complete-diagnostic-report.json");
 need(report.schema==="heptatorch.original-combined-public-failure-artifact-readback.v1"&&report.original_run_id===fixed.run_id&&report.original_job_id===fixed.job_id&&report.original_artifact_id===fixed.artifact.id&&report.original_head===fixed.original_head,"complete original failure context");
 need(equalID(report.fixed_input,H.identity(read(I.fixed_original_input))),"report fixes exact complete reader input");
 for(const k of ["reran_compiler","reran_native_experiment","reran_Torch","changed_original_output","native_qualification_granted"])need(report[k]===false,"original nonexecution flag "+k);
 if(report.status==="COMPLETE_ORIGINAL_OPTIMIZER_AND_PRIVATE_REFERENCE_FAILURE_RECOVERED_ONLY"){
  need(run.conclusion==="success"&&job.conclusion==="success"&&pending===null,"recovered diagnostic is actually terminal success with complete transport");
  need(files.reduce((n,f)=>n+f.identity.bytes,0)<=24*1024*1024,"whole complete console finite byte population");
  const members=new Map(report.members.map(x=>[x.role,x]));
  need(members.size===report.members.length,"unique whole original copied members");
  for(const r of report.members){need(r.original_member.startsWith(fixed.member_prefix)&&r.selected_member_CRC_verified===true,"whole original selected member scope and CRC "+r.role);
   const f=byRole[r.role];if(f)need(f.original_member===r.original_member&&equalID(f.identity,r.complete_file.identity),"whole emitted original member identity "+r.role);}
  for(const r of report.metadata){const f=byRole["metadata-"+r.role+".json"];need(f&&equalID(f.identity,r.complete_file.identity),"whole fresh metadata receipt "+r.role);}
  need(report.metadata.length===3,"all actual original run job archive metadata");
  const ar=JSONfile("complete-ZIP-identity.json");
  need(equalID(ar,report.archive_identity)&&ar.bytes===fixed.artifact.bytes&&ar.sha256===fixed.artifact.sha256,"complete original ZIP digest and length");
  const oldRun=JSONfile("metadata-run.json"),oldJob=JSONfile("metadata-job.json"),art=JSONfile("metadata-artifact.json");
  need(oldRun.id===fixed.run_id&&oldRun.head_sha===fixed.original_head&&oldRun.status==="completed"&&oldRun.conclusion==="failure","original failed run independently fetched");
  need(oldJob.id===fixed.job_id&&oldJob.run_id===fixed.run_id&&oldJob.head_sha===fixed.original_head&&oldJob.conclusion==="failure","original failed job independently fetched");
  need(art.id===fixed.artifact.id&&art.size_in_bytes===ar.bytes&&art.digest==="sha256:"+ar.sha256&&art.expired===false&&art.workflow_run.id===fixed.run_id&&art.workflow_run.head_sha===fixed.original_head,"original artifact API identity");
  need(ids(members.get("original135-report.json").complete_file.identity,fixed.original135_report.identity)&&ids(members.get("sub12-report.json").complete_file.identity,fixed.sub12_report.identity),"whole exact original report identities from original terminal");
  for(const p of report.projections){
   const f=byRole[p.role];need(p.qualification_granted_by_recovery===false,"projection never grants qualification");
   need(equalID(p.original_projection_source,fixed.projection_source),"actual unchanged complete projection source");
   need([...members.values()].some(m=>m.original_member===p.original_member&&equalID(m.complete_file.identity,p.complete_original_identity)),"projection binds whole original copied file "+p.role);
   if(p.complete_console_emitted)need(f&&equalID(f.identity,p.complete_projection_file.identity)&&f.original_member===p.original_member,"whole complete selected projection transported "+p.role);
   else need(report.console_omissions.some(o=>o.role===p.role),"omitted optional projection explicitly recorded without partial bytes");
  }
  const original=JSONfile("original135-complete-failure-projection.json"),sub=JSONfile("sub12-complete-failure-projection.json");
  need(original.schema==="heptatorch.training-unified.actual-join.v1"&&original.status==="FAIL"&&typeof original.error==="string"&&original.error.includes(fixed.expected_original_optimizer_failure),"original optimizer join failure remains unchanged");
  need(sub.schema==="heptatorch.f64-sub.actual-attempt.v1"&&sub.status==="FAIL","original Sub12 failure remains unchanged");
  const runners={};
  for(const row of report.runners){
   const role=row.label+"-runner.json",runner=JSONfile(role);
   need(equalID(byRole[role].identity,row.original_runner_identity)&&equalID(byRole[role].identity,members.get(role).complete_file.identity),"entire original runner independently rebound "+row.label);
   runners[row.label]=runner;
   for(const stream of ["stdout","stderr"]){const f=byRole[row.label+"-runner."+stream];
    need(f&&equalID(f.identity,row.complete_streams[stream])&&f.identity.bytes===runner[stream+"_bytes"]&&f.identity.sha256===runner[stream+"_sha256"],"full original stream bound to complete original runner "+row.label+"/"+stream);}
  }
  need(Object.keys(runners).sort().join(",")==="optimizer-a,sub12-reference","exact two original failing process families");
  const optimizerRows=(original.complete_selected_process_records||[]).filter(x=>x.population==="optimizer"&&x.label==="a");
  need(optimizerRows.length===1&&sameJSON(optimizerRows[0].complete_original_runner,runners["optimizer-a"]),"complete original optimizer runner unchanged by original projection");
  const referenceStderr=byRole["sub12-reference-runner.stderr"].complete_UTF8_text;
  need(typeof referenceStderr==="string"&&referenceStderr.includes(fixed.expected_original_private_reference_failure),"whole original reference stderr retains original strict process failure");
  const difference=JSONfile("reference-environment-difference.json");
  need(difference.schema==="heptatorch.original-private-reference-complete-environment-difference.v1"&&equalID(difference.complete_original_receipt_identity,members.get("sub12-reference-inputs.json").complete_file.identity),"whole recorded actual reference receipt identity");
  need(difference.later_unsaved_actual_process_reconstructed===false&&difference.original_full_environment_retained_in_copied_receipt===true&&difference.raw_environment_values_emitted===false&&difference.original_strict_process_predicate_changed===false&&difference.numerical_qualification_granted===false,"original process observation scope preserved");
  const keys=difference.complete_key_union;
  need(Array.isArray(keys)&&new Set(keys.map(r=>r.key)).size===keys.length&&keys.map(r=>r.key).join("\n")===[...keys.map(r=>r.key)].sort().join("\n"),"complete sorted distinct original environment key union");
  for(const row of keys){
   need(typeof row.actual_present==="boolean"&&typeof row.expected_present==="boolean"&&typeof row.equal==="boolean","exact observed key presence booleans");
   need(row.actual_present||row.expected_present,"key union has an actual or expected member");
   if(row.expected_present)need(equalID(row.expected_value_identity,H.identity(difference.original_expected_literal_values[row.key])),"whole expected original literal value identity "+row.key);
   else need(row.expected_value_identity===null,"no invented absent expected literal");
   if(!row.actual_present)need(row.actual_value_identity===null&&!row.equal,"no invented absent actual value");
   else need(Number.isSafeInteger(row.actual_value_identity.bytes)&&row.actual_value_identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.actual_value_identity.sha256)&&/^[0-9a-f]{40}$/.test(row.actual_value_identity.blob_sha),"complete recorded actual value identity shape "+row.key);
   if(row.equal)need(row.actual_present&&row.expected_present&&equalID(row.actual_value_identity,row.expected_value_identity),"equal whole values bind identical complete identities");
  }
  need(sameJSON(difference.added_keys,keys.filter(r=>r.actual_present&&!r.expected_present).map(r=>r.key))&&sameJSON(difference.missing_keys,keys.filter(r=>!r.actual_present&&r.expected_present).map(r=>r.key))&&sameJSON(difference.changed_keys,keys.filter(r=>r.actual_present&&r.expected_present&&!r.equal).map(r=>r.key)),"complete observed missing added changed keys recomputed");
  need(difference.complete_recorded_environment_equal_to_original_expected===keys.every(r=>r.equal),"original environment whole equality classification");
  recovered=true;
  originalFailure={complete_original_optimizer_failure_projection:original,complete_original_Sub12_failure_projection:sub,complete_original_optimizer_runner:runners["optimizer-a"],complete_original_reference_runner:runners["sub12-reference"],complete_optimizer_stdout:byRole["optimizer-a-runner.stdout"],complete_optimizer_stderr:byRole["optimizer-a-runner.stderr"],complete_reference_stdout:byRole["sub12-reference-runner.stdout"],complete_reference_stderr:byRole["sub12-reference-runner.stderr"],complete_recorded_environment_difference:difference,timeout_or_signal_inference_from_elapsed_time:false};
 }else need(report.status==="FAIL_ORIGINAL_PUBLIC_ARTIFACT_DIAGNOSTIC"&&run.conclusion!=="success","actual diagnostic failure remains failure");
}else need(run.conclusion!=="success","successful diagnostic must retain complete final report");
return{schema:"heptatorch.original-public-failure-artifact-complete-console-readback.v1",input:I,checks,check_count:checks.length,status:recovered?"COMPLETE_ORIGINAL_FAILURE_RECOVERED_ONLY":"ACTUAL_DIAGNOSTIC_FAILED_NO_ORIGINAL_CAUSE_INFERRED",diagnostic:{run_id:run.id,job_id:job.id,head:run.head_sha,path:run.path,run_conclusion:run.conclusion,job_conclusion:job.conclusion,complete_steps:job.steps},complete_transport_records:records,complete_files:files,complete_original_diagnostic_report:report,unfinished_transport:pending?{begin:pending.begin,parts:pending.parts,received_bytes:pending.offset}:null,original_failure:originalFailure,reran_compiler:false,reran_native_experiment:false,actual_native_qualification:false,full_PyTorch_qualification:false};
}
