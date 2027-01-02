function readMeanCore(C, carrierRaw) {
  const need=C.need, pin=x=>C.pin(typeof x==="string"?C.bytes(x):x);
  const same=(p,q)=>p.bytes===q.bytes&&p.sha256===q.sha256&&(!q.git_blob_sha||p.git_blob_sha===q.git_blob_sha);
  const check=(text,w,label)=>need(same(pin(text),w),"complete content "+label);
  const j=JSON.parse(carrierRaw);
  need(j.schema==="heptatorch.f32-rankn-mean.on5af9.source-core-complete-capsule.v1","exact carrier schema");
  need(j.ZIP_member_count===18&&j.expanded_bytes===7961489,"exact core population");
  const z=C.b64(j.data_base64);check(z,j.archive,"ZIP");
  need(same(pin(z),{bytes:1358637,sha256:"01d52f8b7fef170e8f0d7f4b62ba776bc828d4386427ba7ca6c0107e277acf34",git_blob_sha:"8e8ba1e4b3055f1475470503d554d5c4da3f2a9f"}),"frozen original ZIP");
  need(j.members.length===18&&new Set(j.members.map(x=>x.path)).size===18,"unique member inventory");
  const members={}, records=C.zip(z,{ZIP_members:18,expanded_bytes:7961489},(name,b,row)=>{
    const e=j.members.find(x=>x.path===name);need(e!==undefined,"declared member "+name);
    check(b,e.content,name);need((row.mode&65535)===(32768|e.mode),"regular file original mode "+name);
    members[name]=C.string(b);need(same(pin(members[name]),row.content),"lossless raw UTF8 "+name);
  });
  const J=n=>{need(typeof members[n]==="string","required original "+n);return JSON.parse(members[n]);};
  const F=J("result-v1/REPORT.json"),P=J("result-v1/package/PROFILE.json"),S=J("result-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json");
  const T=J("result-v1/COMPLETE_TWO_PARENT_RELATION.json"),R=J("result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json");
  const terminal=J("source-process-v1/TERMINAL.json"), request=J("source-process-v1/REQUEST.json"),manifest=J("CAPTURE_MANIFEST.json");
  need(F.status==="PASS_COMPLETE113_SOURCE_ONLY"&&terminal.status==="PASS"&&terminal.exit_code===0,"actual SOURCE terminal");
  need(terminal.wait_returned===true&&terminal.stdout_EOF===true&&terminal.stderr_EOF===true&&terminal.timed_out===false,"original complete terminal/EOF");
  need(terminal.child_total_cpu_seconds===2.760694&&terminal.child_total_cpu_seconds<=10&&terminal.wall_seconds<=15&&terminal.max_rss_kib<=262144,"actual original resource bounds");
  need(terminal.aggregate_cgroup_qualification===false,"preserve original cgroup qualification boundary");
  need(terminal.limits.CPU_seconds===10&&terminal.limits.alarm_seconds===15&&terminal.limits.outer_seconds===20&&terminal.limits.AS_bytes===268435456&&terminal.limits.nice===19,"exact source original limits");
  check(members["source-process-v1/stdout"],terminal.stdout,"stdout");check(members["source-process-v1/stderr"],terminal.stderr,"stderr");
  check(members["source-process-v1/REQUEST.json"],terminal.request,"terminal request");
  need(members["REQUEST_SOURCE.v1.json"]===members["source-process-v1/REQUEST.json"],"original source request copy");
  for(const k of ["native_tools_executed","HIA_VM_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(F[k]===false,"SOURCE scope "+k);
  need(F.source.functions===4740&&F.source.blocks===45915&&F.source.instructions===218197&&F.source.units_planned===64&&F.source.complete_core_bodies_matched===4740,"actual complete core census");
  need(F.source_imported_call_occurrences===28099,"actual imported calls");
  need(F.source.source_sha256==="4dcfd0d79523bca6759272e183e1549c72e8260e35f8f8714bbd5696e27b729a","actual runtime identity");
  check(members["result-v1/ENTRY.py"],F.ENTRY,"reported ENTRY");check(members["result-v1/package/PROFILE.json"],F.profile,"reported PROFILE");
  check(members["result-v1/COMPLETE_RUNTIME_UNIT_RELATION.json"],S.runtime_unit_relation,"runtime/unit relation");
  check(members["result-v1/COMPLETE_TWO_PARENT_RELATION.json"],S.complete_two_parent_relation,"two-parent relation");
  need(S.all113.length===113&&T.all113.length===113&&S.all64_unit_census.length===64,"full source record populations");
  need(new Set(S.all113.map(x=>x.path)).size===113&&new Set(T.all113.map(x=>x.path)).size===113,"unique113 source records");
  const amap=new Map(S.all113.map(x=>[x.path,x]));
  for(const row of T.all113){const other=amap.get(row.path);need(other&&same(row.candidate,other.after),"both-parent exact113 join "+row.path);if(row.unchanged)need(same(row.other_mean_parent,row.candidate),"second-parent unchanged "+row.path);}
  for(const row of S.all113)if(row.unchanged)need(same(row.before,row.after),"first-parent unchanged "+row.path);
  for(const [name,p] of Object.entries(P.files)){const row=amap.get(name);need(row&&same(row.after,p),"PROFILE source inventory "+name);}
  need(Object.keys(P.files).length===110,"original profile complete110 content list");
  check(S.profile.complete_after,S.profile.after,"complete new profile");check(S.profile.complete_before,S.profile.before,"complete old profile");
  need(S.profile.complete_after===members["result-v1/package/PROFILE.json"],"original profile full bytes");
  function edit(text,edits,reverse){const es=reverse?[...edits].reverse():edits;for(const e of es){const a=reverse?e.after:e.before,b=reverse?e.before:e.after;need(a.length>0&&text.split(a).length-1===(e.occurrences||1),"unique explicit edit");text=text.split(a).join(b);}return text;}
  need(edit(S.entry.complete_before,S.entry.edits,false)===S.entry.complete_after&&edit(S.entry.complete_after,S.entry.edits,true)===S.entry.complete_before,"ENTRY full forward/inverse");
  check(S.entry.complete_after,S.entry.after,"new ENTRY");check(S.entry.complete_before,S.entry.before,"old ENTRY");
  need(S.entry.complete_after===members["result-v1/ENTRY.py"],"original ENTRY full bytes");
  need(edit(S.client.completeTensorBefore,S.client.edits,false)===S.client.completeTensorAfter&&edit(S.client.completeTensorAfter,S.client.edits,true)===S.client.completeTensorBefore,"client full forward/inverse");
  const cm=J("result-v1/CLIENT16_MANIFEST.json");need(cm.schema==="heptatorch.client16.frozen-mean-candidate.v1"&&Object.keys(cm.files).length===16&&S.client.all16.length===16&&T.all16_clients_unchanged.length===16,"complete client16 populations");
  for(const row of S.client.all16){need(same(cm.files[row.path],row.after),"client manifest original16 "+row.path);if(row.unchanged)need(same(row.before,row.after),"client unchanged "+row.path);}
  for(const row of T.all16_clients_unchanged)need(row.unchanged===true&&same(cm.files[row.path],row.content),"second-parent client identity "+row.path);
  const f=T.changed_complete_function;check(f.before.text,f.before,"whole graph before");check(f.after.text,f.after,"whole graph after");
  need(edit(f.before.text,f.edits,false)===f.after.text&&edit(f.after.text,f.edits,true)===f.before.text,"whole graph function forward/inverse");
  need(T.graph_unit11_exact===true&&T.all4739_other_mean_bodies_unchanged===true&&T.all4740_ABI_order_and_body_comparisons.length===4740&&T.whole_runtime_forward_inverse_equal===true&&T.native_or_application_qualification_inherited===false,"second-parent original proof scope");
  for(const [name,u] of Object.entries(R.units)){check(u.complete_before,u.before,"complete unit before "+name);check(u.complete_after,u.after,"complete unit after "+name);need(same(amap.get(name).after,u.after),"complete source unit join "+name);}
  check(R.manifest.complete_before,R.manifest.before,"source manifest before");check(R.manifest.complete_after,R.manifest.after,"source manifest after");
  for(const x of R.changed_original_functions){check(x.complete_before,x.before,"old complete HIA "+x.name);check(x.complete_after,x.after,"new complete HIA "+x.name);}
  need(R.changed_original_functions.length===1&&R.added_functions.length===2&&R.all4738_original_ABIs_and_order.length===4738&&R.all4737_other_complete_bodies_unchanged===true&&R.whole_runtime_forward_inverse_equal===true&&R.old_native_qualification_inherited===false,"mean source proof population");
  const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
  for(const x of [P.original14_limits,S.original14_limits,R.original14_limits])need(Object.keys(x).length===14&&Object.entries(limits).every(([k,v])=>x[k]===v),"original14 unchanged");
  const totals={physical_definitions:0,physical_blocks:0,physical_instructions:0,imported_call_occurrences:0};
  need(new Set(S.all64_unit_census.map(x=>x.path)).size===64,"unique physical64 units");
  for(const u of S.all64_unit_census){need(u.declarations<=256&&u.blocks<=2560&&u.instructions<=8192&&u.source.bytes<=1048576,"physical unit original limits "+u.path);need(same(amap.get(u.path).after,u.source),"unit original bytes "+u.path);totals.physical_definitions+=u.definitions;totals.physical_blocks+=u.blocks;totals.physical_instructions+=u.instructions;totals.imported_call_occurrences+=u.source_imported_call_occurrences;}
  need(totals.imported_call_occurrences===28099,"independent total imported calls");
  need(manifest.all_observed_files.length===145&&manifest.native_or_reference_reexecuted===false,"capture observed scope");
  const selected=manifest.all_observed_files.filter(x=>x.raw_in_archive);need(selected.length===17,"capture selected17 originals");
  for(const r of selected){check(members[r.path],r.content,"capture original "+r.path);need(j.members.find(x=>x.path===r.path).mode===r.mode,"capture POSIX mode "+r.path);}
  return {schema:"heptatorch.mean-on5af9.core-capsule-independent-readback.v1",status:"PASS_COMPLETE18_RAW_BYTES_AND_SOURCE_RECORD_JOIN",carrier:pin(carrierRaw),archive:pin(z),ZIP_members:18,expanded_bytes:7961489,members:records,original_source_report:pin(members["result-v1/REPORT.json"]),original_terminal:pin(members["source-process-v1/TERMINAL.json"]),actual_core_counts:P.source_counts,physical64_totals:totals,original14_limits:limits,original_source_process:{CPU_seconds:terminal.child_total_cpu_seconds,wall_seconds:terminal.wall_seconds,max_rss_kib:terminal.max_rss_kib,exit_code:terminal.exit_code,stdout_EOF:terminal.stdout_EOF,stderr_EOF:terminal.stderr_EOF,aggregate_cgroup_qualification:terminal.aggregate_cgroup_qualification},complete_runtime_or_native_reexecuted:false,programs_from_archive_executed:false,source_or_native_qualification_inherited:false,scope:"read-only exact data custody; complete original SOURCE report preserved; no candidate native/MACHINE/application executed by this reader",unchanged_historical_UNKNOWN_records:true};
}
