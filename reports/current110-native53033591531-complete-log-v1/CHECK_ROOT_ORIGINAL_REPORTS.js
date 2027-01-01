function reviewOriginalNative(records,machine,objects){
 const need=(v,m)=>{if(!v)throw Error(m)},parse=name=>JSON.parse(records.files.find(x=>x.name===name).decoded_text);
 const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
 const equal=(a,b)=>Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>a[k]===b[k]);
 const stages=[];
 for(const [stage,nice]of [["source",0],["toolchain",19],["native",0],["machine",19]]){
  const r=parse(stage+"/REPORT.json"),l=r.limits,p=r.process;
  need(r.head==="5df7a9d5a09760d514a36df74ff45b8c2cd06876"&&r.status.startsWith("PASS_"),"original stage/head");
  need(p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.child_reaped&&p.all_child_processes_terminated&&p.stderr.bytes===0,"stage process completion");
  need(l.aggregate_memory_max_bytes===4294967296&&l.runtime_max_seconds===600&&l.nice===nice,"original resource observations");
  need(l.properties.MemoryMax==="4294967296"&&l.properties.KillMode==="control-group"&&l.properties.RuntimeMaxUSec==="10min"&&l.properties.Nice===String(nice),"systemd observed properties");
  need(l.cgroup_membership==="0::"+l.cgroup+"\n"&&l.cgroup.includes(l.service)&&l.properties.ControlGroup===l.cgroup,"cgroup identity");
  need(l.service_CPU_quota===null&&l.ancestor_CPU_limits.every(x=>x.quota==="max"),"no new CPU quota");
  for(const raw of [l.memory_events_before,r.memory_events_after]){const v=Object.fromEntries(raw.trim().split("\n").map(x=>x.split(" ")));need(["max","oom","oom_kill","oom_group_kill"].every(k=>v[k]==="0"),"memory events")}
  for(const stream of ["stdout","stderr"]){const f=records.files.find(x=>x.name===stage+"/child."+stream);need(f.pin.bytes===p[stream].bytes&&f.pin.sha256===p[stream].sha256,"whole original stream binding")}
  stages.push({stage,status:r.status,elapsed_seconds:p.elapsed_seconds,cgroup:l.cgroup,nice,memory_max_bytes:4294967296,wall_seconds:600,all_streams_complete:true});
 }
 const build=parse("native/result/cold/build.json"),supervisor=parse("native/result/REPORT.json"),mr=parse("machine/result/REPORT.json"),tc=parse("toolchain/build/build.json");
 need(equal(build.limits,limits)&&equal(machine.original_limits,limits)&&equal(mr.original_limits,limits),"all14 original limits");
 need(build.units.length===64&&build.processes.length===65&&machine.units.length===64&&machine.original_processes.length===65,"64/65 populations");
 need(!build.objects_reused&&build.status==="PASS_NATIVE_BUILD_ONLY"&&build.link_exit===0,"fresh original65 build");
 need(tc.actual_native_processes===4&&tc.processes.length===4,"toolchain four original children");
 for(const p of tc.processes)need(p.started&&p.exit_code===0&&!p.timed_out&&p.stdout_EOF&&p.stderr_EOF&&p.stderr.bytes===0,"toolchain original process");
 for(const p of build.processes)need(p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.stderr_bytes===0,"all65 original process");
 for(const k of ["all110_source_pins_verified","all14_limits_unchanged","all28_clients_bound","all64_original_source_checks","all65_children_completed","all65_products_fully_read","all70_builder_inputs_exactly_bound","all_canonical_input_versions_unchanged"])need(supervisor[k]===true,"supervisor "+k);
 for(const k of ["all110_files_fully_read","all14_limits_unchanged","all64_call_matrices_recomputed","all64_machine_frames_decoded","all65_products_fully_read","original65_process_records_fully_verified","whole_stack_longest_path_recomputed"])need(mr[k]===true,"machine "+k);
 for(let i=0;i<64;i++){const a=objects.objects[i],b=machine.units[i],u=build.units[i];need(a.name===b.name&&a.name===u.name&&a.bytes===b.object.bytes&&a.sha256===b.object.sha256&&a.sha256===u.object_sha256,"all64 independent recovered body "+i)}
 need(machine.complete_link_payload.bytes===objects.request_pin.bytes&&machine.complete_link_payload.sha256===objects.request_pin.sha256,"independent complete original request");
 need(build.native_sha256==="fd2290954eef229597dab3bcc5bd08771ba84d2ac7d26feed7544d6cea8182b1"&&build.native_bytes===16719872&&mr.native.sha256===build.native_sha256,"original image report identity");
 need(machine.complete_stack.maximum_path_bytes===468752&&machine.complete_stack.required_stack_bytes===472848&&machine.complete_stack.reserved_helper_and_startup_bytes===4096,"whole original stack");
 need(mr.numerical_qualification===null&&mr.full_SOURCE_admission===null&&!mr.runtime_qualified&&!mr.native_execution,"preserved qualification scope");
 return{schema:"heptatorch.original-native-ci-root-review.v1",status:"PASS_COMPLETE44_REPORTS_AND_CROSS_ORIGIN64_OBJECT_BINDING",run_id:53033591531,job_id:164215772593,head:"5df7a9d5a09760d514a36df74ff45b8c2cd06876",stages,original_toolchain_children:4,fresh_original_build_children:65,machine_units:64,all64_objects_equal_separately_recovered_old_request:true,image_report:{bytes:build.native_bytes,sha256:build.native_sha256,headroom_bytes:57344},stack:build.stack,all14_limits_unchanged:true,complete_machine_proof_bytes:4053680,raw_image_body_not_inferred_from_reports:true,full_SOURCE_admission:null,numerical_qualification:null,runtime_qualified:false,full_pytorch_rewrite_complete:false};
}