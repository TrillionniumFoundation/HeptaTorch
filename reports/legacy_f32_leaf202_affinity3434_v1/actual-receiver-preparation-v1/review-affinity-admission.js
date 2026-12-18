function reviewAffinity3434Admission(input,identity){
 "use strict";
 const {decoded:D,sourceDecoded:S,contract:C,plan:P,originalSourceReview,parseJSON}=input,checks=[];
 const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);
 const eq=(a,b)=>canon(a)===canon(b),need=(v,m)=>{if(!v)throw Error("actual affinity source admission: "+m);checks.push(m);},J=p=>parseJSON(D[p]).value;
 const root="/home/runner/work/HeptaTorch/HeptaTorch",base=root+"/.toolchain/public32-fixed-base",ns=root+"/tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1",out="/home/runner/work/_temp/hia-legacy3434-affinity-native/admission";
 const fixed={};for(const[dir,table]of[[base,C.base_inputs],[root,C.repository_inputs],[ns,C.local_inputs]])for(const[path,pin]of Object.entries(table))fixed[dir+"/"+path]=pin;fixed[ns+"/contract.json"]=identity(input.contractRaw);
 need(Object.keys(fixed).length===256,"all256 complete original/current file inputs");
 function files(map,wanted,label){
  need(eq(Object.keys(map).sort(),Object.keys(wanted).sort()),"exact physical input set "+label);
  for(const[path,pin]of Object.entries(wanted)){const r=map[path];need(r.bytes===pin.bytes&&r.sha256===pin.sha256&&r.stat.st_size===pin.bytes&&r.stat.st_nlink===1&&(r.stat.st_mode&61440)===32768,"whole physical input "+label+":"+path);}
 }
 need(originalSourceReview.status==="PASS_ACTUAL_PYTHON3434_SOURCE_AND62_UNIT_PARTITION"&&eq(originalSourceReview.source,C.candidate),"complete original source review required");
 for(const[path,raw]of Object.entries(S)){if(Object.hasOwn(D,"admission/complete-source/"+path))need(D["admission/complete-source/"+path]===raw,"whole original source export and nested archive bytes "+path);else need(path==="candidate-custody.json","only standalone candidate custody is absent from original native inline roster");}
 const A=J("admission/result.json"),B=J("admission/baseline-first-fit-result.json"),Q=J("admission/affinity62/partition.json"),M=J("admission/affinity62/manifest.json"),I=J("admission/affinity-independent/build.json"),oldQ=parseJSON(S["packed62/partition.json"]).value;
 const fields=["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"],project=x=>Object.fromEntries(fields.map(k=>[k,x[k]]));
 need(B.status==="PASS_CURRENT3434_SOURCE_ADMISSION_ONLY"&&B.functions===3434&&B.units===62&&eq(B.source,C.candidate)&&B.original_Python_executed===true&&B.all_fixed_inputs_unchanged===true,"actual whole original first-fit source stage");
 need(A.status==="PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY"&&A.functions===3434&&A.units===62&&eq(A.source,C.candidate)&&A.original_Python_executed===true&&A.all_fixed_inputs_unchanged===true&&A.frozen_mapping_emitted_and_reparsed===true,"actual affinity source stage");
 for(const obj of[A,B]){for(const key of["compiler_executed","linker_executed","application_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(obj[key]===false,"source-only field "+key);need(obj.qualification==="HOLD","source public HOLD");files(obj.complete_fixed_inputs,fixed,"stage-"+obj.status);}
 need(eq(B.complete_source_proof.source,C.candidate)&&eq(B.complete_source_proof.actual_source_result,identity(S["result.json"]))&&eq(B.complete_source_proof.complete_partition.current.complete_original_source_check,project(oldQ)),"entire original proof and field projection");
 need(B.complete_source_binding.fixed_inputs_unchanged===true&&eq(B.complete_source_binding.source_result,identity(S["result.json"])),"original physical source binding");
 const F=A.complete_source_proof,V=A.complete_source_binding;
 need(eq(F.source,C.candidate)&&eq(F.actual_source_result,identity(S["result.json"]))&&eq(F.complete_original_first_fit_proof,B.complete_source_proof)&&eq(F.complete_partition.current.complete_original_source_check,project(Q)),"complete actual baseline then affinity proof");
 need(eq(F.complete_frozen_plan,C.repository_inputs[C.source_plan_path])&&eq(F.complete_affinity_partition_report,identity(D["admission/affinity62/partition.json"]))&&eq(F.complete_affinity_independent_report,identity(D["admission/affinity-independent/build.json"]))&&F.source_call_sites===38626&&F.predicted_external_source_call_sites===32057&&F.actual_ELF_relocations_received===false,"whole actual affinity reports and explicitly static call count");
 need(eq(A.complete_original_first_fit_result,identity(D["admission/baseline-first-fit-result.json"]))&&eq(V.complete_original_first_fit_result,identity(D["admission/baseline-first-fit-result.json"]))&&eq(V.complete_original_first_fit_binding,B.complete_source_binding)&&V.fixed_inputs_unchanged===true,"whole preserved baseline result and unchanged binding");
 need(eq(M,P.manifest)&&D["admission/affinity62/manifest.json"]===P.manifest_raw&&eq(identity(D["admission/affinity62/manifest.json"]),P.manifest_identity),"entire frozen affinity manifest and original prefix/profile");
 for(const r of[Q,I])need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.functions===3434&&r.complete_core_bodies_matched===3434&&r.units_planned===62&&r.global_exports===3445&&r.blocks===P.manifest.runtime.blocks&&r.instructions===P.manifest.runtime.instructions&&r.source_sha256===C.candidate.sha256&&r.manifest_sha256===P.manifest_identity.sha256&&eq(r.module_dependencies,P.module_dependencies),"all exact actual affinity source acceptance fields");
 need(Q.compiler_executed===false&&Q.runtime_executed===false&&Q.original_unit_pins_reproduced===false&&eq(Q.frozen_complete_plan,C.repository_inputs[C.source_plan_path])&&Q.all_frozen_unit_identities_and_ABIs_reparsed===true&&Q.complete_source_call_sites===38626&&Q.predicted_external_source_call_sites===32057&&Q.actual_ELF_relocation_rows_received===false,"complete actual partition and no native relocation inference");
 need(eq(I.limits,C.source_partition_limits)&&I.profile===C.partition_name&&I.all_inputs_unchanged===true&&eq(I.processes,[])&&eq(I.units,[])&&I.result_executable_executed===false&&I.torch_executed===false&&I.runtime_qualified===false,"original independent builder gates and source-only scope");
 need(eq(V.complete_affinity_independent_report,identity(D["admission/affinity-independent/build.json"]))&&eq(V.complete_affinity_partition.manifest,P.manifest_identity)&&eq(V.complete_affinity_partition.partition,identity(D["admission/affinity62/partition.json"])),"whole physical new partition binding");
 const wanted={};
 wanted[root+"/"+C.source_plan_path]=C.repository_inputs[C.source_plan_path];
 wanted[out+"/complete-source/composed.hepta"]=C.candidate;wanted[out+"/affinity62/runtime.hepta"]=C.candidate;
 wanted[out+"/affinity62/manifest.json"]=P.manifest_identity;wanted[out+"/affinity62/partition.json"]=identity(D["admission/affinity62/partition.json"]);
 for(const r of P.unit_roster)wanted[out+"/affinity62/"+r.path]=r.source;
 need(Object.keys(wanted).length===67,"whole new partition67 exact physical files");files(V.complete_affinity_partition.complete_files,wanted,"affinity67");
 const proofFiles={...fixed};
 proofFiles[out+"/baseline-first-fit-result.json"]=identity(D["admission/baseline-first-fit-result.json"]);
 proofFiles[out+"/affinity62/partition.json"]=identity(D["admission/affinity62/partition.json"]);
 proofFiles[out+"/affinity-independent/build.json"]=identity(D["admission/affinity-independent/build.json"]);
 need(Object.keys(proofFiles).length===259,"complete wrapper proof259 inputs");files(V.complete_source_proof_files,proofFiles,"wrapper259");
 need(B.supervised_processes.length===1&&A.supervised_processes.length===3&&eq(A.supervised_processes[0],B.supervised_processes[0]),"original source supervisor plus exactly two new source processes");
 const commands=[
 ["affinity-partition",["/usr/bin/python3.12","-I","-S","-B",root+"/"+C.partitioner_path,"--runtime",out+"/complete-source/composed.hepta","--rng",root+"/"+C.rng_path,"--owners",root+"/"+C.owners_path,"--name",C.partition_name,"--prefix",C.partition_prefix,"--output",out+"/affinity62"]],
 ["affinity-independent",["/usr/bin/python3.12","-I","-S","-B",root+"/"+C.affinity_builder_path,"--manifest",out+"/affinity62/manifest.json","--source-root",out+"/affinity62","--check-only","--output",out+"/affinity-independent"]]
 ];
 const children=[];
 for(let i=0;i<commands.length;i++){const[phase,argv]=commands[i],p=J("admission/processes/"+phase+"/runner.json"),stdout=D["admission/processes/"+phase+"/runner.stdout"],stderr=D["admission/processes/"+phase+"/runner.stderr"];
  need(eq(p,A.supervised_processes[i+1])&&eq(p.argv,argv)&&p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.timeout_seconds===1800&&p.timed_out!==true&&p.forced_cleanup===false&&eq(p.cleanup_errors,[])&&eq(p.running_descendants_after_cleanup,[])&&!("execution_error" in p),"complete original-supervised source child "+phase);
  need(eq(identity(stdout),{bytes:p.stdout_bytes,sha256:p.stdout_sha256})&&eq(identity(stderr),{bytes:p.stderr_bytes,sha256:p.stderr_sha256})&&stderr==="","whole new source stdout/stderr "+phase);children.push({phase,complete_receipt:p});
 }
 return{schema:"heptatorch.current3434_affinity.actual-source-admission-review.v1",status:"PASS_ACTUAL_PYTHON3434_ORIGINAL_AND_AFFINITY62_PARTITIONS",source:C.candidate,original_source_review:originalSourceReview,original_fixed_inputs:24,affinity_units:62,all_original_and_affinity_fields_match:true,complete_baseline_result:identity(D["admission/baseline-first-fit-result.json"]),complete_affinity_manifest:identity(D["admission/affinity62/manifest.json"]),complete_affinity_partition:identity(D["admission/affinity62/partition.json"]),complete_affinity_independent:identity(D["admission/affinity-independent/build.json"]),complete_new_source_children:children,checks,compiler_executed:false,linker_executed:false,application_executed:false,Torch_executed:false,actual_ELF_relocations_received:false,qualification:"HOLD"};
}