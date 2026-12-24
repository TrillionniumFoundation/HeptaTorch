"use strict";
// Replay only immutable retained Git blobs and original source-tree entries.
// This entry has no log, artifact, storage-URL, process, write or ref operation.
async function reproduceCommon131SemanticReview(H,IO,Git,inputPin) {
 const FIXED = {"source_checkout":{"repository":"TrillionniumFoundation/HeptaTorch","commit":"cbec57d0287d00f37d050d438f753f8165a88914","tree":"aba5146e3a9e7abcdc630b1e1c2c8f2331edfadb"},"joint":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/complete-semantic-v1/verify_complete_common_reports.js","blob_sha":"f8de9400b4dce462e4680dd5e226d0bf7c40dbed","bytes":50207,"sha256":"3d105dca7692c87617824dfcc128fd48a15c2e8fe1c78d1071576a3ca9c31b57"},"controls":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/complete-semantic-v1/run_semantic_refusal_controls.js","blob_sha":"f41f66fac4f09faf0fdb2385077d2539a2faf03f","bytes":9366,"sha256":"06f3c9de759863ef2426afd2c80a419e9cef708b3641027cf3a198479cc0d01f"},"dependencies":{"strict_decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-stopped-diagnostic-source/1b833ca44972b7a15fa8f3d9bb4600132400c57a/independent-readback-v1/decode_complete_source.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"logical_verifier":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/complete-semantic-v1/verify_logical_tracked_reports.js","blob_sha":"a28ee5ec9cd0b97c9143393910e8e6c9fea08f0f","bytes":17867,"sha256":"54329a28866abfb5a51c5878373fb9bac1c080bdbd8222c9153b0a8ab2a95f2c"},"visible_checker":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/independent-visible-peer-v1/review_visible_outputs.js","blob_sha":"3b6f849baeb4702f8f2199a1882f61deffc1e5a5","bytes":18507,"sha256":"7bbfab2573d24e55b3709d5c1fc07e097eb77fabbc08dd51d7403343e0b67ba0"},"descriptor_checker":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/independent-visible-peer-v1/review_descriptors.js","blob_sha":"7d0a08c06af2cb7775d3361073d3e1bcab99ed78","bytes":8558,"sha256":"3c2756cfbf3d6d3c81ade3f45d94d91dc61d6fba1acd605acd892a51ca198b29"}},"original_reports_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/complete-original-reports.json","blob_sha":"4777eaedbb2be9fbea150f4ab8f00e65d63923e2","bytes":75121,"sha256":"48bd86957979fa3dc99ec88a13cecd63ac31987ac5658397056bf9549b04e270"},"original_root_readback":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/root-complete-readback.json","blob_sha":"22849234e5e430530ccebe5a8bd80b40640317ba","bytes":27699,"sha256":"c0932b64f1d10537b2ee451ce8b4a16e37a3d43b122e029f0fa1a8e7af6da752"},"reader_request":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common131-artifact-reader-v1/session-request.json","blob_sha":"a41a662a3d926eeb545aeab055c90a1d8da1079a","bytes":8258,"sha256":"842fc99d0f75d13f086f63868307860321aa69bad8b126db2a8db4266256925a"}};
 const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
 const same=(a,b)=>stable(a)===stable(b),equal=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function need(ok,label){if(!ok)throw Error("common131 semantic replay: "+label);}
 async function read(pin){
  need(pin&&same(Object.keys(pin).sort(),["blob_sha","bytes","path","sha256"])&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=1048576,"bounded complete immutable pin");
  const raw=await IO.read(pin);need(equal(H.identity(raw),pin),"complete immutable three identities "+pin.path);return {pin,raw};
 }
 const entry=await read(inputPin),I=JSON.parse(entry.raw);
 need(I.schema==="heptatorch.common131.complete-semantic-replay-inputs.v1","one complete replay declaration");
 need(same(I.source_checkout,FIXED.source_checkout),"exact original source checkout");
 need(same(I.programs.joint,FIXED.joint)&&same(I.programs.controls,FIXED.controls)&&same(I.dependencies,FIXED.dependencies),"fixed complete verifier programs");
 need(same(I.original_reports_manifest,FIXED.original_reports_manifest)&&same(I.original_root_readback,FIXED.original_root_readback)&&same(I.reader_request,FIXED.reader_request),"exact original report delivery evidence");
 const programs={},dependencies={};
 for(const [role,pin]of Object.entries(I.programs))programs[role]=await read(pin);
 for(const [role,pin]of Object.entries(I.dependencies))dependencies[role]=await read(pin);
 const api=Function(programs.joint.raw+";return createCommon131SemanticVerifier")()(H,dependencies);
 const parse=Function(dependencies.strict_decoder.raw+";return createStoppedDiagnosticSourceDecoder")()(H).parseBody;
 const control=Function(programs.controls.raw+";return runCommon131SemanticRefusalControls")();
 const sourceFiles={};need(I.source_files.length===61&&new Set(I.source_files.map(p=>p.path)).size===61,"complete selected original source population");
 for(let i=0;i<I.source_files.length;i+=4){
  const rows=await Promise.allSettled(I.source_files.slice(i,i+4).map(read));
  for(const row of rows){if(row.status!=="fulfilled")throw row.reason;sourceFiles[row.value.pin.path]=row.value;}
 }
 const sources={};need(Object.keys(I.source_role_pins).length===47,"complete source role population");
 for(const [role,pin]of Object.entries(I.source_role_pins)){
  const f=sourceFiles[pin.path];need(f&&same(f.pin,pin),"complete original source role "+role);sources[role]=f;
 }
 const visible={};for(let i=0;i<I.visible_outputs.length;i+=4){
  const rows=await Promise.allSettled(I.visible_outputs.slice(i,i+4).map(async row=>({role:row.role,...await read(row.pin)})));
  for(const row of rows){if(row.status!=="fulfilled")throw row.reason;visible[row.value.role]={pin:row.value.pin,raw:row.value.raw};}
 }
 const A={sources,source_files:sourceFiles,visible};
 for(const role of ["visible_entry","capture","original_index_packets","descriptor_census","root_visible_gate"])A[role]=await read(I[role]);
 const captured=parse(A.capture.raw).value;
 need(same(captured.terminal,I.original_terminal),"the exact original retained terminal part declaration");
 let terminal="",offset=0;
 for(let ordinal=0;ordinal<I.original_terminal.parts.length;ordinal++){
  const p=I.original_terminal.parts[ordinal];
  need(p.ordinal===ordinal&&p.byte_offset===offset&&p.pin.bytes<=400000,"whole original terminal ordered part");
  const part=await read(p.pin);terminal+=part.raw;offset+=p.pin.bytes;
 }
 need(I.original_terminal.parts.length===4&&offset===1289572&&equal(H.identity(terminal),I.original_terminal.identity),"whole original terminal EOF identity");
 A.terminal={raw:terminal,identity:I.original_terminal.identity};
 const commit=await Git.getJSON("/git/commits/"+FIXED.source_checkout.commit);
 need(commit.sha===FIXED.source_checkout.commit&&commit.tree.sha===FIXED.source_checkout.tree,"actual original commit tree");
 const sourceInput=parse(sources.pipeline_input.raw).value,entries=[];
 for(let i=0;i<sourceInput.files.length;i+=4){
  const rows=await Promise.allSettled(sourceInput.files.slice(i,i+4).map(async pin=>({pin,entry:await Git.readPath(FIXED.source_checkout.tree,pin.path)})));
  for(const row of rows){if(row.status!=="fulfilled")throw row.reason;const {pin,entry}=row.value;
   need(entry&&entry.path===pin.path.split("/").pop()&&entry.type==="blob"&&entry.mode==="100644"&&entry.sha===pin.blob_sha,"original physical checkout path "+pin.path);
   entries.push({pin,tree_entry:{path:entry.path,mode:entry.mode,type:entry.type,sha:entry.sha}});
  }
 }
 need(entries.length===767,"all767 original checkout bindings");
 A.checkout={...FIXED.source_checkout,resolved_commit:commit.sha,resolved_tree:commit.tree.sha,entries};
 const reportDelivery=await read(I.original_reports_manifest),manifest=parse(reportDelivery.raw).value;
 const requestBody=await read(I.reader_request),request=parse(requestBody.raw).value;
 // This fixed root receipt is a derived comparison model, not an original report.
 // Its eight exact-decimal tags already contain strings. Original report parsing stays strict.
 const rootReadback=await read(I.original_root_readback),rootReceipt=JSON.parse(rootReadback.raw);
 let metadataTags=0;
 function verifyDerivedMetadata(value){
  if(typeof value==="number")need(Number.isSafeInteger(value),"derived root metadata numeric values remain exact");
  else if(Array.isArray(value))value.forEach(verifyDerivedMetadata);
  else if(value&&typeof value==="object"){
   if(Object.prototype.hasOwnProperty.call(value,"__exact_decimal_integer__")){
    need(same(Object.keys(value),["__exact_decimal_integer__"])&&typeof value.__exact_decimal_integer__==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(value.__exact_decimal_integer__),"fixed derived decimal tag");
    metadataTags++;
   }else Object.values(value).forEach(verifyDerivedMetadata);
  }
 }
 verifyDerivedMetadata(rootReceipt);need(metadataTags===8,"all eight original derived INDEX timestamp tags");
 need(rootReceipt.status==="PASS_ALL29_COMPLETE_ORIGINAL_PARTS_AND_FOUR_WHOLE_IDENTITIES"&&rootReceipt.complete_original_parts===29&&rootReceipt.complete_original_bytes===11074369&&rootReceipt.all_four_whole_original_identities_verified===true&&rootReceipt.original_raw_not_JSON_reserialized===true&&rootReceipt.reader_SOURCE40_complete_original_raw_verified===true,"fixed complete root delivery receipt");
 need(rootReceipt.original_source.run===51461413252&&rootReceipt.original_source.job===159027447312&&rootReceipt.original_source.head===FIXED.source_checkout.commit&&rootReceipt.actual_reader.run===51466341108&&rootReceipt.actual_reader.job===159044109372,"fixed original source and independent reader executions");
 need(rootReceipt.archive_budget.status==="CLOSED_SUCCESS_ONE_SESSION_FOUR_ORIGINAL_REPORTS_WHOLE_READ"&&rootReceipt.archive_budget.archive_API_sessions===1&&rootReceipt.archive_budget.storage_body_GETs===1&&rootReceipt.archive_budget.part_POSTs===29&&rootReceipt.archive_budget.part_whole_GETs===29&&rootReceipt.actual_native===false&&rootReceipt.current_native_activation_granted===false,"closed original archive budget never reopened");
 need(manifest.schema==="heptatorch.common131.original-report-immutable-parts.v1"&&manifest.status==="PASS_WHOLE_FIXED_ARCHIVE_FOUR_ORIGINAL_REPORTS_AND_ALL_IMMUTABLE_PARTS"&&manifest.source_run_id===51461413252&&manifest.source_job_id===159027447312&&manifest.source_head===FIXED.source_checkout.commit&&manifest.original_report_bytes===11074369&&manifest.blob_part_count===29&&manifest.original_reports_JSON_reserialized===false&&manifest.API_requests===1&&manifest.storage_requests===1&&manifest.blob_POSTs===29&&manifest.blob_GETs===29&&manifest.retries===0,"complete fixed reader manifest");
 need(same(request.targets,api.targets)&&manifest.reports.length===4&&request.retained_parts_prefix===I.original_parts_prefix,"four fixed current report identities and part paths");
 const reports={},partReceipts=[];let total=0;
 for(let i=0;i<api.targets.length;i++){
  const t=api.targets[i],r=manifest.reports[i];let raw="",at=0;
  need(r.role===t.role&&r.member===t.member&&equal(r.identity,t.identity)&&r.part_count===t.expected_parts&&r.parts.length===t.expected_parts,"exact original target "+t.role);
  for(let j=0;j<r.parts.length;j++){
   const p=r.parts[j];
   need(p.ordinal===j&&p.offset===at&&p.pin.path===I.original_parts_prefix+t.role+"/part-"+String(j).padStart(3,"0")+".txt"&&p.pin.bytes>0&&p.pin.bytes<=400000,"one exact ordered complete original part");
   const b=await read(p.pin);raw+=b.raw;at+=p.pin.bytes;partReceipts.push({role:t.role,ordinal:j,offset:p.offset,pin:p.pin,complete_whole_read:true});
  }
  need(at===t.identity.bytes&&equal(H.identity(raw),t.identity),"complete current original report "+t.role);
  reports[t.role]={raw,identity:t.identity};total+=at;
 }
 need(partReceipts.length===29&&total===11074369,"entire29-part original-byte population");
 A.reports=reports;
 const review=api.verify(A),controls=control(H,api,A,parse);
 need(review.total_check_count===16894&&review.complete_report_count===4&&review.current_native_activation_granted===false&&controls.refusal_count===30&&controls.status==="PASS_ACTUAL_RETAINED_REPORT_MODELS_AND_ALL_TARGETED_REFUSALS","complete actual source semantic review and targeted refusals");
 return {review,controls,readback:{schema:"heptatorch.common131.complete-semantic-replay-readback.v1",input:entry.pin,source_checkout:FIXED.source_checkout,actual_source_tree_paths:767,selected_whole_source_files:61,source_roles:47,original_complete_visible_outputs:26,original_terminal_parts:4,original_report_parts:partReceipts,original_report_bytes:total,original_report_identities:api.targets,original_reports_manifest:reportDelivery.pin,original_root_readback:rootReadback.pin,reader_request:requestBody.pin,archive_or_log_GETs:0,ref_writes:0,hosted_JS_executed:true,CPython_reexecuted:false,actual_native:false,current_native_activation_granted:false}};
}
