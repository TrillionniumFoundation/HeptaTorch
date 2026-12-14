function verifyOwn1524ColdRoot(H, canon, rawMCP, lossless, cap, rel, roots, prepared, originalAuthority, originalSDKs, rootApproval) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const pin=t=>{const b=H.utf8(t);return {bytes:b.length,sha256:H.sha256(b),git_blob_sha1:H.gitBlob(b)};};
 const equal=(a,b)=>canon(a)===canon(b);
 const checkPin=(t,p,label)=>{const q=pin(t);for(const k of ["bytes","sha256","git_blob_sha1"])need(q[k]===p[k],label+" "+k);return q;};
 need(cap.job_id==="1a2723d06bf-10ced-15a68","one original job");
 checkPin(cap.original_authority.text,cap.original_authority.pin,"authority");
 checkPin(cap.original_H_and_status_stream_SDK.text,cap.original_H_and_status_stream_SDK.pin,"original H SDKs");
 checkPin(cap.exact_intent.text,cap.exact_intent.pin,"intent");
 checkPin(cap.execution_root_approval.text,cap.execution_root_approval.pin,"root prior exact execution decision");
 need(cap.original_authority.text===originalAuthority.text,"root original authority exact bytes");
 need(cap.original_H_and_status_stream_SDK.text===originalSDKs.text,"root original status and stream SDKs exact bytes");
 need(cap.execution_root_approval.text===rootApproval.text,"root prior execution decision exact bytes");
 need(cap.exact_intent.text===prepared.complete_files.exact_intent.text,"intent same as pre-execution reviewed complete code");
 need(equal(cap.original_authority.value,JSON.parse(originalAuthority.text)),"authority parsed body");
 need(equal(cap.original_H_and_status_stream_SDK.value,JSON.parse(originalSDKs.text)),"SDK parsed body");
 need(equal(cap.exact_intent.value,JSON.parse(cap.exact_intent.text)),"intent parsed body");
 need(equal(cap.execution_root_approval.value,JSON.parse(rootApproval.text)),"decision parsed body");
 need(equal(cap.execution_root_approval.value.request,cap.exact_intent.value.request)&&cap.execution_root_approval.value.request_canonical_sha256===cap.exact_intent.value.request_canonical_sha256,"exact approved request");
 const files=cap.whole_physical_files, seen=new Set(), infoSDKs=new Set();
 let nativeReadBytes=0, originalReadCalls=0;
 for(const row of cap.original_physical_read_SDK_journal){
  const raw=rawMCP(row.sdk),v=JSON.parse(raw);
  need(row.request.host==="ai395","actual configured host");
  if(row.kind==="read_multiple_files"){
   originalReadCalls++;
   need(v.encoding==="utf-8"&&v.truncated===false&&v.atomic_snapshot===false&&v.snapshot_scope==="independent_file","whole independent file response");
   need(equal(v.files.map(x=>x.path),row.request.paths),"original complete requested path order");
   for(const f of v.files){
    const saved=files[f.path];need(saved&&!seen.has(f.path),"one whole original body per path");
    for(const key of ["path","eof","sha256","size","text","version"])need(f[key]===saved[key],"original body exact "+key);
    need(f.eof===true&&pin(f.text).bytes===f.size&&pin(f.text).sha256===f.sha256,"original body complete bytes");
    seen.add(f.path);nativeReadBytes+=f.size;
   }
  }else if(row.kind==="file_info"){
   const name=v.path.split("/").pop();need(v.path===row.request.path&&!infoSDKs.has(name),"independent original info request");
   need(cap.independent_file_info_native_texts[name]===raw,"original info native text equals preserved outer SDK");
   infoSDKs.add(name);
  }else throw Error("unaccounted original physical API kind");
 }
 need(seen.size===6&&originalReadCalls===2&&infoSDKs.size===5&&nativeReadBytes===115082,"full original physical ledger");
 need(equal([...infoSDKs].sort(),Object.keys(cap.independent_file_info_native_texts).filter(k=>!["build.json","own-controller-report.json"].includes(k)).sort()),"explicit outer SDK coverage boundary");
 for(const [role,native] of Object.entries(cap.independent_file_info_native_texts)){
  const i=JSON.parse(native),exact=lossless(native);need(i.path.endsWith("/"+role),"info exact role");
  need(typeof exact.metadata.mtime_ns==="object"||typeof exact.metadata.mtime_ns==="number"||exact.metadata.mtime_ns===undefined,"lossless metadata retained");
  need(i.metadata.link_count===1&&i.mode===i.metadata.mode,"one link and exact mode");
  if(role!=="heptatorch"){
   const f=files[i.path];need(f&&i.version===f.version&&i.size===f.size&&i.sha256===f.sha256&&i.mode===384,"independent whole report identity");
  }
 }
 const actualSOURCE=roots.complete_physical_text_files;
 for(const [role,row] of Object.entries(rel.four_previously_collected_SOURCE_bodies)){
  const own=actualSOURCE.find(x=>x.path===row.path);need(own&&own.text===row.text&&own.sha256===row.sha256&&own.size===row.size&&own.version===row.version,"prior root SOURCE full body "+role);
 }
 checkPin(rel.verifier.text,rel.verifier,"read-only relational checker");
 checkPin(rel.pure_hash_helper.text,rel.pure_hash_helper,"agent supplied hash helper retained");
 const relational=eval("("+rel.verifier.text+")")({canonical:canon,pin},cap,rel.four_previously_collected_SOURCE_bodies);
 need(equal(relational,rel.execution.result),"root run of fully reviewed relational predicates agrees");
 const get=name=>Object.values(files).find(x=>x.path.endsWith("/"+name));
 need(get("own-cold-controller.py").text===prepared.complete_files.controller.text,"whole original reviewed cold controller");
 need(get("own-cold-config.json").text===prepared.complete_files.configuration.text,"whole original reviewed cold config");
 const b=JSON.parse(get("build.json").text),cfg=JSON.parse(get("own-cold-config.json").text),manifest=JSON.parse(rel.four_previously_collected_SOURCE_bodies["partition/manifest.json"].text);
 const core=b.units.filter(x=>x.name.startsWith("leaf_where1524_"));
 for(const key of ["functions","blocks","instructions"])need(core.reduce((n,u)=>n+u[key],0)===b[key],"complete core "+key+" totals");
 need(new Set(b.units.map(x=>x.name)).size===29&&new Set(manifest.units.map(x=>x.path)).size===29,"all unit names and physical paths unique");
 const link=b.processes[29];
 need(link.input_bytes===36+8*29+b.units.reduce((n,u)=>n+u.object_bytes,0),"full linker packet byte denominator");
 need(link.input_bytes<=b.limits.link_bytes,"original link input capacity");
 need(b.manifest_sha256===pin(rel.four_previously_collected_SOURCE_bodies["partition/manifest.json"].text).sha256,"whole exact manifest binding");
 for(const [path,p] of Object.entries(b.inputs)){
  if(path.endsWith("/stack-module-compiler"))need(p.sha256===b.compiler_sha256,"compiler report input");
  if(path.endsWith("/generator-session-linker"))need(p.sha256===b.linker_sha256,"linker report input");
  if(path.endsWith("/inspect_stack.py"))need(p.sha256===b.stack_inspector_sha256,"stack inspector report input");
 }
 need(cap.current_inflight_read===null&&cap.no_process_started_or_replayed_during_collection===true&&cap.ELF_full_H_body_transported===false&&cap.ELF_executed===false&&cap.Tensor_executed===false&&cap.Torch_executed===false,"honest read-only collection boundary");
 const elf=JSON.parse(cap.independent_file_info_native_texts.heptatorch);
 return {schema:"heptatorch.own1524-cold-root-complete-correspondence.v1",status:"PASS_ORIGINAL_BUILD_AND_COMPLETE_PHYSICAL_CORRESPONDENCE",job_id:cap.job_id,source_sha256:cfg.candidate.sha256,source_bytes:cfg.candidate.bytes,core_functions:1524,blocks:b.blocks,instructions:b.instructions,fresh_objects:29,original_tool_processes:30,original_stdout_bytes:895,original_stderr_bytes:0,original_whole_body_read_calls:originalReadCalls,complete_body_count:seen.size,complete_body_bytes:nativeReadBytes,independent_info_native_texts:7,complete_info_outer_SDKs:5,native_text_only_info_roles:["build.json","own-controller-report.json"],native_identity:{path:elf.path,bytes:elf.size,sha256:elf.sha256,version:elf.version,mode:elf.mode,link_count:elf.metadata.link_count},stack:b.stack,relational,root_recomputed:false,ELF_full_H_body_transported:false,result_executable_executed:false,runtime_qualified:false,full_pytorch_rewrite_complete:false,claim:"Original cold build and actual artifact identity closed. Whole ELF/object bytes were not transferred to root and the produced runtime was not executed."};
}
