function createMain3908Original48ResourceReview(U,P,T,K,fixed){
"use strict";
const {need,same}=K,L=K.C.original_resource_limits;
const ORIGINAL=fixed.original_supervisor_source,RESOURCE=fixed.original_resource_source;
same(U.identity(ORIGINAL),K.C.basis_supervisor,"complete unchanged original process supervisor source");
same(U.identity(RESOURCE),K.C.basis_resource,"complete unchanged original resource source");
const before="                tree.track()\n                if time.monotonic() >= deadline:";
const after="                tree.track()\n                if not receipt.get('resource_violation'):\n                    resource_reason = RESOURCE_OBSERVER(tree)\n                    if resource_reason is not None:\n                        receipt['resource_violation'] = resource_reason\n                        stop()\n                        deadline = time.monotonic() + 10\n                if time.monotonic() >= deadline:";
need(ORIGINAL.split(before).length===2&&!ORIGINAL.includes(after),"one exact original resource observer insertion");
const DERIVED=ORIGINAL.replace(before,after);need(DERIVED.replace(after,before)===ORIGINAL,"entire original process source inverse");
const inverse={schema:"heptatorch.common2699.hosted-resource.whole-process-inverse.v1",original_sha256:U.identity(ORIGINAL).sha256,original_bytes:U.identity(ORIGINAL).bytes,derived_bytes:U.identity(DERIVED).bytes,derived_sha256:U.identity(DERIVED).sha256,complete_original_file_inverse:true,insertion:{before,after,occurrences:1},original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged:true};
const ROW=["disk_free_bytes","memory_available_bytes","group_logical_bytes","group_allocated_bytes","group_files"],MIN=["disk_free_bytes","memory_available_bytes"],PEAK=["group_logical_bytes","group_allocated_bytes","group_files","sampled_owned_RSS_bytes"];
function positiveFields(row,keys,label){T.keys(row,keys,label);for(const k of keys)need(T.integer(row[k])>=0n,"original nonnegative exact resource integer "+label+"/"+k);}
function violation(row,startup=false){
 positiveFields(row,ROW,"observation");
 if(T.integer(row.disk_free_bytes)<BigInt(L[startup?"startup_disk_bytes":"disk_reserve_bytes"]))return "HOSTED_DISK_RESERVE";
 if(T.integer(row.memory_available_bytes)<BigInt(L[startup?"startup_memory_bytes":"memory_reserve_bytes"]))return "HOSTED_MEMORY_RESERVE";
 if(T.integer(row.group_logical_bytes)>=BigInt(L.stop_before_group_bytes)||T.integer(row.group_allocated_bytes)>=BigInt(L.stop_before_group_bytes))return "HOSTED_GROUP_OUTPUT_BOUND";
 return null;
}
function sampleReport(v,start,sourceInverse,derivedRaw){
 K.status({schema:v.schema,status:"RESOURCE_DATA"},"heptatorch.common2699.hosted-original-group.resources.v1","RESOURCE_DATA");
 same(v.profile,L,"all unchanged original sampled resource limits");
 need(Number.isSafeInteger(v.sample_count)&&v.sample_count>0,"original sampler has at least one actual sample");
 same(start.profile,L,"whole original startup profile");T.keys(start,["profile","actual"],"complete original startup record");
 need(violation(start.actual,true)===null,"all original strict startup reserve limits");
 need(violation(v.initial,false)===null,"all original initial sampler reserve limits");
 same(v.final_resource_violation,violation(v.final,false),"complete independently recomputed final sampler violation");
 need(v.final_resource_violation===null&&v.actual_process_resource_violation===null,"no original final or actual-process sampled resource violation");
 positiveFields(v.minima,MIN,"recorded sampled minima");positiveFields(v.peaks,PEAK,"recorded sampled peaks");
 for(const k of MIN)need(T.integer(v.minima[k])<=T.integer(v.initial[k]),"sampled minima include the original initial observation");
 for(const k of PEAK.filter(k=>k!=="sampled_owned_RSS_bytes"))need(T.integer(v.peaks[k])>=T.integer(v.initial[k]),"sampled maxima include the original initial observation");
 need(T.integer(v.minima.disk_free_bytes)>=BigInt(L.disk_reserve_bytes)&&T.integer(v.minima.memory_available_bytes)>=BigInt(L.memory_reserve_bytes),"both complete sampled reserve minima");
 need(T.integer(v.peaks.group_logical_bytes)<BigInt(L.stop_before_group_bytes)&&T.integer(v.peaks.group_allocated_bytes)<BigInt(L.stop_before_group_bytes),"both complete sampled output peaks strictly below original bound");
 same(v.complete_original_process_inverse,inverse,"every field of the original process source inverse");same(sourceInverse,inverse,"separately received whole original process inverse");
 need(derivedRaw===DERIVED,"complete original resource-derived process source bytes");
 need(v.numerical_qualification_granted===false,"resource sampler cannot grant mathematical qualification");
 return {original_profile:L,complete_startup:start,complete_initial:v.initial,complete_final:v.final,complete_minima:v.minima,complete_peaks:v.peaks,sample_count:v.sample_count,complete_original_process_inverse:inverse,individual_sample_rows_originally_saved:false,unsampled_host_usage_inferred:false,host_resource_sampling_reexecuted:false};
}
function review(side,profile,v,native,images,documents){
 need(["a","b"].includes(side)&&["f32step16","f64step16","original16"].includes(profile),"one fixed resource scope");
 const old=profile==="original16",prefix=K.A+(old?"/original-adam16/":"/")+side+(old?"":"/"+profile)+"/observed",out=K.roots().gate+"/"+prefix;
 function doc(suffix,binary=false){
  const path=prefix+"/"+suffix,d=documents[path];need(d&&d.identity,"complete separately received resource document "+path);same(d.identity,K.local(path),"whole immutable original resource member "+path);
  if(binary){need(d.bytes instanceof Uint8Array,"complete original arbitrary resource bytes");same(U.identity(d.bytes),d.identity,"complete original resource byte identity");return d.bytes;}
  need(typeof d.raw==="string","complete original resource JSON/source text");same(U.identity(d.raw),d.identity,"complete original resource text identity");return d;
 }
 K.status(v,old?"heptatorch.adam-default-step3695.public16-native-resource.v1":"heptatorch.step3884.float-step32-native-resource.v1","PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY");
 if(!old)need(v.side===side&&v.profile===profile,"complete original resource side/profile");
 const want=old?{cases:16,cycles:128,snapshots:3104,frames:12512}:{cases:K.C.profiles[profile].case_count,cycles:K.C.profiles[profile].cycle_count,snapshots:K.C.profiles[profile].snapshot_count,frames:K.C.profiles[profile].frame_count};
 for(const [k,x]of Object.entries(want))need(v[k]===x&&native[k]===x,"all original resource/native populations "+k);
 same(v.source,K.C.source,"whole resource current source");same(v.native,images[side].identity,"same actual admitted cold image");same(v.native_report,K.local(prefix+"/native/report.json"),"whole original native aggregate identity");
 same(v.resource_report,K.local(prefix+"/control/resource-report.json"),"whole separately received sampler report");
 const start=doc("resource-start.json").value,samples=doc("control/resource-report.json").value,inv=doc("control/complete-process-inverse.json").value,derived=doc("control/complete-process-derived.py").raw;
 const summary=sampleReport(samples,start,inv,derived);
 const runner=doc("control/runner.json").value,terminal=doc("control/terminal.json").value,request=doc("request.json").value;
 same(v.process,runner,"whole actual resource process equals original runner");same(terminal,runner,"whole independently saved terminal equals original runner");
 same(doc("control/terminal.json").identity,doc("control/runner.json").identity,"whole original runner/terminal file bytes equal");
 const python=K.py(runner.argv),here=K.roots().producer+"/"+K.C.namespace;
 const argv=old?[python,"-I","-S","-B",K.roots().output+"/original-adam16/"+side+"/source/native/native.py","--build-output",K.roots().gate,"--cases",K.roots().output+"/original-adam16/"+side+"/source/native/cases.json","--cases-sha256",fixed.original16_contract.fixed_case_source.sha256,"--output",out+"/native"]:[python,"-I","-S","-B",here+"/run_native.py","--profile",profile,"--side",side,"--binding",K.roots().output+"/image-admission/report.json","--binding-sha256",K.local(K.A+"/image-admission/report.json").sha256,"--output",out+"/native"];
 same(request,{argv,timeout_seconds:1200,cwd:out+"/sampler-repository"},"entire original nested observer request");
 const streams={stdout:U.identity(doc("control/runner.stdout",true)),stderr:U.identity(doc("control/runner.stderr",true))};
 const terminalSummary=K.supervised(runner,argv,1200,streams);
 for(const key of ["timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!K.truth(runner[key]),"all original nested process/resource refusals "+key);
 need(doc("sampler-repository/tests/current_runtime_process.py").raw===ORIGINAL&&doc("sampler-repository/tools/ci/common2699_original_groups_v1/resource.py").raw===RESOURCE,"both entire relocated original sampler sources");
 K.flags(v,{original_resource_limits_unchanged:true,whole_original_supervisor_preserved:true,only_public_protocol_used:true,process_memory_accessed:false,HIA_native_executed:true,independent_reference_join:false,whole_PyTorch_rewrite_complete:false});
 need(v.sample_count===samples.sample_count,"same original complete sampled count");
 if(!old){same(v.contract,fixed.app_contract_identity,"whole resource application contract");K.flags(v,{all_inputs_unchanged:true,Torch_executed:false});need(v.actual_observer_status===K.C.profiles[profile].native_success_status&&v.actual_native_case_processes===16&&v.native_case_processes_actual===16,"all original step16 observer cases");same(v.actual_failed_cases,[],"no failed original native case");}
 else same(v.native_manifest,K.local(K.A+"/original-adam16/"+side+"/source/native/native-source-manifest.json"),"whole original16 staged native manifest");
 return {status:"PASS_COMPLETE_ORIGINAL_RESOURCE_SAMPLER_AND_OWNER_REPORTS_ONLY",side,profile,whole_wrapper:K.local(prefix+"/report.json"),whole_sampler:K.local(prefix+"/control/resource-report.json"),complete_population:want,complete_input_census:K.inputMap(v.inputs,"pins"),complete_original_terminal:terminalSummary,complete_sampled_resource_review:summary,complete_streams:streams,all_original_resource_bytes_received:true,all_original_refusal_predicates_preserved:true,actual_processes_reexecuted_here:false,application_numeric_qualification:false,global_qualification:"HOLD"};
}
return Object.freeze({review,sampleReport,violation,expectedInverse:()=>inverse,expectedDerivedSource:()=>DERIVED});
}
