function reviewActualNative3434(input,identity){
 const {decoded:D,contract:C,contractRaw,workflowRaw,plan:P,sourceReview}=input,checks=[];
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const eq=(x,y)=>JSON.stringify(norm(x))===JSON.stringify(norm(y)),need=(v,k)=>{if(!v)throw Error(k);checks.push(k);},J=p=>input.parseJSON(D[p]).value,pin=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const R=J("run.json"),N=J("cold/result.json"),A=J("admission/result.json"),B={a:J("cold/a/native/build.json"),b:J("cold/b/native/build.json")};
 need(Object.keys(D).length===61,"all61 whole proof members including original baseline and affinity source receipts");
 need(R.status==="PASS_COMPLETE_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"&&R.failed_phases.length===0&&R.earlier_failure_conclusions_changed===false,"all stages passed and prior failures retained");
 need(eq(R.source,C.candidate)&&R.context.GITHUB_SHA==="7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"&&R.context.GITHUB_RUN_ID==="50366347646"&&R.context.GITHUB_RUN_ATTEMPT==="1"&&R.context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&R.context.GITHUB_REF==="refs/heads/hia/continuation-20261215","official exact run context");
 need(eq(R.complete_workflow.identity,identity(workflowRaw)),"whole actual published workflow");
 for(const obj of [R,N])need(obj.qualification==="HOLD"&&obj.runtime_qualified===false&&obj.application_executed===false&&obj.Torch_executed===false&&obj.full_pytorch_rewrite_complete===false,"build only qualification");
 need(sourceReview.status==="PASS_ACTUAL_PYTHON3434_ORIGINAL_AND_AFFINITY62_PARTITIONS"&&eq(sourceReview.source,C.candidate)&&sourceReview.original_source_review.status==="PASS_ACTUAL_PYTHON3434_SOURCE_AND62_UNIT_PARTITION"&&sourceReview.original_fixed_inputs===24&&sourceReview.affinity_units===62&&sourceReview.all_original_and_affinity_fields_match===true,"all original and affinity nested source predicates independently reviewed");
 const root="/home/runner/work/HeptaTorch/HeptaTorch",base=root+"/.toolchain/public32-fixed-base",local=root+"/tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1",fixed={};
 for(const [dir,map] of [[base,C.base_inputs],[root,C.repository_inputs],[local,C.local_inputs]])for(const [p,v] of Object.entries(map)){if(Object.hasOwn(fixed,dir+"/"+p))throw Error("duplicate fixed input");fixed[dir+"/"+p]=v;}
 fixed[local+"/contract.json"]=identity(contractRaw);
 need(Object.keys(fixed).length===256&&Object.keys(C.base_inputs).length===215&&Object.keys(C.repository_inputs).length===29&&Object.keys(C.local_inputs).length===11,"all256 original fixed inputs");
 const checkFixed=m=>eq(Object.keys(m).sort(),Object.keys(fixed).sort())&&Object.entries(fixed).every(([p,x])=>pin(m[p],x)&&m[p].stat.st_size===x.bytes&&(m[p].stat.st_mode&61440)===32768&&m[p].stat.st_nlink===1);
 const phases=["source","toolchain","linker32","linker16","cold","custody"];
 need(eq(R.phases.map(x=>x.phase),phases),"original six phase order");
 const outer=[];
 for(const row of R.phases){
  const p=J("processes/"+row.phase+"/runner.json"),out=D["processes/"+row.phase+"/runner.stdout"],err=D["processes/"+row.phase+"/runner.stderr"];
  need(row.status==="PASS"&&row.all_fixed_inputs_unchanged&&row.timeout_seconds===1800&&row.cwd===base&&eq(row.controller_environment_from_fixed_supervisor,{PATH:"/bin:/usr/bin",LANG:"C.UTF-8",LC_ALL:"C.UTF-8"})&&checkFixed(row.complete_fixed_inputs),"all256 complete phase input and environment pins "+row.phase);
  need(eq(row.process_receipt,p)&&eq(row.argv,p.argv)&&p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.timeout_seconds===1800&&p.timed_out!==true&&!("execution_error" in p)&&!p.forced_cleanup&&p.cleanup_errors.length===0&&p.running_descendants_after_cleanup.length===0,"complete outer receipt "+row.phase);
  need(pin(identity(out),{bytes:p.stdout_bytes,sha256:p.stdout_sha256})&&pin(identity(err),{bytes:p.stderr_bytes,sha256:p.stderr_sha256})&&err==="","whole outer streams "+row.phase);
  need(eq(row.complete_producer_report,identity(D[row.report_path]))&&J(row.report_path).status===row.producer_status,"complete phase result "+row.phase);
  outer.push({phase:row.phase,report:row.complete_producer_report,receipt:p});
 }

 need(checkFixed(N.complete_fixed_inputs)&&N.status==="PASS_EXACT_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"&&N.functions===3434&&N.units_per_cold===62&&N.independently_produced_objects===124&&N.application_compiler_linker_children===126&&N.native_tools_executed&&N.all_fixed_inputs_unchanged,"complete doublecold counts and inputs");
 need(A.status==="PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY"&&A.functions===3434&&A.units===62&&eq(A.source,C.candidate)&&A.original_Python_executed&&A.all_fixed_inputs_unchanged,"actual nested source admission");
 need(eq(A.complete_source_binding.complete_original_first_fit_binding.source_result,identity(D["admission/complete-source/result.json"]))&&A.complete_source_binding.fixed_inputs_unchanged&&eq(A.complete_source_proof.actual_source_result,identity(D["admission/complete-source/result.json"]))&&eq(N.complete_source_phase.report,identity(D["admission/result.json"]))&&eq(N.complete_source_phase.binding,A.complete_source_binding),"whole original baseline plus affinity nested source report binding");
 const source=J("admission/affinity62/partition.json"),fields=["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"],children=[],objects=[];
 for(const side of ["a","b"]){
  const b=B[side],out="/home/runner/work/_temp/hia-legacy3434-affinity-native/cold/"+side+"/native",part=J("cold/"+side+"/source/partition.json");
  need(b.status==="PASS_NATIVE_BUILD_ONLY"&&b.all_inputs_unchanged&&!b.objects_reused&&!b.historical_runtime_executed&&!b.result_executable_executed&&!b.runtime_qualified&&!b.torch_executed,"exact finite native side "+side);
  need(eq(b.limits,C.limits)&&b.compiler_sha256===C.compiler.sha256&&b.linker_sha256===C.linker.sha256&&b.profile===C.partition_name&&b.manifest_sha256===P.manifest_identity.sha256,"actual native tools and original limits "+side);
  need(fields.every(k=>eq(b[k],source[k])&&eq(part[k],source[k])),"all source admission fields "+side);
  need(eq(N.original_build_reports[side],identity(D["cold/"+side+"/native/build.json"]))&&eq(N.complete_partition_files[side].partition,identity(D["cold/"+side+"/source/partition.json"]))&&eq(N.complete_partition_files[side].manifest,P.manifest_identity),"whole build and partition bindings "+side);
  need(b.units.length===62&&b.processes.length===63&&b.link_exit===0&&b.units.reduce((n,x)=>n+x.functions,0)===3462,"all62 units and63 native children "+side);
  for(let i=0;i<63;i++){
   const p=b.processes[i],link=i===62,u=link?null:b.units[i],planned=link?null:P.unit_roster[i],tool=link?C.linker:C.compiler;
   need(p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.timed_out!==true&&!("execution_error" in p)&&p.stderr_bytes===0&&p.stderr_sha256===identity("").sha256&&p.timeout_seconds===120&&eq(p.environment,{PATH:""})&&p.cwd===out&&eq(p.argv,[out+"/toolchain/"+(link?"stack-linker-session":"stack-module-compiler")])&&eq(p.tool_identity,tool),"whole native process "+side+"/"+i);
   if(link)need(p.name==="link"&&p.input_bytes<=C.limits.link_bytes&&p.stdout_bytes===b.native_bytes&&p.stdout_sha256===b.native_sha256&&b.native_bytes<=C.limits.image_bytes,"link request and native image limits "+side);
   else {
    need(u.name===planned.name&&p.name===planned.name&&u.source_sha256===planned.source.sha256&&p.input_bytes===planned.source.bytes&&p.input_sha256===planned.source.sha256&&u.functions===planned.functions&&u.blocks===planned.blocks&&u.instructions===planned.instructions,"exact planned compiler unit "+side+"/"+i);
    need(u.compiler_exit===0&&u.compiler_stderr_bytes===0&&u.object_bytes===p.stdout_bytes&&u.object_sha256===p.stdout_sha256&&u.object_bytes<=C.limits.object_bytes&&p.input_bytes<=C.limits.source_bytes&&u.functions<=C.limits.functions&&u.blocks<=C.limits.blocks&&u.instructions<=C.limits.instructions,"all original native unit limits "+side+"/"+i);
    const f=N.physical_build_files[side].objects[u.name];
    need(f.bytes===u.object_bytes&&f.sha256===u.object_sha256&&f.stat.st_size===u.object_bytes&&(f.stat.st_mode&61440)===32768,"whole recorded object identity "+side+"/"+i);
    objects.push({side,name:u.name,source:planned.source,object:{bytes:u.object_bytes,sha256:u.object_sha256}});
   }
   children.push({side,...p});
  }
  const q=J("cold/"+side+"/native/complete-native-argument-derivation.json");
  need(eq(q,b.actual_process_recording_derivation)&&eq(q.current,C.recorded_builder)&&q.complete_original_source_inverse&&q.complete_position_inverse&&q.all_original_native_acceptance_predicates_preserved&&q.actual_argument_variables_are_passed_directly,"whole original native checker derivation "+side);
  need(b.stack.maximum_path_bytes<=C.limits.stack_path_bytes&&b.stack.required_stack_bytes<=C.limits.stack_bytes&&b.stack.required_stack_bytes===b.stack.maximum_path_bytes+b.stack.reserved_helper_and_startup_bytes&&b.stack.reserved_helper_and_startup_bytes===C.limits.stack_reserve_bytes,"original exact native stack limits "+side);
 }

 for(const k of ["units","source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","limits","native_sha256","native_bytes","stack","linker_image16_derivation"])need(eq(B.a[k],B.b[k]),"entire deterministic cold field "+k);
 need(eq(N.native,{bytes:B.a.native_bytes,sha256:B.a.native_sha256})&&eq(N.stack,B.a.stack),"whole exact image and stack summary");
 const wanted={"heptatorch":N.native,"runtime.hepta":C.candidate,"manifest.json":P.manifest_identity,"link.request.bin":{bytes:B.a.processes.at(-1).input_bytes,sha256:B.a.processes.at(-1).input_sha256}};
 for(let i=0;i<62;i++){const p=P.unit_roster[i],u=B.a.units[i];wanted[p.name+".hepta"]=p.source;wanted[p.name+".o"]={bytes:u.object_bytes,sha256:u.object_sha256};}
 need(N.complete_compared_files.length===128&&eq(N.complete_compared_files.map(x=>x.path).sort(),Object.keys(wanted).sort()),"exact128 compared complete files");
 for(const x of N.complete_compared_files)need(x.distinct_inodes===true&&eq(x.identity,wanted[x.path]),"whole cold file identity "+x.path);
 for(const name of ["executable",...P.unit_roster.map(x=>x.name)]){
  const a=name==="executable"?N.physical_build_files.a.executable:N.physical_build_files.a.objects[name],b=name==="executable"?N.physical_build_files.b.executable:N.physical_build_files.b.objects[name];
  need(a.bytes===b.bytes&&a.sha256===b.sha256&&(!eq(a.stat.st_dev,b.stat.st_dev)||!eq(a.stat.st_ino,b.stat.st_ino)),"distinct physical output "+name);
 }
 return {schema:"heptatorch.current3434_affinity.actual-native.root-complete-review.v1",status:"PASS_ACTUAL_EXACT3434_DOUBLE_COLD_BUILD_RECEIPTS",source:C.candidate,actual_run:R.context,checks,full_proof_members:Object.entries(D).map(([path,raw])=>({path,...identity(raw)})),whole_nested_source_review:identity(JSON.stringify(sourceReview,null,2)+"\n"),complete_outer_processes:outer,complete_native_children:children,all_objects:objects,complete_compared_files:N.complete_compared_files,native:N.native,stack:N.stack,original_limits:C.limits,functions:3434,units_per_cold:62,native_definitions:3462,objects:124,compiler_linker_children:126,received_complete_report_bytes:Object.values(D).reduce((n,x)=>n+identity(x).bytes,0),binary_artifact_ZIP_downloaded:false,target_application_executed:false,Torch_executed:false,qualification:"HOLD",full_pytorch_rewrite_complete:false};
}