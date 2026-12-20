function createMain3908Fixed1071PlanAdmission(U,parseJSON){
"use strict";const admitted=new WeakMap();
const eq=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));};
function admit(input){
 let checks=0;const need=(v,n)=>{if(!v)throw Error("fixed1071 complete plan admission: "+n);checks++;};
 const parse=(name)=>{const raw=input.complete_raw[name],p=input.complete_identities[name];need(typeof raw==="string"&&eq(U.identity(raw),p),"whole fixed input "+name);const v=parseJSON(raw);need(v.stats.complete_parse&&v.stats.duplicate_keys_rejected&&v.stats.all_unsafe_numeric_lexemes_preserved,"strict lossless input "+name);return v.value;};
 const plan=parse("plan"),collection=parse("collection"),handoff=parse("handoff"),result=parse("prepare"),selection=parse("selection"),contract=parse("contract"),manifest=parse("manifest"),lock=parse("source_lock");
 const pin=n=>input.complete_identities[n];
 need(plan.schema==="heptatorch.main3908.original48.complete-streaming-data-plan.v1"&&plan.profile===contract.schema&&collection.schema==="heptatorch.main3908.original48.complete-streaming-window-collection.v1"&&collection.profile===contract.schema,"fixed entire plan/collection profile");
 need(contract.schema==="heptatorch.main3908.original48.fixed1071-bounded-streaming-receive.v1"&&contract.artifact_id===17332949059&&eq(plan.original,contract.original)&&plan.original_artifact_id===contract.artifact_id&&eq(plan.original_ZIP,contract.zip)&&eq(plan.original_gzip,contract.original_gzip)&&eq(plan.original_manifest,pin("manifest"))&&eq(plan.fixed_selection,pin("selection")),"exact original artifact and source-owned selection");
 need(eq(contract.fixed_selection,pin("selection"))&&eq(contract.original_archive_manifest,pin("manifest"))&&eq(selection.complete_original_manifest,pin("manifest"))&&selection.original_run===50545500536&&selection.original_artifact===17332949059,"all complete source selection bindings");
 need(plan.complete_original_files===1071&&plan.complete_original_bytes===231463063&&plan.priority_case_files===672&&plan.priority_case_bytes===58477200&&plan.complete_current_proof_files===15&&plan.complete_files.length===1086&&plan.complete_parts.length===1333&&plan.complete_windows.length===16,"complete actual1071/15/1333/16 census");
 need(collection.window_count===16&&collection.complete_all_original_part_count===1301&&collection.complete_all_data_part_count===1333&&collection.complete_original_files===1071&&collection.complete_original_bytes===231463063&&collection.complete_case_files===672,"complete collection census");
 need(plan.every_part_is_arbitrary_bytes===true&&plan.complete_whole_hashes_and_EOF_independently_verified===true&&plan.runtime_or_application_qualified===false&&plan.original16MiB_global_predicate_passed===false&&plan.original64MiB_global_selected_predicate_passed===false&&plan.original_inline_failure_reclassified===false&&collection.native_or_application_qualification===false,"old global bounds and numerical boundaries not reclassified");
 need(eq(collection.whole_data_plan,pin("plan"))&&eq(handoff.whole_data_plan,pin("plan"))&&eq(handoff.whole_collection,pin("collection"))&&eq(handoff.complete_prepare_result,pin("prepare"))&&eq(result.complete_data_plan,pin("plan"))&&eq(result.complete_window_collection,pin("collection")),"all full plan/collection/result byte associations");
 need(result.status==="PASS_COMPLETE_FIXED1071_ORIGINAL_BYTE_WINDOWS_PREPARED"&&result.original_files===1071&&result.original_bytes===231463063&&result.original_parts===1301&&result.windows===16&&result.no231MB_selected_memory_aggregate===true&&result.native_or_Torch_executed===false&&result.archived_code_executed===false&&result.full_native_or_application_qualification===false&&result.actual_peak_memory_measured===false,"complete actual preparation scope");
 need(eq(result.memory_profile,contract.limits)&&eq(handoff.complete_source_lock,pin("source_lock"))&&eq(result.complete_source_lock,pin("source_lock"))&&eq(handoff.fixed_selection,pin("selection"))&&eq(result.fixed_selection,pin("selection")),"all original limits and complete prepared sources");
 const context=result.source_context;need(eq(context,handoff.source_context)&&context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&context.GITHUB_RUN_ID==="50555634386"&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_SHA==="a7453c6b8938297a9565c2a8e888c967635c18e2"&&context.GITHUB_JOB==="prepare"&&context.GITHUB_REF==="refs/heads/hia/continuation-20261215","complete actual prepare context");
 function fact(v,cap,name){need(v&&eq(Object.keys(v).sort(),["bytes","sha256"])&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&v.bytes<=cap&&/^[0-9a-f]{64}$/.test(v.sha256),"complete bounded identity "+name);}
 function path(p){need(typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.split("/").every(s=>s!==""&&s!=="."&&s!==".."),"canonical complete relative path "+p);}
 function integer(v){return Number.isSafeInteger(v)||v&&eq(Object.keys(v),["exact_integer"])&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer);}
 function physical(v,bytes,name){need(v&&eq(Object.keys(v).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"])&&Object.values(v).every(integer)&&v.st_size===bytes&&v.st_nlink===1&&(v.st_mode&61440)===32768,"all seven lossless original physical integers "+name);}
 const original=new Map(manifest.complete_files.map(x=>[x.path,x]));need(original.size===4467&&manifest.complete_files.length===4467&&selection.complete_ordered_originals.length===1071,"whole4467 archive and1071 unique selection");
 const proofPaths=["after-artifacts.json","after-binding.json","after-jobs.json","after-run.json","before-artifacts.json","before-binding.json","before-jobs.json","before-run.json","complete-TAR-readback.json","complete-ZIP-readback.json","complete-original-byte-reception.json","download.json","source-after.json","source-before.json","workflow-context.json"];
 need(eq(plan.complete_files.slice(1071).map(f=>f.path),proofPaths),"all15 complete current-proof filenames");
 const fileProofs=[],paths=new Set(),members=new Set();let originalBytes=0,proofBytes=0,caseBytes=0,originalParts=0,ordinal=0;
 const cases=new Map(),expectedNames=["frames.json","report.json","requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json"];
 for(let i=0;i<plan.complete_files.length;i++){
  const f=plan.complete_files[i];path(f.path);need(f.ordinal===i&&!paths.has(f.kind+"/"+f.path),"ordered unique full file "+i);paths.add(f.kind+"/"+f.path);
  fact(f.complete_identity,i<1071?25578109:67108864,f.path);physical(f.prepared_physical,f.complete_identity.bytes,"prepared "+i);
  need(f.case_priority===(i<672)&&f.kind===(i<1071?"original":"current-proof"),"exact original/proof/case provenance "+i);
  if(i<1071){
   const fixed=selection.complete_ordered_originals[i],m=original.get(f.path);
   need(fixed.ordinal===i&&fixed.path===f.path&&m&&eq(f.complete_identity,fixed.identity)&&eq(f.complete_identity,m.identity)&&f.original_mode===fixed.mode&&f.original_mode===m.mode&&eq(f.original_physical,m.physical),"whole original manifest, selection, mode and physical "+i);
   physical(f.original_physical,f.complete_identity.bytes,"original "+i);
   need(f.old16MiB_original_predicate_passed===(f.complete_identity.bytes<=16777216),"precise old file-size outcome "+i);
   if(f.complete_identity.bytes>16777216)need(selection.complete_fixed_oversized_originals.some(e=>e.path===f.path&&eq(e.identity,f.complete_identity)&&e.mode===f.original_mode),"one exact two fixed oversized originals "+i);
   originalBytes+=f.complete_identity.bytes;originalParts+=f.complete_parts.length;
   if(i<672){const pieces=f.path.split("/"),leaf=pieces.pop(),key=pieces.join("/");need(expectedNames.includes(leaf),"one exact original case filename "+i);const a=cases.get(key)||[];a.push(leaf);cases.set(key,a);caseBytes+=f.complete_identity.bytes;}
  }else{need(f.original_physical===null&&f.original_mode===null&&f.old16MiB_original_predicate_passed===null,"proof does not forge original metadata "+i);proofBytes+=f.complete_identity.bytes;}
  need(f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"complete part population including empty original "+i);
  let at=0;
  for(let j=0;j<f.complete_parts.length;j++,ordinal++){
   const p=f.complete_parts[j];need(eq(p,plan.complete_parts[ordinal])&&p.ordinal===ordinal&&p.file_ordinal===i&&p.part_index===j&&p.start===at,"same exact globally ordered original interval "+ordinal);
   const size=Math.min(675000,f.complete_identity.bytes-at);fact(p.raw_identity,675000,"raw "+ordinal);fact(p.compressed_identity,3145728,"compressed "+ordinal);
   const member=(i<1071?"original1071/":"recovery-proof/")+f.path+".part-"+String(j).padStart(4,"0")+".bin";
   need(p.member===member&&!members.has(member)&&p.role===(i<1071?"complete-fixed-main3908-original-byte-part":"complete-fixed-main3908-receiver-proof-part"),"exact complete part name and role "+ordinal);members.add(member);
   need(p.raw_identity.bytes===size&&p.end_exclusive===at+size&&Number.isSafeInteger(p.window)&&p.window>=0&&p.window<16&&p.compressed_identity.bytes>=6&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.encoded_characters<=3145728&&p.chunk_count===Math.ceil(p.encoded_characters/16384),"bounded675k/1MiB zlib/chunk metadata "+ordinal);
   at=p.end_exclusive;
  }
  need(at===f.complete_identity.bytes,"complete declared original/proof EOF "+i);
  fileProofs.push({ordinal:i,kind:f.kind,path:f.path,complete_identity:f.complete_identity,original_mode:f.original_mode,complete_part_count:f.complete_parts.length,first_part_ordinal:f.complete_parts[0].ordinal,last_part_ordinal:f.complete_parts.at(-1).ordinal,case_priority:f.case_priority,whole_bytes_received:false});
 }
 need(ordinal===1333&&originalParts===1301&&originalBytes===231463063&&caseBytes===58477200&&cases.size===96,"complete actual file/part/byte/case census");
 for(const[name,files]of cases)need(eq(files,expectedNames),"all seven unaltered case originals "+name);
 const windowProofs=[];let next=0,encoded=0,totalRaw=0;
 for(let i=0;i<16;i++){
  const w=plan.complete_windows[i],c=collection.complete_windows[i],e=c.complete_EOF,ps=w.complete_part_ordinals.map(o=>plan.complete_parts[o]),fileOrdinals=[...new Set(ps.map(p=>p.file_ordinal))];
  need(w.window===i&&c.window===i&&ps.length>0&&eq(w.complete_part_ordinals,ps.map((_,j)=>next+j))&&ps.every(p=>p.window===i),"all complete contiguous window part ordinals "+i);next+=ps.length;
  need(eq(w.file_ordinals,fileOrdinals)&&w.raw_part_bytes===ps.reduce((s,p)=>s+p.raw_identity.bytes,0)&&w.data_encoded_characters===ps.reduce((s,p)=>s+p.encoded_characters,0)&&w.complete_chunk_count===ps.reduce((s,p)=>s+p.chunk_count,0)&&w.complete_file_bytes_referenced===fileOrdinals.reduce((s,j)=>s+plan.complete_files[j].complete_identity.bytes,0),"all whole window byte and file counts "+i);
  fact(c.complete_index,675000,"index "+i);fact(c.complete_log,16777216,"prepared log "+i);fact(w.complete_data_log,16777216,"prepared data log "+i);
  need(w.data_log_path==="windows/window-"+String(i).padStart(4,"0")+".data.log"&&c.log_path==="windows/window-"+String(i).padStart(4,"0")+".log"&&c.index_path==="windows/window-"+String(i).padStart(4,"0")+"-index.json","all exact prepared handoff paths "+i);
  need(e.schema==="heptatorch.main3908.original48.prepared-window-EOF.v1"&&e.status==="COMPLETE_PREPARED_ORIGINAL_BYTES_WINDOW_EOF"&&e.window===i&&eq(e.whole_data_plan,pin("plan"))&&eq(e.complete_index,c.complete_index)&&e.data_encoded_characters===w.data_encoded_characters&&e.complete_encoded_characters===w.data_encoded_characters+e.index_encoded_characters&&e.complete_raw_part_bytes===w.raw_part_bytes&&e.complete_file_bytes_referenced===w.complete_file_bytes_referenced&&e.distinct_files_referenced===fileOrdinals.length&&e.complete_data_part_count===ps.length&&e.complete_chunk_count>=w.complete_chunk_count&&e.original_failure_reclassified===false&&e.actual_native_or_application_qualification===false,"entire prepared EOF fields "+i);
  need(w.data_encoded_characters<=3145728&&e.index_encoded_characters<=524288&&e.complete_encoded_characters+524288<=4194304&&w.raw_part_bytes+c.complete_index.bytes+675000<=67108864&&w.complete_file_bytes_referenced+c.complete_index.bytes+675000<=67108864&&fileOrdinals.length+2<=256,"unchanged all-stream reserved metadata/raw/encoded/file caps "+i);
  encoded+=e.complete_encoded_characters;totalRaw+=w.raw_part_bytes;
  windowProofs.push({window:i,parts:ps.length,first_part:ps[0].ordinal,last_part:ps.at(-1).ordinal,files:fileOrdinals.length,raw:w.raw_part_bytes,encoded_before_delivery:e.complete_encoded_characters,complete_index:c.complete_index,complete_prepared_log:c.complete_log,actual_delivery_received:false});
 }
 need(next===1333&&encoded===collection.complete_all_encoded_characters&&encoded===43240720&&totalRaw===originalBytes+proofBytes,"whole measured window totals without treating per-window caps as global success");
 need(handoff.schema==="heptatorch.main3908.original48.complete-streaming-handoff.v1"&&handoff.complete_file_count===51&&handoff.complete_files.length===51&&new Set(handoff.complete_files.map(f=>f.path)).size===51&&handoff.complete_file_bytes===handoff.complete_files.reduce((s,r)=>s+r.identity.bytes,0)&&handoff.complete_file_bytes+pin("handoff").bytes<=536870912&&handoff.complete_files.length+1<=512,"complete same-run handoff population and caps");
 const hmap=new Map(handoff.complete_files.map(f=>[f.path,f.identity]));
 for(const[n,key]of [["complete-data-plan.json","plan"],["complete-window-collection.json","collection"],["prepare-result.json","prepare"]])need(eq(hmap.get(n),pin(key)),"whole handoff metadata identity "+n);
 for(let i=0;i<16;i++){const w=plan.complete_windows[i],c=collection.complete_windows[i];need(eq(hmap.get(w.data_log_path),w.complete_data_log)&&eq(hmap.get(c.log_path),c.complete_log)&&eq(hmap.get(c.index_path),c.complete_index),"whole handoff window identities "+i);}
 const proof={schema:"heptatorch.main3908.fixed1071.plan-admission.v1",status:"PASS_COMPLETE_PREPARED_PLAN_METADATA_ONLY",complete_input_identities:input.complete_identities,checks,complete_files:fileProofs,complete_windows:windowProofs,original_files:1071,current_proof_files:15,original_parts:1301,current_proof_parts:32,original_bytes:originalBytes,current_proof_bytes:proofBytes,priority_case_files:672,priority_case_directories:96,priority_case_bytes:caseBytes,prepared_encoded_including_indices:encoded,actual_delivery_proof_encoded:null,host_original_payload_files_received:0,native_or_application_qualified:false};
 const token={proof};admitted.set(token,{plan,collection,handoff,result,selection,contract,manifest,lock,context,pins:input.complete_identities});return token;
}
function data(token){if(!admitted.has(token))throw Error("whole fixed plan must first be admitted by this factory");return admitted.get(token);}
return{admit,data,equal:eq};
}
