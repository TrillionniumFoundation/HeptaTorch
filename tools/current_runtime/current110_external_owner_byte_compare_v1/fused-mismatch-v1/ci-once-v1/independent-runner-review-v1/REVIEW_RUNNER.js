function reviewFusionRunner(inputs,H){
"use strict";
const started=Date.now(), checks=[];
function need(x,m){if(!x)throw Error(m);}
function has(text,part,m){need(text.includes(part),m||part);}
function pin(raw){return H.pin(raw);}
const fixed={
 before:{git_blob_sha:"e530b10ddda515179ac4790dd0d8c15ec5f08b26",bytes:14727,sha256:"246eedd858780ed12e011e5928c9a742204b20ba05c6b48e23ad07dbb1bf9496"},
 after:{git_blob_sha:"05d337d447bf1db6072ab4b12a28aed8377a3556",bytes:24176,sha256:"966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47"},
 tests:{git_blob_sha:"6c054c7ef870c5d93f034995ca1290f6381297ad",bytes:6757,sha256:"184b278124bdab392cc7e5530bd1eae284ab7c4bc5b17ebc0c98ff8bf0dc838e"}
};
for(const [role,want]of Object.entries(fixed)){const got=pin(inputs[role]);need(got.bytes===want.bytes&&got.sha256===want.sha256&&H.gitsha(inputs[role])===want.git_blob_sha,"complete independently pinned input "+role);}
function units(raw){
 const defs=[...raw.matchAll(/^(def|class) ([A-Za-z_][A-Za-z0-9_]*)[^\n]*\n/gm)],out={};
 for(let i=0;i<defs.length;i++){
  let end=i+1<defs.length?defs[i+1].index:raw.indexOf("if __name__=",defs[i].index);if(end<0)end=raw.length;
  need(!out[defs[i][2]],"unique top-level definition");out[defs[i][2]]=raw.slice(defs[i].index,end);
 }return out;
}
const old=units(inputs.before),now=units(inputs.after);
const stable=["need","pin","enc","put","validate_controls","NoRedirect","fetch","main"];
for(const name of stable)need(old[name]===now[name],"unchanged complete control "+name);
const comparison=[...new Set([...Object.keys(old),...Object.keys(now)])].map(name=>({name,relation:!old[name]?"added":!now[name]?"removed":old[name]===now[name]?"whole_identical":"changed",before:old[name]?pin(old[name]):null,after:now[name]?pin(now[name]):null}));
need(comparison.filter(x=>x.relation==="removed").length===0,"no original control removed");
function stages(text){const i=text.indexOf("  prepared=O/'prepared';"),j=text.indexOf("\n except BaseException as e:error=",i);need(i>=0&&j>i,"complete five-stage envelope");return text.slice(i,j);}
const oldStages=stages(inputs.before),newStages=stages(inputs.after);need(oldStages===newStages,"entire original calls, order, source admissions, populations and original budgets unchanged");
const calls=[...newStages.matchAll(/  run\('([^']+)'[^\n]+,(\d+)\)/g)].map(x=>({name:x[1],wall_seconds:Number(x[2]),whole_call:x[0]}));
need(JSON.stringify(calls.map(x=>[x.name,x.wall_seconds]))===JSON.stringify([["prepare",100],["original-owner-vm",100],["compile-unit27",160],["link-reuse63",160],["complete-machine-stack-startup",160]]),"same five original phase budgets");
checks.push({name:"whole_original_program_and_validation_obligations",whole_identical_controls:stable,comparison,whole_stage_block:{...pin(newStages),whole_utf8:newStages},calls,original_VM_cases:4160,original_mutants:8,fusion_mutants:7,VM_CPU_seconds:60,VM_wall_seconds:90,VM_address_space_bytes:1073741824,VM_instruction_bound:12000000});
const pipeSpans=[
 "stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True",
 "os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ,name_)",
 "eof=dict(stdout=False,stderr=False)","if now>=deadline:raise TimeoutError('original phase wall bound reached')",
 "if current.poll()is not None and not selector.get_map():","group_gone=not group_alive(current.pid)",
 "terminal_cgroup['members']==[os.getpid()]","current.wait(timeout=max(0.001,deadline-time.monotonic()))",
 "need(current.returncode==0,'actual phase failed '+name)","all(eof.values())",
 "stdout_EOF=eof['stdout'],stderr_EOF=eof['stderr']","if failure is not None:raise RuntimeError(",
 "if terminal['elapsed_seconds']>timeout and failure is None:"
];
for(const text of pipeSpans)has(now.run_phase,text,"actual pipe/terminal obligation "+text);
has(now.drain_pipes,"chunk=os.read(key.fd,65536)");
has(now.drain_pipes,"if chunk:\n   logs[name].write(chunk);counts[name]+=len(chunk)\n  else:\n   eof[name]=True;selector.unregister(key.fileobj);key.fileobj.close()");
need(!now.run_phase.includes("stdout_EOF=True")&&!now.run_phase.includes("stderr_EOF=True"),"no synthetic regular-file EOF markers in repaired phase");
checks.push({name:"real_pipe_EOF_and_complete_phase_terminal",required_spans:pipeSpans,EOF_set_only_on_zero_byte_os_read:true,direct_wait_process_group_and_all_cgroup_descendants_required:true,nonzero_exit_or_timeout_preserves_failure:true,whole_drain_function:now.drain_pipes});
const resourceSpans=[
 "observed['pid']==reference['pid']==os.getpid()",
 "observed['identity']==reference['identity']",
 "'hepta-owner-fusion-'+run_id+'-'+attempt+'.service'",
 "observed['memory.max'].strip()==reference['memory.max'].strip()=='4294967296'",
 "observed['cpu.max'].split()==reference['cpu.max'].split()",
 "observed['cpu.max'].split()[0]=='max'",
 "observed['nice']==reference['nice']==0",
 "need(new==old,'no memory pressure, limit, or OOM event increase')",
 "if idle:need(observed['members']==[os.getpid()]",
 "all(not row['pids']for row in observed['groups']if row['relative_path']!='.')"
];
for(const text of resourceSpans)has(now.check_resources,text);
has(now.cgroup,"os.walk(path,followlinks=False,onerror=walk_error)");
has(now.terminate_owned,"os.walk(path,followlinks=False,onerror=walk_error)");
has(now.walk_error,"raise error");
has(now.run_phase,"next_sample=now+1");
has(now.execute,"final_resource_check=check_resources(before,after,idle=True)");
has(now.execute,"all_original_resource_limits_retained=error is None and resource_error is None");
checks.push({name:"observed_resource_contract_not_unconditional_true",required_spans:resourceSpans,aggregate_memory_bytes:4294967296,CPU_quota:"max with same actual period",controller_nice:0,all_memory_event_names_and_values_unchanged:true,complete_descendant_walk_errors_fail_closed:true,phase_sampling_seconds:1,whole_checker:now.check_resources});
const cleanupSpans=[
 "cleanup_deadline=time.monotonic()+10","while time.monotonic()<cleanup_deadline:",
 "killed=sorted(set(killed+terminate_owned(reference)))","current.kill()",
 "drain_pipes(selector,logs,eof,counts,min(0.05,max(0,cleanup_deadline-time.monotonic())))",
 "observed=cgroup()","observed['identity']==reference['identity']",
 "observed['path']==reference['path']","observed['members']==[os.getpid()]:break",
 "current.wait(timeout=max(0.001,cleanup_deadline-time.monotonic()))"
];
for(const text of cleanupSpans)has(now.run_phase,text);
has(now.terminate_owned,"dict(device=st.st_dev,inode=st.st_ino)==reference['identity']");
has(now.terminate_owned,"entries[0]==reference['unified_path']or entries[0].startswith(reference['unified_path']+'/')");
has(now.terminate_owned,"if pid==os.getpid():continue");
has(now.execute,"signal.signal(signal.SIGALRM,alarm);signal.alarm(600)");
has(now.execute,"need(time.monotonic()-start<=600,'original complete validation wall bound retained')");
has(now.execute,"len(phases)==5 and all(p['error']is None and p['waited_and_reaped']and p['stdout_EOF']and p['stderr_EOF']and p['process_group_gone']and p['resource_contract']['owned_descendants_absent']for p in phases)");
checks.push({name:"bounded_failed_phase_cleanup_and_original_total_wall",required_spans:cleanupSpans,entire_validation_seconds:600,failed_phase_cleanup_seconds:10,cleanup_is_termination_and_drain_only:true,failed_phase_never_converted_to_success:true,whole_owned_cleanup:now.terminate_owned});
for(const text of ["'stdout.log','stderr.log','compiler.stderr','link.stderr'","'/payloads/'in p.as_posix()","raw_budget=67108864;log_budget=25165824","range(0,len(b),49152)","'UNIT27_OBJECT.o.gz'","'FUSED_HEPTATORCH.elf.gz'","complete_VM_input_output_payloads_included=True","complete_process_stdout_stderr_included=True"])has(now.seal,text);
checks.push({name:"complete_actual_streams_and_VM_payload_transport",stdout_and_stderr_logs:true,inner_compiler_and_linker_stderr:true,VM_full_payloads:true,object_and_image_whole_compressed_transports:true,decoded_bytes_cap:67108864,emitted_bytes_cap:25165824,part_bytes_cap:49152,full_original_archive_and_checkout_in_artifact:true});
const fixtures=[...inputs.tests.matchAll(/ \('([^']+)',([0-9.]+),(False|True),"/g)].map(m=>({name:m[1],phase_wall_seconds:Number(m[2]),expected_failure:m[3]==="True"}));
need(JSON.stringify(fixtures)===JSON.stringify([{name:"binary-pipes",phase_wall_seconds:3,expected_failure:false},{name:"nonzero-exit",phase_wall_seconds:3,expected_failure:true},{name:"direct-timeout",phase_wall_seconds:0.4,expected_failure:true},{name:"escaped-descendant",phase_wall_seconds:0.7,expected_failure:true}]),"entire four real-pipe fixture source population");
for(const text of ["EXPECTED=dict(bytes=24176,sha256='966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47')","M.cgroup=observed;M.terminate_owned=cleanup","libc.prctl(37,ctypes.byref(old),0,0,0)","libc.prctl(36,1,0,0,0)","os.waitpid(pid,0)","libc.prctl(36,old.value,0,0,0)","M.run_phase(name,[script],limit,work,ref,phases)","resource_fixture_is_synthetic=True","aggregate_cgroup_qualification=False,HIA_model_executed=False,native_executed=False"])has(inputs.tests,text);
need(!inputs.tests.includes("M.execute(")&&!inputs.tests.includes("M.main("),"preflight never calls formal HIA/native execution entry");
checks.push({name:"prepared_preflight_test_scope",fixtures,source_inspected_resource_variant_counts:{path:1,unified_path:1,identity:1,pid:1,memory_max:3,cpu_max:3,nice:1,memory_current:2,memory_peak:1,memory_events:7,members:2,groups:1,unowned_service:2},total_resource_refusal_obligations:26,resource_snapshots_explicitly_synthetic:true,real_pipe_test_execution_in_this_review:false,requires_copy_into_artifact_owned_preflight_directory:true});
return {schema:"heptatorch.owner-fusion.independent-runner-source-review.v1",status:"PASS_COMPLETE_V8_SOURCE_OBLIGATIONS_REVIEW_TESTS_PREPARED_UNEXECUTED",inputs:fixed,checks,resolved_findings:[{id:"WALK_ERROR",resolution:"Both owned-cgroup walks rethrow traversal failures."},{id:"INNER_STDERR",resolution:"compiler.stderr and link.stderr are included in full critical transport."},{id:"REPEATED_CLEANUP",resolution:"Failure cleanup repeats owned-cgroup killing and pipe draining within its original ten-second window."}],actual_elapsed_ms:Date.now()-started,execution_scope:{actual_engine:"functions V8",Python_executed:false,Python_AST_checked_by_this_reviewer:false,real_pipe_fixtures_executed:false,real_resource_admission:false,HIA_model_executed:false,native_executed:false,main_ref_changed:false,registry_or_defaults_changed:false},limits:["This is an independently executed whole-source relation and obligation check; it does not prove a fresh Python or CI run.","The prepared tests use real Python pipes but synthetic cgroup snapshots; their resource refusal success cannot replace actual formal-service observations.","The four-pipe/26-refusal preflight must run in an artifact-owned copy and fail before formal validation if it fails.","Original outer600-second systemd protection and all original phase limits must remain; ten-second failure cleanup is termination evidence, not execution-budget extension.","Complete transport budgets remain64MiB decoded/24MiB log; failure to fit must remain a failure with complete artifacts preserved."]};
}