async function reviewSGDClosureNative(H,IO,inputPin){
 const checks=[],reads=[],cache={};
 const check=(label,pass,detail={})=>{if(!pass)throw Error(label);checks.push({label,pass:true,...detail});};
 function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
 const equal=(a,b)=>canonical(a)===canonical(b);
 async function read(p){const raw=await IO.read(p);reads.push(p);cache[p.path]=raw;return raw;}
 const I=JSON.parse(await read(inputPin));
 check("original input schema",I.schema==="heptatorch.sgd-closure-grad-mode.inputs.v1");
 check("51 complete unique source files",I.files.length===51&&new Set(I.files.map(p=>p.path)).size===51);
 for(const p of I.files)await read(p);
 const fixed=new Map(I.files.map(p=>[p.path,p]));
 for(const[role,p]of Object.entries(I.programs))check("exact program binding:"+role,equal(fixed.get(p.path),p));
 const worker=cache[I.programs.native_worker.path],runner=cache[I.programs.native_runner.path],support=cache[I.programs.support.path],source=cache[I.programs.source_controls.path];
 const derivation=JSON.parse(cache[I.programs.derivation.path]);
 check("source-only parent input included",equal(fixed.get(I.parent_source_input.path),I.parent_source_input));
 const parent=JSON.parse(cache[I.parent_source_input.path]);
 check("all43 original SOURCE files retain full ordered prefix",equal(I.files.slice(0,parent.files.length),parent.files)&&parent.files.length===43);
 check("both profiles unchanged from source candidate",equal(I.profiles,parent.profiles));
 for(const row of derivation.variants){
  let text=cache[row.before.path],after=cache[row.after.path];
  check("complete optimizer endpoint source:"+row.before.path,text===row.before_source&&after===row.after_source);
  for(const edit of row.ordered_literal_edits){check("forward complete literal:"+row.before.path+":"+checks.length,text.split(edit.old).length-1===edit.count&&edit.count===1);text=text.split(edit.old).join(edit.new);}
  check("whole optimizer forward:"+row.after.path,text===after);
  for(const edit of [...row.ordered_literal_edits].reverse()){check("inverse complete literal:"+row.after.path+":"+checks.length,text.split(edit.new).length-1===edit.count);text=text.split(edit.new).join(edit.old);}
  check("whole optimizer inverse:"+row.before.path,text===cache[row.before.path]);
 }
 const ancestry=derivation.current_r46_reconstruction;let text=cache[ancestry.base.path];
 for(const row of ancestry.ordered_complete_function_edits){check("whole r46 ancestor method source:"+row.before.path,cache[row.before.path]===row.old&&cache[row.after.path]===row.new&&text.split(row.old).length===2);text=text.replace(row.old,row.new);}
 check("entire exact integrated r46 original optimizer",text===cache[ancestry.after.path]);
 for(const row of [...ancestry.ordered_complete_function_edits].reverse()){check("whole r46 inverse method:"+row.after.path,text.split(row.new).length===2);text=text.replace(row.new,row.old);}
 check("entire r46 source inverse",text===cache[ancestry.base.path]);
 const current=JSON.parse(cache[ancestry.current_contract.path]),catalog=JSON.parse(cache[I.native.mandatory_current_client_materialization.path]);
 check("exact current integrated14 and native image",equal(I.native.client14_before,current.expected_client14)&&equal(I.native.image,current.native)&&equal(catalog.expected_integrated_client14,current.expected_client14));
 check("both current modules differ from pre-integration14",catalog.source_carrier_hardsigmoid_client14["heptatorch/_tensor.py"].sha256!==I.native.client14_before["heptatorch/_tensor.py"].sha256&&catalog.source_carrier_hardsigmoid_client14["heptatorch/nn.py"].sha256!==I.native.client14_before["heptatorch/nn.py"].sha256);
 check("exact repaired integrated optimizer expected",I.profiles.r46.after.blob_sha==="6583265c468277ed722a8dc998eee0b5b0a31cc2"&&I.profiles.r46.before.sha256===I.native.client14_before["heptatorch/optim.py"].sha256);
 check("complete current client copy replaces only optimizer",support.includes('if name == "heptatorch/optim.py":')&&support.includes('need(len(before) == len(after) == 14')&&support.includes('"exact current r46 optimizer body"'));
 const plan=JSON.parse(cache[I.programs.native_cases.path]);
 check("28 exact unique functional cases",plan.cases.length===28&&new Set(plan.cases.map(c=>c.name)).size===28);
 check("2 original and26 candidate",plan.cases.filter(c=>c.phase==="before").length===2&&plan.cases.filter(c=>c.phase==="after").length===26&&plan.original_defect_cases===2&&plan.candidate_cases===26);
 const functional=[];
 function hex(dtype,values){const n=dtype==="float32"?4:8,b=new ArrayBuffer(values.length*n),v=new DataView(b);values.forEach((x,i)=>dtype==="float32"?v.setFloat32(i*n,x,true):v.setFloat64(i*n,x,true));return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");}
 for(const dtype of ["float32","float64"]){
  const group=plan.cases.filter(c=>c.dtype===dtype);
  check("14 full cases for:"+dtype,group.length===14&&group.filter(c=>c.phase==="before").length===1&&group.filter(c=>c.phase==="after").length===13);
  for(const c of group){
   check("case rate and exact context type:"+c.name,c.options.lr===0.25&&typeof c.prior_grad_enabled==="boolean");
   if(c.phase==="before"){check("old no-grad graph boundary:"+c.name,c.prior_grad_enabled===false&&c.steps.length===0&&c.kind==="baseline");continue;}
   if(c.kind!=="training"){check("error/no-gradient expected parameter unchanged:"+c.name,equal(c.steps[0].parameter,[2,-1]));continue;}
   let parameter=[2,-1],buffer=null;
   const round=dtype==="float32"?Math.fround:x=>x;
   for(const[ordinal,s]of c.steps.entries()){
    const loss=[round(parameter[0]+parameter[1])];
    check("independent scalar sum expectation:"+c.name+":"+ordinal,equal(s.loss,loss));
    let direction=1;
    if(c.options.momentum){buffer=buffer===null?1:round(round(c.options.momentum*buffer)+1);direction=c.options.nesterov?round(1+round(c.options.momentum*buffer)):buffer;}
    parameter=parameter.map(x=>round(x-round(c.options.lr*direction)));
    check("independent exact SGD update expectation:"+c.name+":"+ordinal,equal(s.parameter,parameter));
    check("independent momentum expectation:"+c.name+":"+ordinal,buffer===null?s.momentum===null:equal(s.momentum,[buffer,buffer]));
    functional.push({case:c.name,step:ordinal,dtype,loss_hex:hex(dtype,loss),parameter_hex:hex(dtype,parameter),gradient_hex:hex(dtype,[1,1]),momentum_hex:buffer===null?null:hex(dtype,[buffer,buffer])});
   }
  }
 }
 check("28 meaningful candidate update steps",functional.length===28);
 check("actual native forward/backward, no gradient assignment",worker.includes("loss = parameter.sum()")&&worker.includes("loss.backward()")&&worker.includes("gradient = parameter.grad")&&!worker.includes("parameter.grad =")&&!worker.includes("import torch"));
 check("actual original graph defect must be observed",worker.includes('"actual original HIA forward is untracked"')&&worker.includes('"actual published closure inherits disabled mode"')&&worker.includes("except PublishedNoGradClosure as error:"));
 check("real session lock independent-thread check",worker.includes("session._gate.acquire(timeout=2)")&&worker.includes("thread.join(3)")&&worker.includes("lock_after_error(session)"));
 check("exact real return identity and version",worker.includes('returned is (returned_token if case.get("sentinel_return") else last_loss[0])')&&worker.includes("parameter._version == before_version + 1"));
 check("closure exceptions preserve original native parameter",worker.includes("caught is failure")&&worker.includes("parameter.to_bytes() == initial_bytes and parameter._version == initial_version"));
 check("existing parent mode restored on every path",worker.includes('lib.is_grad_enabled() is case["prior_grad_enabled"]')&&worker.includes('stage="gradient-mode-restore"'));
 check("all actual public handles released before strict Owner",worker.includes("live = list(session._tensors.values())")&&worker.includes("optimizer.state.clear()")&&worker.includes('if not tensor._released:\n                            tensor.release()')&&worker.includes("observer.finish_after_release()"));
 check("no suppressed cleanup error",worker.includes('if cleanup:\n            result["status"] = "FAIL"')&&worker.includes("complete_trace(directory /"));
 check("same complete SOURCE34 actual runner call",runner.includes("source_report = source.run(inputs, source_output)")&&runner.includes('source_report["completed_source_controls"] == 34')&&source.includes("actual_native_processes=0"));
 check("complete original Owner modules",I.programs.owner_observer.blob_sha==="2a1484180b9dfe12082c45e657c08b2b28060eb1"&&I.programs.owner_client.blob_sha==="be3c2f608bea3971be3e0bd72a1322f5f64f2106");
 check("original supervisor source unchanged",I.programs.supervisor.blob_sha==="d4341ebeaea9423433f92b1ea19807445a843724");
 check("both workers use original600",runner.includes('for phase in ("before", "after"):')&&runner.includes("supervisor.execute(argv, process, 600, cwd=inputs.root, mirror_stderr=False)"));
 check("full stopped process and both streams",runner.includes('receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True')&&runner.includes('receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []')&&runner.includes('raw_streams["stderr"] == b""'));
 check("stopped complete native trace equality",runner.includes('trace == case["complete_native_transport"]')&&worker.includes('value["attempted_frames"] == value["completed_frames"]'));
 check("whole Owner raw and EOF",runner.includes('decoder.eof and not decoder.unused_data and len(raw) == row["length"]')&&runner.includes('C.identity(raw)["sha256"] == row["sha256"]'));
 check("eight tables and84-word census redecoded",runner.includes("for kind in range(1, 9)")&&runner.includes('all_live_descriptors84=nodes')&&runner.includes("census == expected"));
 check("original descriptor-only contract rerun",runner.includes('owner.descriptor_only_contract(last, identity["index"], identity["storage"], identity["version"])'));
 check("every physical output retained",runner.includes('for path in sorted(directory.rglob("*")):')&&runner.includes("complete_file_inventory=complete_files"));
 check("no old cold qualification transfer",runner.includes("fresh_HIA_compilation=False")&&runner.includes("default_runtime_promoted=False")&&I.native.source_HIA_compilation_required_in_separate_current_joint_entry===true);
 return {schema:"heptatorch.sgd-closure-grad-mode.hosted-native-review.v1",status:"PASS_COMPLETE_NATIVE_WORKER_INTERFACE_REVIEW_ONLY",checks,check_count:checks.length,complete_exact_arithmetic_expectations:functional,whole_read_files:reads,whole_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),actual_CPython_executed:false,actual_HIA_compilation:false,actual_native_executed:false,scope:"Executable28-session worker and stopped reader; hosted review is not native qualification."};
}
