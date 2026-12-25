async function reviewPortablePowerController(reader, identity) {
 const TARGETS={"input":{"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/workflow-input.json","blob_sha":"c8d5576e70c6a3d246eae1d2b65623ec9929a5ce","bytes":69430,"sha256":"9dddbda7681a697d10b4d08517412d85d95abf8e13e100590b3dcf7ebfc599f1"},"construction":{"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/complete-construction.json","blob_sha":"e681bf7eac67f6386140f39f17ba5be7eb59b3c3","bytes":217608,"sha256":"3722be1fc0e4f1a1822c61f056d923fafe1bd84c8740cc68cc0c6ed57cf7d9d5"},"budget":{"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/budget-contract.json","blob_sha":"256e894dd96e41aab52aa04e39ba529b331d7869","bytes":4064,"sha256":"164205dde3f75143a418ea85325492959d8d46dca0cb63c1cbcb540e9ca106d0"},"readme":{"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/README.md","blob_sha":"00dcb1c8e85b63c56c6af8c271851b63cf7a1b0f","bytes":8934,"sha256":"c10fe747bbd28c5f1aa98a9e1a7396381133b6a17df0d93a9f08bac7bf138fd0"},"peer_scope":{"path":"continuation/i64_tensor_power_v1/portable-workflow-v1/peer-scope-record.json","blob_sha":"9aa59a6a5e6d3f7a61e7359d5226c6e08e229e01","bytes":1738,"sha256":"b0a58b6732c4a38f81ad7097e5f746e1d9e981647c4f4124971468b2e8666c3d"}}, checked=[],whole=[],bodies=new Map();
 const canonical=x=>JSON.stringify(x,(_k,v)=>v&&typeof v==="object"&&!Array.isArray(v)
   ?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
 const same=(a,b)=>canonical(a)===canonical(b);
 function need(ok,label){if(!ok)throw Error(label);checked.push(label);}
 async function get(pin,label){
   let raw=bodies.get(pin.blob_sha);
   if(raw===undefined){raw=await reader(pin);bodies.set(pin.blob_sha,raw);}
   need(typeof raw==="string","whole UTF-8 "+label);
   const got=identity(raw);
   need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),"complete three identities "+label);
   whole.push({label,pin,actual:got});return raw;
 }
 function definition(raw,name){
   const a=raw.indexOf("def "+name+"(");need(a>=0,"definition "+name);
   const b=raw.indexOf("\ndef ",a+1);return raw.slice(a,b<0?raw.length:b);
 }
 function delimiters(raw,label){
   const stack=[];let quote=null,triple=false,comment=false;
   for(let i=0;i<raw.length;i++){
     const c=raw[i];
     if(comment){if(c==="\n")comment=false;continue;}
     if(quote){
       if(c==="\\"){i++;continue;}
       if(triple&&raw.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}
       else if(!triple&&c===quote)quote=null;continue;
     }
     if(c==="#"){comment=true;continue;}
     if(c==="'"||c==='"'){quote=c;triple=raw.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
     if("([{".includes(c))stack.push(c);
     if(")]}".includes(c)&&stack.pop()!==({")":"(","]":"[","}":"{"})[c])throw Error("delimiter "+label);
   }
   need(!quote&&stack.length===0,"bounded textual delimiter scan "+label);
 }
 const W=JSON.parse(await get(TARGETS.input,"controller input"));
 const D=JSON.parse(await get(TARGETS.construction,"complete construction"));
 const B=JSON.parse(await get(TARGETS.budget,"budget contract"));
 const README=await get(TARGETS.readme,"manual contract");
 const peer=JSON.parse(await get(TARGETS.peer_scope,"peer scope only"));
 need(same(D.complete_final_input,W),"complete input equals construction");
 need(W.schema==="heptatorch.portable-power.actual-controller.v1","explicit new schema");
 need(W.files.length===163&&W.file_count===163,"complete163 current files");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===76&&W.python_count===76,"current76 Python");
 need(W.files.reduce((a,p)=>a+p.bytes,0)===W.file_bytes,"entire current byte census");
 need(W.retained_files.length===68&&W.retained_file_count===68,"original68 retained files");
 need(W.retained_files.reduce((a,p)=>a+p.bytes,0)===W.retained_file_bytes,"complete retained byte census");
 need(W.retained_files.filter(p=>p.path.endsWith(".py")).length===1,"original retained Python count");
 const byPath=new Map();
 for(const p of W.files){
   need(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"descriptor shape "+p.path);
   need(!byPath.has(p.path),"unique current "+p.path);byPath.set(p.path,p);
   await get(p,"current "+p.path);
 }
 need(same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort()),"Python-compatible current sorting");
 for(const p of W.retained_files)await get(p,"retained "+p.path);

 const FI=JSON.parse(bodies.get(W.fixed.functional_input.blob_sha));
 const PI=JSON.parse(bodies.get(W.fixed.profile_input.blob_sha));
 const CI=JSON.parse(bodies.get(W.fixed.consumer_input.blob_sha));
 need(FI.files.length===159&&D.original_current159.length===159,"complete original159");
 for(const p of FI.files)need(same(p,byPath.get(p.path)),"unchanged original runtime "+p.path);
 need(same(FI.files,D.original_current159),"original whole input inventory");
 need(same(PI.retained_files,W.retained_files)&&same(D.original_retained68,W.retained_files),"unchanged retained inventory");
 need(PI.retained_commit===W.retained_commit&&W.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b","fixed retained commit");
 need(Object.keys(PI.limits).length===14&&PI.after_counts.functions===4230
      &&PI.after_counts.blocks===43460&&PI.after_counts.instructions===199784,"original counts and fourteen limits");
 need((Array.isArray(PI.unchanged_objects)?PI.unchanged_objects.length:Object.keys(PI.unchanged_objects).length)===44
      &&PI.external_calls===22463,"original44 objects and22463 calls");
 need(FI.case_count===37&&FI.primary_calls===111&&same(FI.forms,["method","function","operator"]),"unchanged37 by3");
 need(CI.consumer_job==="portable-pytorch-source-oracle"&&CI.budgets.run===4200&&CI.budgets.read===2400,"original consumer limits");
 const code=bodies.get(W.programs.controller.blob_sha),preflight=bodies.get(W.programs.preflight.blob_sha);
 need(code===D.complete_new_controller&&preflight===D.complete_new_preflight,"entire new code bytes");
 delimiters(code,"controller");delimiters(preflight,"preflight");
 for(const row of D.complete_fixed_contracts){
   const raw=bodies.get(row.source.blob_sha);need(raw!==undefined,"whole contract "+row.role);
   for(const d of row.definitions)need(definition(raw,d.name)===d.body,"whole original "+row.role+"."+d.name);
 }
 need(same(W.phase_caps,{hia:4200,portable_run:4200,portable_read:2400,functional_run:7800,functional_read:4200}),"original phase caps");
 need(same(W.branch_caps,{hia:4320,portable:6720})&&W.controller_seconds===18900&&W.grace_seconds===30,"explicit wrapper caps");
 const ar=B.arithmetic;
 need(ar.serial_original_caps_seconds===22800&&ar.parallel_original_caps_seconds===18600,"serial380 and parallel310 minutes");
 need(ar.guarded_success_path_seconds===18810&&ar.controller_remaining_seconds===90
      &&ar.guarded_success_path_seconds+ar.controller_remaining_seconds===18900,"guarded controller budget");
 need(ar.outer_deadline_seconds===18930&&ar.step_seconds===18960&&ar.step_remaining_seconds===30,"316 minute envelope");
 need(Object.values(B.configuration.step_minutes).reduce((a,x)=>a+x,0)===357
      &&B.configuration.job_minutes===360&&B.configuration.job_margin_minutes===3,"357 of360 total job");
 need(Math.max(...Object.values(B.configuration.parallel_acquisition_caps))===1200,"parallel acquisition20 minutes");
 const cmd=definition(code,"original_command");
 for(const literal of ['"--origin-sha256"','"--artifact-archive"','"--producer-checkout"',
      '"--read-output"','"--oracle-binding-sha256"','"--retained-root"'])
      need(cmd.includes(literal),"explicit real CLI "+literal);
 need(cmd.includes('"run" if mode == "portable_run" else "read"')
      &&cmd.includes('"--mode", "run" if mode == "functional_run" else "read"'),
      "consumer positional mode and collector named mode");
 need(definition(code,"make_binding").includes('"portable_run", "portable_read"')
      &&definition(code,"make_binding").includes('installation_readback=branch["installation_readback"]'),
      "real initial read before exact binding");
 need(definition(code,"current_paths").includes('M.consumer_context(root, oracle, CI')
      &&definition(code,"current_paths").includes('os.environ[k] for k in CURRENT_ENV'),
      "original current environment preserved");

 need(code.includes('subprocess.Popen(argv, cwd=X["root"], env=L["current_environment"]')
      &&code.includes('start_new_session=True')&&!code.includes("ThreadPoolExecutor")&&!code.includes("import threading"),
      "independent OS process trees without thread timers");
 need(code.includes('for name in ("hia", "portable"):')&&code.includes('S.ProcessTree(job["child"].pid)'),
      "both original supervised preparation branches");
 need(code.includes('tree.stop()')&&code.includes('child.wait(timeout=max(0.01, cleanup_end - time.monotonic()))')
      &&code.includes('all_exact_incarnations_stopped'),"all started branches stopped and retained");
 need(code.includes('record["summary"] = A.decode(stdout) if stdout else None')
      &&code.includes('"runner.stderr"'),"absent failure stdout and complete original stderr retained");
 need(definition(code,"run_controller").includes('need(run["stopped"] is True')
      &&definition(code,"run_controller").includes('read = phase(X, L, "functional_read"'),
      "original failed-retention read after stop");
 need(definition(code,"run_controller").includes('native_numeric_qualification"] is True')
      &&definition(code,"run_controller").includes('full_PyTorch_qualification"] is False'),
      "strict original finite qualification");
 need(preflight.includes('compile(body, str(root / pin["path"]), "exec"')
      &&preflight.includes('compile(body, str(retained_root / pin["path"]), "exec"'),
      "future complete current and retained CPython compilation");
 need(definition(code,"emit").includes("E.controls(evidence)")
      &&definition(code,"emit").includes("BW.emit_priority("),"original bounded emission and controls");
 need(README.includes(String(W.file_bytes))&&README.includes(TARGETS.input.sha256),"exact manual bytes and SHA");
 need(W.readiness.actual_CPython_execution===false&&W.readiness.actual_workflow_yaml_provided===false
      &&peer.actual_execution===false,"execution and peer limits explicit");
 return {schema:"heptatorch.portable-power.controller.hosted-review.v1",
   status:"PASS_FINITE_STATIC_SOURCE_AND_CONTRACT_REVIEW",checks:checked.length,checked,
   whole_count:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.pin.bytes,0),whole,
   runtime:{current:163,current_python:76,current_bytes:W.file_bytes,retained:68,retained_bytes:W.retained_file_bytes},
   budget:ar,actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_Actions:false,
   original_success_artifact_supplied:false,protocol_or_memory_population_added:false,
   parser_scope:"Textual delimiters and fixed interface checks only; not Python compilation or execution proof."};
}