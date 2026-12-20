function createTensor3908TwoWindowBindings(U,parseJSON,gitBlobSha){
"use strict";
const fixedProfile={blob_sha:"61a25cff03262564c800e0dcbd245d276bf22003",bytes:5176,sha256:"996697db1a57e1239e2a45a46a47b38472cd2fbb33206145827c1c94cf1864a9"};
const tokens=new WeakMap();
function freezeAll(value){if(value&&typeof value==="object"&&!Object.isFrozen(value)){for(const item of Object.values(value))freezeAll(item);Object.freeze(value);}return value;}
function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&equal(a[k],b[k]));}
function must(v,s){if(!v)throw Error("Tensor3908 two-window binding: "+s);}
function identity(x){return{bytes:x.bytes,sha256:x.sha256};}
function pin(raw,p){return typeof raw==="string"&&equal(U.identity(raw),identity(p))&&gitBlobSha(raw)===p.blob_sha;}
function parse(raw,need,label){const v=parseJSON(raw);need(v.stats.complete_parse&&v.stats.duplicate_keys_rejected&&v.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless JSON "+label);return v.value;}
function relative(s,need){need(typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&!s.includes("\0")&&s.split("/").every(x=>x&&x!=="."&&x!==".."),"safe complete relative path");return s;}
function pathOrder(a,b){const x=a.split("/"),y=b.split("/");for(let i=0;i<Math.min(x.length,y.length);i++){if(x[i]!==y[i])return x[i]<y[i]?-1:1;}return x.length-y.length;}
function physical(x,bytes,need,label){
 need(x&&equal(Object.keys(x).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"]),"all seven physical fields "+label);
 const integer=v=>Number.isSafeInteger(v)||v&&typeof v==="object"&&equal(Object.keys(v),["exact_integer"])&&typeof v.exact_integer==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer);
 need(Object.values(x).every(integer)&&x.st_size===bytes&&x.st_nlink===1&&Number.isSafeInteger(x.st_mode)&&(x.st_mode&61440)===32768,"lossless physical integers, regular mode, size and nlink "+label);
}
function admit(profileRaw,raws){
 must(pin(profileRaw,fixedProfile),"whole fixed Root profile");
 const p=parseJSON(profileRaw).value,names=Object.keys(p.complete_sources);
 must(equal(Object.keys(raws).sort(),names.slice().sort())&&names.length===8,"all eight fixed producer inputs");
 for(const name of names)must(pin(raws[name],p.complete_sources[name]),"whole immutable producer "+name);
 const c=parseJSON(raws["contract.json"]).value,parent=parseJSON(raws["original-contract.json"]).value,lock=parseJSON(raws["source-lock.json"]).value;
 must(p.schema==="heptatorch.public.tensor3908.two-window-host-profile.v1"&&p.producer_run===50582945112&&p.producer_attempt===1&&p.producer_workflow_id===461031868&&p.source_head==="82683624aa7a56ddc1a3e6b73cb0437d64e15f7c","fixed new producer lineage");
 must(equal(p.jobs,[{window:0,id:156079903492,name:"receive (0)"},{window:1,id:156079903674,name:"receive (1)"}]),"two exact original producer jobs");
 must(c.schema==="heptatorch.public.tensor3908.fixed-receipt-ZIP-windows.v1"&&equal(c.limits,parent.limits),"whole source-owned original limits");
 must(c.original.run_id===50570877795&&c.original.job_id===156042288008&&c.original.head==="9bfcef3f81e43fbf2601c0f7dd0318a0fd6a59b4"&&c.original.run_conclusion==="failure","separate original failed receiver");
 must(c.artifact_id===17347049206&&equal(c.zip,{bytes:4757234,sha256:"4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"}),"one fixed original receipt ZIP");
 must(c.whole_member_count===188&&c.whole_part_count===8&&c.raw_part_bytes===675000&&equal(c.window_part_ranges,[[0,4],[4,8]])&&p.expected_output_files===19&&p.metadata_names.length===15,"fixed two-window complete output layout");
 must(Object.keys(lock.files).length===16&&lock.schema==="heptatorch.public.tensor3908.receipt-zip-window-source-lock.v1","complete sixteen-file producer source lock");
 for(const name of names.filter(n=>n!=="source-lock.json"))must(equal(lock.files[name],identity(p.complete_sources[name])),"source lock binds fixed producer "+name);
 must(parent.original.run_id===50553892940&&parent.original.run_conclusion==="success"&&parent.original_public_cli_copy.complete_selected_identities.length===158&&parent.original_public_cli_copy.complete_selected_identities.reduce((n,x)=>n+x.bytes,0)===33880354,"historical application and every selected identity remain separate");
 must(equal(p.host_limits,{complete_log_bytes:16777216,part_bytes:675000,stream_bytes:1048576,chunk_characters:16384,complete_encoded_characters:4194304,complete_file_bytes:16777216,total_decoded_file_bytes:67108864,maximum_export_files:256,storage_part_base64_characters:900000}),"all fixed host bounds");
 const original={run:parseJSON(raws["original-run.json"]).value,jobs:parseJSON(raws["original-jobs.json"]).value,artifacts:parseJSON(raws["original-artifacts.json"]).value};
 must(original.jobs.total_count===1&&original.jobs.jobs.length===1&&original.artifacts.total_count===1&&original.artifacts.artifacts.length===1,"entire frozen failed receiver population");
 const token=Object.freeze({profile:fixedProfile,scope:"SOURCE_ONLY_UNTIL_DURABLE_ROOT_START"});
 tokens.set(token,freezeAll({profile:p,contract:c,parent,lock,original,sourceRawIdentities:Object.fromEntries(names.map(n=>[n,identity(p.complete_sources[n])]))}));return token;
}
function data(token){must(tokens.has(token),"only an admitted complete source token");return tokens.get(token);}
function official(token,raws,window,need){
 const d=data(token),p=d.profile;
 need(window===0||window===1,"fixed window0 or window1");
 const run=parse(raws.run,need,"new producer run"),jobs=parse(raws.jobs,need,"new producer jobs"),artifacts=parse(raws.artifacts,need,"new producer artifacts");
 need(run.id===p.producer_run&&run.run_attempt===p.producer_attempt&&run.head_sha===p.source_head&&run.workflow_id===p.producer_workflow_id&&run.path===p.producer_workflow_path&&run.head_branch===p.producer_branch&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","entire fixed completed two-window producer run");
 need(jobs.total_count===2&&Array.isArray(jobs.jobs)&&jobs.jobs.length===2,"both complete actual producer jobs");
 const completeJobs=[];
 for(const fixed of p.jobs){
  const found=jobs.jobs.filter(j=>j.id===fixed.id);need(found.length===1,"one fixed job "+fixed.window);const j=found[0];
  need(j.name===fixed.name&&j.run_id===p.producer_run&&j.run_attempt===1&&j.head_sha===p.source_head&&j.status==="completed"&&j.conclusion==="success","whole completed fixed job "+fixed.window);
  need(Array.isArray(j.steps)&&j.steps.length>=5&&j.steps.every((s,i)=>Number.isSafeInteger(s.number)&&s.number>0&&(i===0||s.number>j.steps[i-1].number)&&s.status==="completed"&&s.conclusion==="success"),"all complete successful step records "+fixed.window);
  const actual=j.steps.filter(s=>p.required_step_names.includes(s.name));
  need(equal(actual.map(s=>s.name),p.required_step_names),"all five exact producer steps in source order "+fixed.window);
  const extras=["Set up job","Post "+p.required_step_names[0],"Complete job"];
  need(j.steps.every(s=>p.required_step_names.includes(s.name)||extras.includes(s.name))&&new Set(j.steps.map(s=>s.name)).size===j.steps.length,"no omitted, duplicated or unrecognized job step "+fixed.window);
  completeJobs.push(j);
 }
 need(artifacts.total_count===2&&Array.isArray(artifacts.artifacts)&&artifacts.artifacts.length===2&&new Set(artifacts.artifacts.map(a=>a.id)).size===2,"both complete actual output artifacts");
 const completeArtifacts=p.artifact_names.map((name,n)=>{
  const rows=artifacts.artifacts.filter(a=>a.name===name);need(rows.length===1,"one exact output artifact "+n);const a=rows[0];
  need(Number.isSafeInteger(a.id)&&a.id>0&&Number.isSafeInteger(a.size_in_bytes)&&a.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(a.digest)&&a.expired===false&&a.workflow_run.id===p.producer_run&&a.workflow_run.head_sha===p.source_head,"complete actual artifact identity and origin "+n);
  return a;
 });
 return{complete_run:run,complete_jobs:jobs,complete_artifacts:artifacts,selected_job:completeJobs[window],selected_artifact:completeArtifacts[window],complete_jobs_in_window_order:completeJobs,complete_artifacts_in_window_order:completeArtifacts};
}

function controls(token,value,need){
 const d=data(token),p=d.profile,c=d.contract,accepted=new Set([0,1,5,11]);
 const labels=["eight exact whole-ZIP byte intervals and two nonoverlapping four-part windows","zero-byte original stream remains represented","negative original extent","boolean is not an integer extent","zero part size","actual generated official function with all complete frozen objects","missing exact artifact","extra artifact is not silently ignored","replacement artifact identity","wrong original source head","changed complete original job","unchanged original exporter receives complete byte and empty streams","actual original total guard refuses before any chunk and retains complete proposed inventory"];
 need(value.schema==="heptatorch.public.tensor3908.receipt-window-finite-controls.v1"&&value.status==="PASS_ACTUAL_CPYTHON_GENERATED_WINDOW_INTERFACES_ONLY"&&value.control_count===13&&Array.isArray(value.complete_controls)&&value.complete_controls.length===13,"complete actual thirteen CPython control result");
 need(equal(value.complete_generated_source,identity(p.complete_sources["receive.py"]))&&equal(value.fixed188_original_names,c.complete_expected_ZIP_names),"actual controls bind entire generated source and all188 original names");
 for(const k of ["original_artifact_downloaded","original_ZIP_decoded","native_executed","Torch_executed","original_codec_controls_reexecuted"])need(value[k]===false,"control execution boundary "+k);
 value.complete_controls.forEach((r,i)=>{
  need(r.label===labels[i]&&r.synthetic_control===true,"exact source-owned control "+i);
  if(accepted.has(i))need(r.accepted===true&&!Object.hasOwn(r,"rejected")&&Object.hasOwn(r,"complete_result"),"one actual acceptance "+i);
  else need(r.rejected===true&&!Object.hasOwn(r,"accepted")&&["ValueError","AssertionError","KeyError"].includes(r.exception_type)&&typeof r.message==="string"&&r.message.length>0&&typeof r.complete_traceback==="string"&&r.complete_traceback.includes("Traceback"),"one complete actual refusal and traceback "+i);
 });
 const layout=Array.from({length:8},(_,i)=>({index:i,start:i*675000,end:Math.min((i+1)*675000,4757234)}));
 need(equal(value.complete_controls[0].complete_result,layout)&&equal(value.complete_controls[1].complete_result,[{index:0,start:0,end:0}]),"actual complete interval and empty-stream controls");
 const keys=["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"];
 need(equal(value.complete_controls[5].complete_result,{complete_original_job:d.original.jobs.jobs[0],complete_original_artifacts:d.original.artifacts,original_run:Object.fromEntries(keys.map(k=>[k,d.original.run[k]]))}),"actual positive official control returns the entire frozen original objects");
 const e=value.complete_controls[11].complete_result;
 need(e&&e.complete_result.complete_file_count===2&&Array.isArray(e.complete_chunk_rows)&&e.complete_inventory.file_count===2&&equal(e.complete_inventory.files.map(f=>f.path),["bytes.bin","empty.bin"])&&e.complete_inventory.files[1].complete_identity.bytes===0&&e.complete_inventory.files[1].complete_parts.length===1,"actual unchanged original exporter byte and empty controls complete");
 need(e.complete_chunk_rows.every(r=>Object.keys(r).length===12&&r.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&r.encoded.length<=16384)&&e.complete_result.complete_encoded_characters_including_inventory<=4194304,"actual control original strict12 rows and total cap");
 need(value.complete_controls.filter(r=>r.accepted===true).length===4&&value.complete_controls.filter(r=>r.rejected===true).length===9,"exact four acceptances and nine refusals");
 return{complete_control_result:value,controls:13,accepted:4,rejected:9,actual_source:identity(p.complete_sources["receive.py"])};
}

function originalInventory(token,m,need){
 const d=data(token),p=d.profile,c=d.contract,parent=d.parent,z=m["complete-ZIP-readback.json"],selected=parent.original_public_cli_copy.complete_selected_identities,b=m["original-bindings.json"],oldInv=m["original-transport-inventory.json"];
 need(b.schema==="heptatorch.public.tensor3908.receipt-original-bindings.v1"&&b.status==="PASS_COMPLETE_ORIGINAL_RECEIPT_BYTES_ONLY"&&b.complete_original_selected_files===158&&b.complete_original_selected_bytes===33880354&&b.original_proposed_file_count===175,"complete original selected and failed export census");
 need(Array.isArray(b.complete_original_selected_rows)&&b.complete_original_selected_rows.length===158,"all158 full selected original rows");
 selected.forEach((f,i)=>{
  const r=b.complete_original_selected_rows[i],name="selected/"+String(i).padStart(4,"0")+".bin",id={bytes:f.bytes,sha256:f.sha256};
  need(r.original_path===f.path&&r.stored_path===name&&equal(r.identity,id)&&r.every_original_payload_byte_received===true,"every selected original mapping "+i);
  need(equal(z.complete_members[c.receipt_prefix+name].identity,id),"producer whole ZIP binds selected binary "+i);
 });
 need(equal(z.complete_members[c.receipt_prefix+"original-manifest.json"].identity,parent.original_public_cli_copy.original_manifest),"exact original full manifest identity");
 need(equal(z.complete_members[c.receipt_prefix+"transport-inventory.json"].identity,b.original_inventory)&&equal(z.complete_members[c.receipt_prefix+"result.json"].identity,b.original_complete_receipt),"whole old inventory and complete receipt identity");
 need(oldInv.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&oldInv.file_count===175&&oldInv.files.length===175&&oldInv.raw_part_bytes===675000&&equal(oldInv.original_run,parent.original)&&equal(oldInv.original_artifact,{id:parent.artifact_id,name:parent.artifact_name,...parent.zip}),"whole old proposed175-file inventory origin");
 for(const k of ["actual_archive_code_executed","actual_native_reexecuted","actual_Torch_reexecuted","original_failure_reclassified"])need(oldInv[k]===false,"old inventory scope "+k);
 need(oldInv.public_qualification==="HOLD"&&oldInv.all_selected_and_metadata_files_complete===true,"original complete inventory is transport-only");
 const expectedNames=c.complete_expected_ZIP_names.filter(n=>n.startsWith(c.receipt_prefix)&&n!==c.receipt_prefix+"transport-inventory.json").map(n=>n.slice(c.receipt_prefix.length)).sort(pathOrder);
 need(equal(oldInv.files.map(f=>f.path),expectedNames)&&new Set(expectedNames).size===175,"all old original Path-component-sorted names");
 let rawTotal=0,encodedFiles=0,partTotal=0;
 oldInv.files.forEach((f,i)=>{
  relative(f.path,need);need(f.ordinal===i&&equal(f.complete_identity,z.complete_members[c.receipt_prefix+f.path].identity),"whole old proposed original identity "+i);physical(f.current_physical,f.complete_identity.bytes,need,"old inventory "+i);
  need(Array.isArray(f.complete_parts)&&f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"all old original675k intervals "+i);
  let offset=0;f.complete_parts.forEach((q,j)=>{
   need(q.index===j&&q.start===offset&&q.end===Math.min(offset+675000,f.complete_identity.bytes)&&q.raw_identity.bytes===q.end-q.start&&/^[0-9a-f]{64}$/.test(q.raw_identity.sha256)&&q.member==="tensor-baseline/"+f.path+".part-"+j&&q.role==="complete-public-tensor-baseline-original-and-receiver-bytes","whole old interval coordinates and identity "+i+"/"+j);
   need(Number.isSafeInteger(q.encoded_characters)&&q.encoded_characters>0&&q.encoded_characters%4===0&&Number.isSafeInteger(q.chunk_count)&&q.chunk_count===Math.ceil(q.encoded_characters/16384),"whole old encoded and chunk census "+i+"/"+j);
   offset=q.end;encodedFiles+=q.encoded_characters;partTotal++;
  });need(offset===f.complete_identity.bytes,"whole old interval EOF "+i);rawTotal+=f.complete_identity.bytes;
 });
 need(rawTotal===oldInv.complete_raw_file_bytes&&b.original_proposed_part_count===partTotal&&b.original_complete_raw_including_inventory===rawTotal+b.original_inventory.bytes,"whole old raw/part total including original inventory");
 need(Number.isSafeInteger(b.original_complete_encoded_including_inventory)&&b.original_complete_encoded_including_inventory>=encodedFiles&&b.original_complete_encoded_including_inventory%4===0,"old encoded total includes complete inventory without recompression inference");
 const predicates={encoded:b.original_complete_encoded_including_inventory<=c.limits.maximum_encoded_characters,raw:b.original_complete_raw_including_inventory<=c.limits.maximum_export_raw_bytes};
 need(equal(b.original_global_limit_predicates,predicates)&&!Object.values(predicates).every(Boolean)&&b.original_global_export_passed===false&&b.original_failure_reclassified===false&&b.original_physical_records_are_historical_data===true&&b.selected_bodies_are_inside_whole_ZIP_byte_parts===true&&b.current_native_or_Torch_execution===false&&b.public_tensor_qualified===false,"old global refusal and complete historical byte scope retained");
 return{complete_original_selected_rows:b.complete_original_selected_rows,complete_old_inventory:oldInv,old_proposed_raw_file_bytes:rawTotal,old_proposed_parts:partTotal,old_file_encoded_characters:encodedFiles,old_inventory_encoded_characters:b.original_complete_encoded_including_inventory-encodedFiles,original_global_limit_predicates:predicates,original_global_failure_preserved:true};
}

function metadata(token,window,raws,need){
 const d=data(token),p=d.profile,c=d.contract,m={};
 need(equal(Object.keys(raws).sort(),p.metadata_names.slice().sort()),"all fifteen exact whole JSON metadata files");
 for(const name of p.metadata_names)m[name]=parse(raws[name],need,name);
 const keys=["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"];
 for(const label of ["before","after"]){
  const r=m[label+"-run.json"],j=m[label+"-jobs.json"],a=m[label+"-artifacts.json"],b=m[label+"-binding.json"];
  need(equal(Object.fromEntries(keys.map(k=>[k,r[k]])),Object.fromEntries(keys.map(k=>[k,d.original.run[k]])))&&r.id===50570877795&&r.status==="completed"&&r.conclusion==="failure","preserved original failed run "+label);
  need(equal(j,d.original.jobs)&&equal(a,d.original.artifacts),"whole original jobs and artifact objects "+label);
  need(equal(b,{complete_original_job:j.jobs[0],complete_original_artifacts:a,original_run:Object.fromEntries(keys.map(k=>[k,r[k]]))}),"exact whole original official binding "+label);
 }
 need(equal(m["before-binding.json"],m["after-binding.json"]),"whole original before/after official identity");
 const before=m["source-before.json"],after=m["source-after.json"];
 need(equal(before,after)&&equal(before.complete_source_lock,identity(p.complete_sources["source-lock.json"]))&&equal(Object.keys(before.complete_sources).sort(),Object.keys(d.lock.files).sort()),"complete current source physical custody before and after");
 for(const [name,fixed]of Object.entries(d.lock.files)){const r=before.complete_sources[name];need(equal(r.identity,fixed),"entire actual source "+name);physical(r.physical,fixed.bytes,need,"source "+name);}
 const context=m["workflow-context.json"];
 need(context.GITHUB_REPOSITORY===p.repository&&context.GITHUB_SHA===p.source_head&&context.GITHUB_REF==="refs/heads/"+p.producer_branch&&context.GITHUB_RUN_ID===String(p.producer_run)&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_JOB==="receive"&&context.GITHUB_WORKFLOW_REF===p.repository+"/"+p.producer_workflow_path+"@refs/heads/"+p.producer_branch,"exact current producer workflow context");
 const z=m["complete-ZIP-readback.json"];
 need(z.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&z.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&equal(z.ZIP,c.zip)&&z.member_count===188&&equal(Object.keys(z.complete_members).sort(),c.complete_expected_ZIP_names.slice().sort()),"whole producer ZIP readback and all188 original members");
 for(const k of ["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full"])need(z[k]===true,"complete original producer ZIP predicate "+k);
 for(const k of ["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])need(z[k]===false,"producer ZIP scope "+k);
 need(z.public_qualification==="HOLD","producer ZIP readback is not application qualification");
 let expanded=0;
 for(const [name,row]of Object.entries(z.complete_members)){
  relative(name,need);need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256)&&row.complete_compressed_extent===true&&row.complete_uncompressed_extent_CRC32_and_SHA256===true,"complete producer member receipt "+name);
  const q=row.original_ZIP_metadata;
  need(q&&q.expanded===row.identity.bytes&&[0,8].includes(q.method)&&Number.isSafeInteger(q.compressed)&&q.compressed>=0&&Number.isSafeInteger(q.local)&&q.local>=0&&Number.isSafeInteger(q.crc32)&&q.crc32>=0&&q.crc32<=4294967295,"whole producer member ZIP fields "+name);
  need(row.raw_deflate_EOF_verified===(q.method===8)&&row.stored_payload_extent_verified===(q.method===0),"original member compression proof "+name);expanded+=row.identity.bytes;
 }
 need(expanded<=c.limits.maximum_export_raw_bytes,"whole original producer expanded-byte bound");
 const b=m["original-bindings.json"],w=m["window.json"],old=originalInventory(token,m,need);
 need(equal(U.identity(raws["original-transport-inventory.json"]),b.original_inventory),"entire unchanged original175-file inventory raw identity");
 need(w.schema==="heptatorch.public.tensor3908.fixed-receipt-ZIP-window.v1"&&w.status==="PASS_FIXED_ORIGINAL_ZIP_WINDOW_READY_FOR_ORIGINAL_BOUNDED_EXPORT"&&w.window===window&&w.windows===2&&equal(w.original_run,c.original)&&w.original_artifact_id===c.artifact_id&&equal(w.whole_ZIP,c.zip),"exact current window refers to one failed original receipt ZIP");
 need(equal(w.complete_ZIP_after_readback.identity,c.zip)&&w.complete_ZIP_after_readback.complete_EOF===true,"whole original ZIP final physical readback");physical(w.complete_ZIP_after_readback.physical,c.zip.bytes,need,"final original ZIP");
 need(w.complete_ZIP_member_count===188&&w.complete_ZIP_expanded_bytes===expanded&&equal(w.source_contract,identity(p.complete_sources["contract.json"]))&&equal(w.complete_original_inventory,b.original_inventory)&&w.complete_original_selected_files===158&&w.complete_original_selected_bytes===33880354,"whole current window source and metadata bindings");
 const all=w.complete_all_ZIP_byte_parts;
 need(Array.isArray(all)&&all.length===8,"all eight complete original ZIP interval identities");
 all.forEach((q,i)=>need(q.index===i&&q.start===i*675000&&q.end===Math.min((i+1)*675000,4757234)&&q.raw_identity.bytes===q.end-q.start&&/^[0-9a-f]{64}$/.test(q.raw_identity.sha256)&&q.stored_path==="ZIP-parts/"+String(i).padStart(4,"0")+".bin","fixed complete ZIP interval "+i));
 need(equal(w.complete_this_window_parts,all.slice(...p.window_ranges[window])),"exact four current ZIP parts");
 for(const k of ["original_global_export_passed","original_failure_reclassified","both_windows_host_received","native_reexecuted","Torch_reexecuted","public_tensor_qualified"])need(w[k]===false,"window scope "+k);
 need(w.entire_two_window_collection_required===true,"the entire original ZIP requires both independent windows");
 return{complete_window:w,complete_original_bindings:b,complete_original_inventory:m["original-transport-inventory.json"],complete_ZIP_readback:z,complete_source_custody:before,complete_workflow_context:context,all_ZIP_part_identities:all,complete_old_inventory_recheck:old,selected_original_files:158,selected_original_bytes:33880354,producer_ZIP_member_receipts:188,host_ZIP_members_decoded:false};
}

return{admit,data,official,controls,metadata,equal,identity,parse,relative,pathOrder,physical,fixedProfile};
}
