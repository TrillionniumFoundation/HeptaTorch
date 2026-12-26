function createNLLReferenceLogReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"}, SCANNER={"path":"continuation/nll252_fixed_reference_only_v1/reference-log-readback-v1/scan_reference_log.js","blob_sha":"1fe501f3f267d917047adf484f8b6213d2aac245","bytes":3995,"sha256":"35a13bc80f067871b25796211454d3958dc762f6531043b88127962d75fe1e71"};
const REGISTRATION={"path":"continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/registered-target.json","blob_sha":"016e98c6590e91fbdc99f15fa4a9cf2b6015ba3b","bytes":21268,"sha256":"bb7bc985da39c1229328f565ce018535e6672fa52da51f33379d4b26d2786250"}, TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51898436881,"run_attempt":1,"job_id":160455982423,"head_sha":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","workflow_path":".github/workflows/hia-nll252-fixed-reference-only.yml","job_name":"fixed-reference-only","workflow_name":"Fixed original NLL252 reference-only originals and custody","capture_prefix":"continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982423/"}, SPEC={"run":51898436881,"job":160455982423,"head":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","workflow_path":".github/workflows/hia-nll252-fixed-reference-only.yml","job_name":"fixed-reference-only","prefix":"continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982423/"};
const AUTHORITIES={"source_input":{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},"retainer":{"path":"continuation/nll252_fixed_reference_only_v1/retain.py","blob_sha":"6624c6e35724663dccdbba900ace2d03a14c349e","bytes":14132,"sha256":"e4a8f82c7ca4e5ba6f0a92159b8dc6920c7b7ad93deccd358b3e40e76cf83982"},"contract":{"path":"continuation/nll252_fixed_reference_only_v1/contract.py","blob_sha":"1a4caa8b38b2f02cf2742941b90f096809d4529e","bytes":14780,"sha256":"5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"},"workflow_source":{"path":"continuation/nll252_fixed_reference_only_v1/reference-workflow-candidate.yml","blob_sha":"423fa0fbd1b1d4efd689e477d6c42b47a9209c81","bytes":12811,"sha256":"a6c59981d8623af61167f0d2b13ab07f6cc298ae0c921b6c2794a1766c597b1d"},"workflow":{"path":".github/workflows/hia-nll252-fixed-reference-only.yml","blob_sha":"423fa0fbd1b1d4efd689e477d6c42b47a9209c81","bytes":12811,"sha256":"a6c59981d8623af61167f0d2b13ab07f6cc298ae0c921b6c2794a1766c597b1d"},"capture_helper_source":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"}}, OUTPUT="continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/root-reference-log-readback-v1/";
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728, FLAT=550000, PART=400000;
const RECEIPT_SCHEMA="heptatorch.nll252.reference-only.retention-receipt.v1";
function need(x,m){if(!x)throw Error("fixed-reference-log-readback: "+m);}
function object(x){return !!x&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(Object.is(a,b))return true;
 if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(v,k){return object(v)&&same(Object.keys(v).sort(),k.slice().sort());}
function id(v){need(object(v)&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"whole three identity");return Object.fromEntries(IDS.map(k=>[k,v[k]]));}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function rawBody(raw,kind,source,extra={}){need(typeof raw==="string","whole UTF8 raw");return {kind,availability:"COMPLETE_VERIFIED_UTF8",identity:H.identity(raw),raw,source,original_body_reencoded:false,...extra};}
async function whole(IO,p,reads,limit=JSON_LIMIT){
 id(p);need(typeof p.path==="string"&&p.bytes<=limit,"physical path and complete read bound; no clipping");
 const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),p),"physical whole UTF8 three identities");
 reads.push({path:p.path,...id(p)});return raw;
}
async function carrier(IO,c,path,limit,reads,J){
 id(c.identity);need(c.identity.bytes<=limit,"whole carrier resource bound");
 if(c.storage==="whole-file"){
  need(keys(c,["identity","storage","pin"])&&c.pin.path===path&&eq(c.pin,c.identity),"original whole-file carrier");
  return await whole(IO,c.pin,reads,limit);
 }
 need(c.storage==="complete-UTF8-parts"&&keys(c,["identity","storage","manifest","parts"])&&Array.isArray(c.parts)&&c.parts.length>0&&c.parts.length<=Math.ceil(limit/400000)+1&&c.manifest.path===path+".complete-manifest.json","complete physical parts");
 const m=J.parseBody(await whole(IO,c.manifest,reads)).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&m.logical_path===path&&eq(m.whole_identity,c.identity)&&same(m.parts,c.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"exact complete manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<c.parts.length;n++){
  const p=c.parts[n];
  need(keys(p,["ordinal","byte_offset","pin"])&&p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000&&p.pin.path===path+".parts/"+String(n).padStart(4,"0")+".txt"&&!seen.has(p.pin.path),"ordered unique full parts");
  seen.add(p.pin.path);chunks.push(await whole(IO,p.pin,reads,400000));offset+=p.pin.bytes;
 }
 const raw=chunks.join("");need(offset===c.identity.bytes&&eq(H.identity(raw),c.identity),"whole forward join");return raw;
}
function json(value){
 return JSON.stringify(value,(_key,v)=>{
  if(typeof v==="bigint")return {__derived_exact_decimal_integer__:v.toString()};
  if(typeof v==="number"&&Object.is(v,-0))return {__derived_negative_zero__:true};
  need(v!==undefined&&typeof v!=="function"&&typeof v!=="symbol","complete derived JSON without discarded fields");
  need(typeof v!=="number"||Number.isFinite(v),"finite derived number");
  return v;
 },2)+"\n";
}
function negativeZeroPaths(value){
 const paths=[];
 function visit(v,path){
  if(typeof v==="number"&&Object.is(v,-0)){paths.push(path);return;}
  if(v&&typeof v==="object")for(const key of Object.keys(v))visit(v[key],path.concat(key));
 }
 visit(value,[]);return paths;
}
function* pieces(raw){
 let start=0,bytes=0;
 for(let n=0;n<raw.length;){
  const c=raw.codePointAt(n),width=c>65535?2:1;
  need(c<0xd800||c>0xdfff,"valid UTF8 code point, no lone surrogate substitution");
  const size=c<128?1:c<2048?2:c<65536?3:4;
  if(bytes+size>PART){yield raw.slice(start,n);start=n;bytes=0;}
  bytes+=size;n+=width;
 }
 if(start<raw.length||raw.length===0)yield raw.slice(start);
}
function nonnegativeInteger(v){
 if(typeof v==="number")return Number.isSafeInteger(v)&&v>=0&&!Object.is(v,-0);
 return keys(v,["__exact_decimal_integer__"])&&typeof v.__exact_decimal_integer__==="string"&&/^(?:0|[1-9][0-9]*)$/.test(v.__exact_decimal_integer__);
}
function safeCount(v,positive=false){return typeof v==="number"&&Number.isSafeInteger(v)&&!Object.is(v,-0)&&(positive?v>0:v>=0);}
function absoluteFile(p,leaf,T){
 if(typeof p!=="string"||!p.startsWith("/")||p.includes("\\")||p.includes("\0")||p.includes("//"))return false;
 const parts=p.split("/");if(parts.slice(1).some(x=>x===""||x==="."||x===".."))return false;
 return p.endsWith("/nll252-reference-retained-"+T.run_id+"-"+T.run_attempt+"/"+leaf);
}
function fileFact(v,leaf,archive,T){
 const fields=["path","blob_sha","bytes","sha256","mode","device","inode"];
 if(archive)fields.push("uid","gid");
 return keys(v,fields)&&absoluteFile(v.path,leaf,T)&&/^[0-9a-f]{40}$/.test(v.blob_sha)&&
  /^[0-9a-f]{64}$/.test(v.sha256)&&safeCount(v.bytes,true)&&safeCount(v.mode)&&v.mode<=4095&&
  ["device","inode",...(archive?["uid","gid"]:[])].every(k=>nonnegativeInteger(v[k]));
}
function receiptChecks(d,T){
 const v=d?.value;
 const fields=["schema","status","archive","complete_member_index","file_count","full_original_bytes",
  "required_top_level_missing","saved_independent_reader_status","entire_archive_readback_verified",
  "console_is_complete_payload","original_qualification_STATUS_reused","original_member_bytes_reencoded",
  "native_qualification","numerical_comparison_performed","full_PyTorch_qualification"];
 const required=["runtime/READBACK.json","runtime/reference/REFERENCE.json","runtime/reference/worker/REPORT.json",
  "installation/pytorch-install.json","installation/pytorch-reference-support-install.json",
  "installation/pytorch-reference-wheel.whl"];
 const missing=object(v)&&Array.isArray(v.required_top_level_missing)?v.required_top_level_missing:null;
 const orderedMissing=!!missing&&missing.every((x,i)=>typeof x==="string"&&required.includes(x)&&
  (i===0||required.indexOf(missing[i-1])<required.indexOf(x)));
 const completeReport=object(v)&&v.status==="SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER";
 const incompleteReport=object(v)&&v.status==="SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER";
 const completeCondition=orderedMissing&&missing.length===0&&v.saved_independent_reader_status==="COMPLETE_STOPPED_FIXED_REFERENCE_ORIGINALS_ONLY";
 const gates={
  complete_document:!!d&&d.complete===true&&d.parsed===true,
  original_console_bound:!!d&&d.raw_identity.bytes<=JSON_LIMIT,
  exact_fields:keys(v,fields),schema:object(v)&&v.schema===RECEIPT_SCHEMA,
  declared_status:completeReport||incompleteReport,
  archive_fact:object(v)&&fileFact(v.archive,"reference-originals.tar.gz",true,T),
  index_fact:object(v)&&fileFact(v.complete_member_index,"INDEX.json",false,T),
  same_retention_parent:object(v)&&object(v.archive)&&object(v.complete_member_index)&&
   typeof v.archive.path==="string"&&typeof v.complete_member_index.path==="string"&&
   v.archive.path.slice(0,v.archive.path.lastIndexOf("/"))===v.complete_member_index.path.slice(0,v.complete_member_index.path.lastIndexOf("/")),
  file_count:object(v)&&safeCount(v.file_count,true),
  full_original_bytes:object(v)&&safeCount(v.full_original_bytes),
  exact_missing_roster:orderedMissing,
  saved_reader_status:object(v)&&(v.saved_independent_reader_status===null||typeof v.saved_independent_reader_status==="string"),
  complete_incomplete_relation:(completeReport&&completeCondition)||(incompleteReport&&orderedMissing&&!completeCondition),
  entire_archive_readback_claim:object(v)&&v.entire_archive_readback_verified===true,
  console_not_payload:object(v)&&v.console_is_complete_payload===false,
  old_qualification_not_reused:object(v)&&v.original_qualification_STATUS_reused===false,
  original_members_not_reencoded:object(v)&&v.original_member_bytes_reencoded===false,
  native_false:object(v)&&v.native_qualification===false,
  numerical_false:object(v)&&v.numerical_comparison_performed===false,
  full_PyTorch_false:object(v)&&v.full_PyTorch_qualification===false};
 return {gates,structurally_valid:Object.values(gates).every(x=>x===true),
  producer_reported_complete:completeReport,producer_reported_incomplete:incompleteReport,
  physical_RETENTION_file_observed:false,archive_or_ZIP_observed:false};
}
function serializableDocument(d,payload,span){
 return {ordinal:d.ordinal,start_line:d.start_line,end_line:d.end_line,
  original_log_start_utf16:d.original_log_start_utf16,original_log_end_utf16:d.original_log_end_utf16,
  original_log_byte_offset:d.original_log_byte_offset,
  original_log_identity:d.original_log_identity,payload_identity:d.raw_identity,
  payload_storage:payload,timestamped_span_storage:span,
  complete:d.complete,parsed:d.parsed,error:d.error??null,
  unsafe_integer_lexemes:d.unsafe_integer_lexemes??[],
  schema:d.parsed&&object(d.value)&&typeof d.value.schema==="string"?d.value.schema:null,
  original_payload_reencoded:false,physical_JSON_file_observed:false,provenance:d.provenance};
}
async function readAndSave(IO,inputPin,capturePin,onSeal){
 need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof onSeal==="function","immutable IO and awaited per-pin journal");
 need(capturePin&&capturePin.path===TARGET.capture_prefix+"capture.json","sole exact registered capture path before any capture read");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema==="heptatorch.nll252.reference-only.log-readback.input.v1"&&I.binding_complete===true&&
  I.capture===null&&I.actual_execution_claimed===false&&same(I.target,TARGET)&&same(I.capture_spec,SPEC)&&
  same(I.registered_target,REGISTRATION)&&same(I.authorities,AUTHORITIES)&&same(I.scanner,SCANNER)&&same(I.strict_json_codec,CODEC)&&I.persistence_prefix===OUTPUT&&
  I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.flat_UTF8_limit===FLAT&&
  I.physical_part_bytes===PART&&I.retention_receipt_schema===RECEIPT_SCHEMA,"exact fixed input and original bounds");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 const registeredRaw=await whole(IO,REGISTRATION,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(R.schema==="heptatorch.fixed-nll252-reference-only.registered-target.v1"&&same(R.target,TARGET)&&same(R.spec,SPEC)&&
  R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.original_log_GETs===0&&R.actual_entry_calls===0&&
  R.on_lost_return==="CLOSED_NO_RETRY"&&R.both_run_and_job_completed_required===true&&
  R.reference_worker_seconds===300&&R.job_hard_cap_minutes===45&&R.retention_seconds===210&&R.upload_seconds===60&&
  R.real_consumer_still_UNBOUND===true&&R.native_or_numerical_qualification===false&&R.all_prior_CLOSED_targets_remain_closed===true&&
  same(R.source_input,AUTHORITIES.source_input)&&R.activation.commit===TARGET.head_sha&&
  same(R.activation.workflow,AUTHORITIES.workflow)&&R.expected_artifact_name==="nll252-fixed-reference-only-"+TARGET.run_id+"-"+TARGET.run_attempt,
  "original immutable reference registration and unchanged45/300/210/60");
 const registeredRun=R.actual_run_metadata,registeredJob=R.actual_job_metadata,registeredJobs=R.actual_jobs_metadata;
 need(object(registeredRun)&&object(registeredJob)&&object(registeredJobs)&&Array.isArray(registeredJobs.jobs)&&
  same(registeredJobs.jobs.filter(x=>x.id===TARGET.job_id),[registeredJob])&&
  registeredRun.id===TARGET.run_id&&registeredRun.head_sha===TARGET.head_sha&&registeredRun.run_attempt===TARGET.run_attempt&&
  registeredRun.path===TARGET.workflow_path&&registeredRun.name===TARGET.workflow_name&&
  registeredJob.id===TARGET.job_id&&registeredJob.run_id===TARGET.run_id&&registeredJob.head_sha===TARGET.head_sha&&
  registeredJob.run_attempt===TARGET.run_attempt&&registeredJob.name===TARGET.job_name&&registeredJob.workflow_name===TARGET.workflow_name,
  "genuine root registration metadata; no completion inferred from queued registration");
 const sourceRaw=await whole(IO,AUTHORITIES.source_input,reads),si=J.parseBody(sourceRaw).value;
 const retainerRaw=await whole(IO,AUTHORITIES.retainer,reads),contractRaw=await whole(IO,AUTHORITIES.contract,reads);
 const workflowRaw=await whole(IO,AUTHORITIES.workflow_source,reads),canonicalWorkflow=await whole(IO,AUTHORITIES.workflow,reads);
 await whole(IO,AUTHORITIES.capture_helper_source,reads);
 need(si.schema==="heptatorch.nll252.fixed-reference-only.input.v1"&&same(si.retention,AUTHORITIES.retainer)&&
  same(si.contract,AUTHORITIES.contract)&&si.reference_only===true&&si.native_qualification===false&&
  si.numerical_comparison_performed===false&&si.bounds.reference_worker_seconds===300&&
  si.bounds.job_minutes===45&&si.bounds.emission_and_retention_seconds===270&&si.console_payload_limit_bytes===JSON_LIMIT&&
  workflowRaw===canonicalWorkflow,"whole fixed original producer, encoder, workflow and reference-only input");
 need(retainerRaw.includes('K.save_json(retained / "RETENTION.json", receipt)')&&
  retainerRaw.includes("console = K.encoded(receipt)")&&retainerRaw.includes('print(console.decode(), end="", flush=True)')&&
  contractRaw.includes('return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\\n").encode()'),
  "same original encoder is used for physical receipt and printed payload, without reserialization here");
 const scannerRaw=await whole(IO,SCANNER,reads);
 const scanner=Function(scannerRaw+";return createReferenceLogDocumentScanner;")()(H,J);
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&
  C.run===TARGET.run_id&&C.job===TARGET.job_id&&C.head===TARGET.head_sha&&C.run_attempt===TARGET.run_attempt&&
  C.workflow_path===TARGET.workflow_path&&C.job_name===TARGET.job_name&&C.prefix===TARGET.capture_prefix&&
  C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&
  ["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&
  C.intent.path===TARGET.capture_prefix+"capture-intent.json","one original exact target capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===TARGET.repository&&
  ["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],SPEC[k]))&&
  intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&
  intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"complete original capture intent");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(object(run)&&object(job)&&run.id===TARGET.run_id&&run.head_sha===TARGET.head_sha&&
  run.path===TARGET.workflow_path&&run.name===TARGET.workflow_name&&run.run_attempt===TARGET.run_attempt&&
  run.head_branch===TARGET.ref.slice("refs/heads/".length)&&run.status==="completed"&&typeof run.conclusion==="string"&&
  job.id===TARGET.job_id&&job.run_id===TARGET.run_id&&job.head_sha===TARGET.head_sha&&job.run_attempt===TARGET.run_attempt&&
  job.name===TARGET.job_name&&job.workflow_name===TARGET.workflow_name&&job.status==="completed"&&typeof job.conclusion==="string"&&
  Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&
  C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),
  "both actual run and job completed with original exact head/workflow/conclusions");
 const wrapperRaw=await carrier(IO,C.wrapper,TARGET.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),
  wp=J.parseBody(wrapperRaw),tool=wp.value;
 let terminalRaw=null;
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&object(tool)&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original terminal response");
  terminalRaw=await carrier(IO,C.terminal,TARGET.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"the whole original tool content equals the whole terminal");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||
  tool.structuredContent.content.length===0),"explicit transport stop, no fabricated terminal");
 let sealOrdinal=0;
 async function put(path,raw,kind){
  const expected=H.identity(raw),pin=await IO.put(path,raw);
  need(pin.path===path&&eq(pin,expected),"new immutable physical whole identity");
  const exactPin={path,...id(pin)};
  await onSeal({schema:"heptatorch.nll252.reference-only.log-save.sealed-pin.v1",ordinal:sealOrdinal++,kind,pin:exactPin});
  const back=await IO.read(exactPin);
  need(back===raw&&eq(H.identity(back),expected),"new physical full readback after durable pin journal");
  return exactPin;
 }
 async function complete(path,raw,kind){
  need(typeof raw==="string","complete raw UTF8 or empty body");
  const full=H.identity(raw);
  if(full.bytes<=FLAT){
   let count=0;for(const part of pieces(raw))count+=H.utf8(part).length;
   need(count===full.bytes,"complete valid UTF8 scalar sequence before flat persistence");
   const pin=await put(path,raw,kind);
   return {identity:full,storage:"whole-file",pin};
  }
  const rows=[];let offset=0,chars=0;
  for(const part of pieces(raw)){
   const pin=await put(path+".parts/"+String(rows.length).padStart(4,"0")+".txt",part,kind+"-part");
   need(pin.bytes<=PART&&raw.slice(chars,chars+part.length)===part,"codepoint-safe complete physical piece");
   rows.push({ordinal:rows.length,byte_offset:offset,pin});offset+=pin.bytes;chars+=part.length;
  }
  need(rows.length>0&&offset===full.bytes&&chars===raw.length,"all bytes represented by real physical parts");
  const manifest={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:path,whole_identity:full,
   parts:rows,whole_forward_join_verified:true,partial_body_not_substituted:true};
  const pin=await put(path+".complete-manifest.json",json(manifest),kind+"-manifest");
  return {identity:full,storage:"complete-UTF8-parts",manifest:pin,parts:rows};
 }
 const originals={};
 async function original(name,raw,kind,source){
  const storage=await complete(OUTPUT+"originals/"+name,raw,kind);
  originals[name]={kind,source,identity:H.identity(raw),storage,original_bytes_reencoded:false};
  return storage;
 }
 await original("capture.json",captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin);
 await original("capture-intent.json",intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent);
 await original("registered-target.json",registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",REGISTRATION);
 await original("complete-tool-response.json",wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper);
 if(terminalRaw!==null)await original("complete-terminal.txt",terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
 let scanResult=null;const documents=[];
 if(terminalRaw!==null){
  scanResult=scanner.scan(terminalRaw);
  need(eq(scanResult.terminal_identity,C.terminal.identity)&&scanResult.terminal_reencoded===false&&
   scanResult.physical_original_file_identity_claimed===false,"fixed scanner whole terminal identity and honest provenance");
  for(const d of scanResult.documents){
   need(d.ordinal===documents.length&&eq(H.identity(d.raw),d.raw_identity)&&
    eq(H.identity(d.log_raw),d.original_log_identity)&&
    terminalRaw.slice(d.original_log_start_utf16,d.original_log_end_utf16)===d.log_raw&&
    scanResult.lines[d.start_line].start_utf16===d.original_log_start_utf16&&
    scanResult.lines[d.start_line].byte_offset===d.original_log_byte_offset&&
    scanResult.lines[d.end_line].end_utf16===d.original_log_end_utf16,"exact complete observed payload and original timestamped span");
   const base=OUTPUT+"documents/"+String(d.ordinal).padStart(4,"0")+"/";
   const payload=await complete(base+"payload.json",d.raw,"observed-JSON-payload");
   const span=await complete(base+"timestamped-log-span.txt",d.log_raw,"original-timestamped-log-span");
   documents.push(serializableDocument(d,payload,span));
  }
 }
 const completeCandidates=scanResult?scanResult.documents.filter(d=>d.complete&&d.parsed&&object(d.value)&&d.value.schema===RECEIPT_SCHEMA):[];
 const malformedCandidates=scanResult?scanResult.documents.filter(d=>(!d.complete||!d.parsed)&&d.raw.includes(RECEIPT_SCHEMA)):[];
 const uniqueReceipt=completeCandidates.length===1&&malformedCandidates.length===0;
 const selected=uniqueReceipt?completeCandidates[0]:null,checks=receiptChecks(selected,TARGET);
 const structurallyValid=uniqueReceipt&&checks.structurally_valid;
 const selectedStorage=structurallyValid?documents[selected.ordinal].payload_storage:null;
 const completeReceiptPin=selectedStorage?.storage==="whole-file"?selectedStorage.pin:null;
 function step(name){
  const found=job.steps.filter(x=>x.name===name);
  return {name,count:found.length,status:found.length===1?found[0].status:null,
   conclusion:found.length===1?found[0].conclusion:null,
   complete_success:found.length===1&&found[0].status==="completed"&&found[0].conclusion==="success"};
 }
 const retentionStep=step("Retain all present raw originals and modes in a fully checked carrier");
 const uploadStep=step("Preserve the whole carrier and index even after an earlier failure");
 const originalFailure=run.conclusion!=="success"||job.conclusion!=="success";
 const framingComplete=!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0;
 const usableCompleteReceipt=structurallyValid&&checks.producer_reported_complete&&framingComplete&&
  !originalFailure&&retentionStep.complete_success&&uploadStep.complete_success;
 const status=terminalRaw===null?"SAVED_ORIGINAL_REFERENCE_LOG_TRANSPORT_STOP":
  originalFailure?"SAVED_COMPLETE_REFERENCE_LOG_ORIGINAL_JOB_FAILURE":
  usableCompleteReceipt?"SAVED_COMPLETE_REFERENCE_LOG_WITH_RETENTION_RECEIPT":
  "SAVED_REFERENCE_LOG_RETENTION_RECEIPT_INCOMPLETE";
 const receiptFinding={
  schema:RECEIPT_SCHEMA,complete_matching_document_count:completeCandidates.length,
  incomplete_or_invalid_matching_document_count:malformedCandidates.length,
  matching_document_ordinals:completeCandidates.map(d=>d.ordinal),
  malformed_document_ordinals:malformedCandidates.map(d=>d.ordinal),
  unique_complete_receipt:uniqueReceipt,checks,structurally_valid:structurallyValid,
  selected_document_ordinal:selected?selected.ordinal:null,
  complete_payload_storage:selectedStorage,complete_four_field_payload_pin:completeReceiptPin,
  oversized_payload_has_only_real_parts_manifest:selectedStorage!==null&&selectedStorage.storage==="complete-UTF8-parts",
  payload_not_JSON_reserialized:true,producer_encoding:"Exact observed timestamp-stripped payload with original EOL; source uses contract.encoded(indent=2,sort_keys=True,+LF).",
  future_consumer_input_binding_candidate:completeReceiptPin,
  future_consumer_run_and_report_prerequisites_observed:usableCompleteReceipt,
  future_consumer_must_compare_artifact_RETENTION_bytes_to_this_payload:true,
  physical_RETENTION_file_observed:false,physical_archive_or_ZIP_observed:false,
  reported_archive_identity_independently_verified_here:false,
  no_reference_or_native_qualification:true};
 const finding={
  schema:"heptatorch.nll252.reference-only.log-readback.finding.v1",status,
  target:TARGET,capture_spec:SPEC,registered_target:REGISTRATION,input:inputPin,capture:capturePin,
  capture_status:C.status,reader_complete_saved_available_originals:true,
  complete_terminal_observed:terminalRaw!==null,terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_job_or_run_failed:originalFailure,original_failure_not_converted_to_success:true,
  original_failure_steps_raw_source:{capture:capturePin,property:"original_failure_steps",intent:C.intent,property_in_intent:"job_metadata.steps"},
  retention_step:retentionStep,upload_step:uploadStep,retention_receipt:receiptFinding,
  scanner:{source:SCANNER,document_count:documents.length,line_count:scanResult?.lines.length??0,
   errors:scanResult?.errors??[],open_groups:scanResult?.open_groups??null,
   unmatched_group_ends:scanResult?.unmatched_group_ends??null,excluded_echo_lines:scanResult?.excluded_echo_lines??0,
   complete_group_boundaries:framingComplete,
   interrupted_earlier_documents_preserved:true,all_observed_document_payloads_and_spans_saved:true},
  metadata_unsafe_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes},
  parsed_original_values_in_this_derived_document:false,
  original_values_preserved_only_in_complete_raw_source_bodies:true,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  original_reference_caps_unchanged:{job_minutes:45,worker_seconds:300,retention_seconds:210,upload_seconds:60},
  complete_reference_case_bodies_observed:false,reference_original_byte_qualification:false,
  native_qualification:false,numerical_qualification:false,full_PyTorch_qualification:false,
  qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 const metadata={schema:"heptatorch.nll252.reference-only.log-readback.complete-metadata.v1",
  finding,originals,documents,physical_source_reads:reads,
  source_authorities:AUTHORITIES,scanner_source:SCANNER,codec_source:CODEC,
  reconstruction:"Original values are obtained only from their complete raw bodies or payloads. No original object was JSON reserialized. Derived negative zero may be restored only at derived_negative_zero_paths; identical marker-shaped objects at any other paths remain objects.",
  derived_bigint_marker:"__derived_exact_decimal_integer__",
  derived_negative_zero_marker:"__derived_negative_zero__",raw_original_bytes_reencoded:false,
  physical_original_RETENTION_file_or_archive_observed:false};
 metadata.derived_negative_zero_paths=negativeZeroPaths(metadata);
 const metadataStorage=await complete(OUTPUT+"complete-result-metadata.json",json(metadata),"derived-complete-metadata");
 const index={
  schema:"heptatorch.nll252.reference-only.log-readback.output-index.v1",status,
  target:TARGET,input:inputPin,registered_target:REGISTRATION,capture:capturePin,
  originals,documents,complete_result_metadata:metadataStorage,
  original_source_body_count:Object.keys(originals).length,
  observed_JSON_payload_count:documents.length,original_timestamped_span_count:documents.length,
  total_original_source_UTF8_bytes:Object.values(originals).reduce((n,x)=>n+x.identity.bytes,0),
  total_observed_JSON_payload_UTF8_bytes:documents.reduce((n,x)=>n+x.payload_identity.bytes,0),
  total_observed_timestamped_span_UTF8_bytes:documents.reduce((n,x)=>n+x.original_log_identity.bytes,0),
  complete_retention_receipt_payload_pin:completeReceiptPin,
  complete_retention_receipt_payload_storage:selectedStorage,
  original_job_conclusion:job.conclusion,original_run_conclusion:run.conclusion,
  future_consumer_run_and_report_prerequisites_observed:usableCompleteReceipt,
  availability_upgraded:false,physical_RETENTION_file_observed:false,physical_archive_or_ZIP_observed:false,
  native_qualification:false,numerical_qualification:false,qualification_transferred:false};
 const indexStorage=await complete(OUTPUT+"OUTPUT-INDEX.json",json(index),"output-index");
 const saveReceipt={schema:"heptatorch.nll252.reference-only.log-readback.save-receipt.v1",
  status:"COMPLETE_AVAILABLE_ORIGINAL_LOG_BODIES_PERSISTED",original_reader_status:status,
  target:TARGET,input:inputPin,capture:capturePin,output_index:indexStorage,complete_result_metadata:metadataStorage,
  original_source_body_count:Object.keys(originals).length,observed_document_count:documents.length,
  complete_retention_receipt_payload_pin:completeReceiptPin,
  receipt_payload_storage:selectedStorage,producer_claim_is_not_physical_archive_readback:true,
  original_run_conclusion:run.conclusion,original_job_conclusion:job.conclusion,
  per_pin_awaited_journal:true,availability_upgraded:false,
  native_qualification:false,numerical_qualification:false,qualification_transferred:false};
 const saveReceiptStorage=await complete(OUTPUT+"SAVE-RECEIPT.json",json(saveReceipt),"save-receipt");
 return {schema:"heptatorch.nll252.reference-only.log-readback.entry-result.v1",target:TARGET,status,
  input:inputPin,capture:capturePin,output_index:indexStorage,complete_result_metadata:metadataStorage,save_receipt:saveReceiptStorage,
  complete_retention_receipt_payload_pin:completeReceiptPin,complete_retention_receipt_payload_storage:selectedStorage,
  future_consumer_run_and_report_prerequisites_observed:usableCompleteReceipt,
  original_run_conclusion:run.conclusion,original_job_conclusion:job.conclusion,
  physical_pin_count:sealOrdinal,original_log_GETs:1,additional_log_or_artifact_GETs:0,
  actual_reader_calls:1,actual_save_calls:1,physical_RETENTION_file_observed:false,physical_archive_or_ZIP_observed:false,
  native_qualification:false,numerical_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
}
return Object.freeze({readAndSave});
}
