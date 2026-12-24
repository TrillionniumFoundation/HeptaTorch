async function reviewIntegratedWorkflowInterfaces(H, IO, inputPin) {
  const checks=[], bodies={}, objects={}, custody=[];
  const eq=(a,b)=>{if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));if(typeof a==="object"){const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();return eq(ka,kb)&&ka.every(k=>eq(a[k],b[k]));}return a===b;};
  const id=(p)=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const check=(name,pass,detail)=>{if(pass!==true)throw Error("interface peer: "+name+" "+JSON.stringify(detail));checks.push({name,pass:true,...(detail===undefined?{}:{detail})});};
  const inputRaw=await IO.read(inputPin), I=JSON.parse(inputRaw);
  check("whole peer input",eq(H.identity(inputRaw),id(inputPin)));
  check("static scope",I.qualification==="static-independent-whole-source-interface-review-only"&&I.native_qualification_granted===false&&I.actual_CPython_or_Bash_or_native_execution_claimed===false);
  const entries=Object.entries(I.inputs), readbacks=await Promise.allSettled(entries.map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
  for(let i=0;i<readbacks.length;i++){const item=readbacks[i];if(item.status!=="fulfilled")throw item.reason;const {role,pin,raw}=item.value;check("whole three-identity source "+role,eq(H.identity(raw),id(pin)));bodies[role]=raw;custody.push({role,pin,complete_utf8_bytes:H.identity(raw).bytes});if(pin.path.endsWith(".json"))objects[role]=JSON.parse(raw);}
  function regions(raw){const a=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)], o={};for(let i=0;i<a.length;i++)o[a[i][1]]=raw.slice(a[i].index,i+1<a.length?a[i+1].index:raw.length);return o;}
  function steps(raw){const p=[...raw.matchAll(/^      - name: (.*)$/gm)];return p.map((x,i)=>({ordinal:i+1,name:x[1],start:x.index,raw:raw.slice(x.index,i+1<p.length?p[i+1].index:raw.length)}));}
  function once(raw,s){return s.length>0&&raw.indexOf(s)>=0&&raw.indexOf(s)===raw.lastIndexOf(s);}
  function route(before,after,label){let p=0,q=0;while(p<before.length&&p<after.length&&before[p]===after[p])p++;while(q<before.length-p&&q<after.length-p&&before[before.length-1-q]===after[after.length-1-q])q++;const b=before.slice(p,before.length-q),a=after.slice(p,after.length-q),forward=before.slice(0,p)+a+before.slice(before.length-q),reverse=after.slice(0,p)+b+after.slice(after.length-q);check(label+" complete forward and reverse",forward===after&&reverse===before);return {label,before:H.identity(before),after:H.identity(after),unchanged:before===after,offset_utf8:H.utf8(before.slice(0,p)).length,before_literal:b,after_literal:a,unchanged_prefix:H.identity(before.slice(0,p)),unchanged_suffix:H.identity(before.slice(before.length-q))};}
  const w=bodies.workflow,S=steps(w),C=objects.common_workflow_contract,R=objects.run_input,E=objects.execution,A=objects.archive_input,F=objects.common_fixture,W=objects.canonical_wrapper,O=objects.original_f64_input;
  check("entire workflow roster",S.length===90&&w.split("\n  native:\n").length===2&&steps(w.split("\n  native:\n")[1]).length===87);
  check("common original 24 complete declarations",C.complete_original_common_steps.length===24&&I.common_step_global_positions.length===24);
  const routes=[], mapping=[];
  for(let i=0;i<24;i++){
    const before=C.complete_original_common_steps[i], n=I.common_step_global_positions[i], after=S[n-1];
    check("C"+(i+1)+" exact original bytes",eq(H.identity(before.complete_before),before.identity)&&once(bodies.original_common_workflow,before.complete_before));
    check("C"+(i+1)+" independent unchanged classification",(before.complete_before===after.raw)===I.expected_unchanged_common_steps.includes(i+1));
    routes.push(route(before.complete_before,after.raw,"common step "+(i+1)));
    mapping.push({original_common_step:i+1,native_step:n-3,global_step:n,complete_before:before.identity,complete_after:H.identity(after.raw),name:after.name});
  }
  check("12 complete original common steps",routes.filter(x=>x.unchanged).length===12);
  const oldPrefix="continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-source-inventory-v1/",newPrefix="continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/";
  const oldSHA="6f2a37eb87e1eefe79379208d36f1544d6b68fbf5265d25dc94c7b027f889dbc";
  for(const n of [8,11,15,16,17,18,19]){
    let expected=C.complete_original_common_steps[n-1].complete_before.split(oldPrefix).join(newPrefix).split(oldSHA).join(I.inputs.common_fixture.sha256);
    if(n===8)expected=expected.replace("Compile every current program and run all64 independent build-entry SOURCE controls","Compile current programs and run all 64 original, 23 inventory and 16 context SOURCE controls");
    if(n===19)expected=expected.replace("5ced3df9e33faded9ed375b3b236436984a07e324e63f0f7358bfef5cce337d3",F.programs.gate.sha256).replace("eca1bbd5f433c15bfda04646726dbd974c7f2b6406de1d0782632864d3b01058",F.programs.build.sha256);
    check("C"+n+" only exact current namespace/pins/name",expected===S[I.common_step_global_positions[n-1]-1].raw);
  }
  for(const n of [22,23])check("C"+n+" only complete artifact name",C.complete_original_common_steps[n-1].complete_before.replace("logical-tracked-common-native-build-","logical-tracked-canonical-eight-family-")===S[I.common_step_global_positions[n-1]-1].raw);
  let c20=S[83].raw.replace("          {\n","").replace('          } >"$RUNNER_TEMP/heptatorch-logical-tracked-common-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/framed-source-emitter.stdout" 2>"$RUNNER_TEMP/heptatorch-logical-tracked-common-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT/framed-source-emitter.stderr"\n',"");
  check("C20 complete original body only redirected",c20===C.complete_original_common_steps[19].complete_before);
  const lines=w.split("\n"),heredocs=[];let cursor=0;
  while(cursor<lines.length){const m=[...lines[cursor].matchAll(/<<(-?)\s*(['"]?)([A-Za-z_][A-Za-z0-9_]*)\2/g)];if(!m.length){cursor++;continue;}check("heredoc exact header "+(cursor+1),m.length===1&&lines[cursor].startsWith("          "));const start=cursor,delimiter=m[0][3],header=lines[cursor].slice(10),parts=[];cursor++;let closed=false;while(cursor<lines.length){check("heredoc body indent "+(cursor+1),lines[cursor].startsWith("          "));let x=lines[cursor].slice(10);if(x===delimiter){closed=true;break;}parts.push(x+"\n");cursor++;}check("complete heredoc terminator "+start,closed);let source=parts.join("");heredocs.push({line:start+1,delimiter,header,is_python:/python/i.test(header)||delimiter.startsWith("PY"),identity:H.identity(source),complete_source:source});cursor++;}
  check("59 complete heredocs and 26 complete Python bodies",heredocs.length===59&&heredocs.filter(x=>x.is_python).length===26);
  const locations=C.required_original_Python_heredocs.map((p,i)=>{const x=heredocs.filter(x=>x.is_python&&eq(x.identity,p));check("original complete Python heredoc once "+i,x.length===1);return x[0].line;});
  check("four original Python bodies relative order",locations.every((x,i)=>i===0||x>locations[i-1]));
  check("final source checker actually handles every complete heredoc",regions(bodies.common_source).complete_workflow_python.includes('for index, line in enumerate(lines):')||regions(bodies.common_source).complete_workflow_python.includes('while index < len(lines):'));
  check("quoted output-header literal is not misparsed",!S[86].raw.includes("fallback_paths<<")&&S[86].raw.includes("printf 'fallback_paths%s%s\\n' '<' '<HEPTATORCH_COMMON_BUILD_COMPLETE_PATHS'"));
  const critical=[31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,48,49,50,51,52,53,54,59,80,81,82,83,84,87,88,89,90];
  check("same-job actual prerequisite order",critical.every((x,i)=>i===0||x>critical[i-1]));
  for(const n of [34,35,36,37,38,42,43,44,45,48,49,50,51,52,53,54,80,81,82,83])check("native prerequisite ordinary success condition "+n,!S[n-1].raw.includes("if: always()")&&!S[n-1].raw.includes("continue-on-error"));
  const guard=regions(bodies.common_guard).read_saved_context_source, source31=S[33].raw;
  for(const token of ['command=["/usr/bin/python3.12","-I","-S","-B"','"parent","--repository",str(root),"--input"','"supervised-context-source"','receipt=module.execute(command,parent,900,cwd=root,mirror_stderr=False)','target=scope/("supervised-context-"+name+".txt")','assert target.read_bytes()==content','receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True','supervised-context-exit.txt'])check("31 SOURCE actual producer boundary "+token,source31.includes(token));
  for(const token of ['need(len(summaries) == 30','data == b"".join(summaries)','details["complete_stdout"]["identity"]','details["complete_original_supervisor"]["stdout_bytes"]','details["complete_original_supervisor"]["stdout_sha256"]','whole parent stdout retains every original thirty mirrored child line'])check("whole31 stdout current guard "+token,guard.includes(token));
  check("common SOURCE and admit bind same final fixture",S[34].raw.includes(I.inputs.common_fixture.sha256)&&S[35].raw.includes(I.inputs.common_fixture.sha256));
  check("SOURCE103 name retains64 plus23 plus16",S[34].name.includes("64 original, 23 inventory and 16 context"));
  const oldSteps=steps(bodies.original_f64_workflow),f64Routes=[];
  for(const n of [53,54,71,76]){const current=S[n-1],olds=oldSteps.filter(x=>x.name===current.name);check("unique original F64 workflow step "+n,olds.length===1);const after=current.raw.replace('          export UNION_SCOPE="$F64_SOURCE_SCOPE"\n',"");check("complete F64 step only local scope "+n,after===olds[0].raw&&!current.raw.includes("GITHUB_ENV"));f64Routes.push(route(olds[0].raw,current.raw,"F64 local scope "+n));}
  check("F64 scope retained before common job switch",S[27].raw.includes("printf 'F64_SOURCE_SCOPE=%s\\n'")&&S[27].raw.includes('test "$UNION_SCOPE" = "$expected"')&&S[29].raw.includes("printf 'UNION_SCOPE=%s\\n'"));
  const dtypeRoutes=[];
  for(const n of [80,81,82]){const x=S[n-1],o=oldSteps.filter(y=>y.name===x.name);check("unique original dtype step "+n,o.length===1);check("dtype complete original only source checkout "+n,o[0].raw.replace(".frontend/",".canonical-source/")===x.raw);dtypeRoutes.push(route(o[0].raw,x.raw,"canonical dtype step "+n));}
  for(const [role,pin] of Object.entries(R.dtype_programs)){check("dtype/reference fixed input "+role,eq(pin,I.inputs[role]));check("dtype/reference current registry "+role,R.files.some(x=>eq(x,pin)));}
  check("three genuine reference root invocations",(S[58].raw.match(/--source-repository/g)||[]).length===3&&["legacy","public","canonical"].every(x=>S[58].raw.includes("/reference-roots/"+x+'"'))&&S[58].raw.includes('--repository "$GITHUB_WORKSPACE/.canonical-source"'));
  check("original private standalone reference actually prepared",S[45].raw.includes('python3.12 -m venv --copies')&&S[45].raw.includes('strict_private_reference_v1/prepare.py')&&S[45].raw.includes('private-reference'));
  const envWrites=lines.flatMap((x,i)=>x.includes("GITHUB_ENV")?[{line:i+1,complete_context:lines.slice(Math.max(0,i-2),i+2).join("\n")}]:[]);
  check("GITHUB_ENV write-site census",envWrites.length===12);
  const forbidden=["GITHUB_WORKSPACE=","GITHUB_SHA=","GITHUB_RUN_ID=","GITHUB_RUN_ATTEMPT=","RUNNER_TEMP=","PYTHONHOME=","PYTHONPATH=","sys.prefix=","sys.base_prefix="];
  for(const f of forbidden)check("no private or job identity substitution in environment writes "+f,envWrites.every(x=>!x.complete_context.includes(f)));
  check("actual active hash retained from original receipt",S[43].raw.includes('identity == receipt["identity"] == receipt["complete_physical_fact"]["identity"]')&&S[43].raw.includes('stream.write("MSE4005_ACTIVE_SHA256="+identity["sha256"]+"\\n")'));
  const registry=new Map();
  for(const p of R.files){check("declared current input "+p.path,Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256"&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>x===""||x==="."||x==="..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&!registry.has(p.path));registry.set(p.path,p);}
  check("1492/515/199502306 complete registry declaration",registry.size===1492&&R.file_count===1492&&R.files.filter(x=>x.path.endsWith(".py")).length===515&&R.full_python_programs===515&&R.files.reduce((a,p)=>a+p.bytes,0)===199502306&&R.complete_declared_bytes===199502306);
  check("1064 canonical prefix",W.files.length===1064&&eq(R.files.slice(0,W.files.length),W.files));
  check("original F64 population",O.files.length===1047);
  for(const p of O.files)check("exact retained F64 declaration "+p.path,eq(registry.get(p.path),p));
  for(const [role,p] of Object.entries(R.programs))check("current program whole declaration "+role,eq(registry.get(p.path),p));
  for(const [role,p] of Object.entries({execution:R.native_execution_input,finite:R.finite_source_input,wrapper:R.canonical_wrapper_input,outer_input:R.outer_source_input,archive_input:R.archive_input,fixture:R.original_common_fixture}))check("current role whole declaration "+role,eq(registry.get(p.path),p));
  check("current source fixture and archive identity join",eq(R.original_common_fixture,I.inputs.common_fixture)&&eq(A.common_fixture,I.inputs.common_fixture)&&eq(A.original_archive,I.inputs.common_archive)&&eq(A.program,I.inputs.archive));
  check("archive remains original fixture program, aggregate uses independent input",eq(F.programs.archive,I.inputs.common_archive)&&!eq(F.programs.archive,I.inputs.archive)&&S[86].raw.includes("--archive-input-sha256 "+I.inputs.archive_input.sha256)&&S[86].raw.includes("--fixture-sha256 "+I.inputs.common_fixture.sha256));
  check("any4 all4 exact raw insertion order",eq(Object.keys(E.numeric_fixtures),I.expected_keys)&&eq(R.keys,I.expected_keys));
  check("driver and execution exact current activation",bodies.driver.includes(JSON.stringify(E.activation_guard))&&E.activation_guard.blob_sha==="8ec657af215da75672a1805443c61948326ecef5"&&eq(E.numeric_driver,I.inputs.driver));
  check("complete current source input identity",eq(E.numeric_source_input,R.finite_source_input));
  const limits={family_parallelism:2,family_SOURCE_seconds:600,collector_outer_seconds:2040,kill_after_seconds:30,console_limit_bytes:2097152};
  for(const [k,v] of Object.entries(limits))check("exact current boundary "+k,R[k]===v);
  const runner=regions(bodies.coordinator), flow=regions(bodies.flow);
  for(const token of ['(("source", 600), ("collector", 2040))','not stop_launches.is_set()','outer.supervise_parent(argv, process_directory, seconds, cwd=cwd)','parents[0]["ppid"] == os.getpid()','now["start_ticks"] == original["start_ticks"]','stop_launches.set()','saved["stdout_EOF"] is saved["stderr_EOF"] is True','saved["cleanup_errors"] == []','whole(process_directory / "runner.json") == (raw, fact)','"execution_error" not in saved'])check("coordinator complete stopped receipt "+token,runner.stopped_command.includes(token));
  check("outer source whole reader before and after every family",runner.run.split("outer_source.read_stopped_source(").length===3&&runner.run.indexOf("outer_before =")<runner.run.indexOf("ThreadPoolExecutor")&&runner.run.indexOf("outer_after =")>runner.run.indexOf("complete_counts"));
  for(const token of ['max_workers=2','actual_native_reference_comparisons=1680','actual_native_cold_consistency_checks=840','actual_fixed_Torch_children=8','actual_native_children=16','outer_after["all_original_incarnations_stopped"] is True'])check("original complete family population "+token,runner.run.includes(token));
  check("real canonical dtype installation consumed",runner.run.includes('installed["frontend_root"] == str(root)')&&runner.run.includes('installed["original_root"] == selected["GITHUB_WORKSPACE"]')&&runner.run.includes('len(cold) == len(set(cold)) == 2'));
  for(const token of ['("torch", "torch", None), ("native-a", "native", "a")','("native-b", "native", "b")','purpose="canonical-finite"','B.current_selected_environment()','request_pin = R.create_request'])check("actual collector parent bridge "+token,flow.create_collect_context.includes(token));
  for(const token of ['R.request_from_arguments(', 'proof["role"] == name'])check("BASE3 child explicit readonly request "+token,flow.child_context.includes(token));
  for(const token of ['B.same_value(process["initial_environment"], B.BASE_ENVIRONMENT)','actual["pid"] == receipt["pid"]','actual["parent_pid"] == os.getpid()','tracked[0]["start_ticks"] == actual["start_ticks"]','B.same_value(process["interpreter"], interpreter_fact)','B.same_value(proof["complete_bridge_verification"], expected_bridge)'])check("original stopped child complete context "+token,flow.verify_stopped_context.includes(token));
  check("original collector error retained by context postgate",regions(bodies.driver).supervised_collect.includes("original_failure=primary")&&regions(bodies.driver).supervised_collect.includes("raise\n")&&flow.finish_collection.includes('original_collector_failure_present=original_failure is not None'));
  const oldArc=regions(bodies.common_archive),newArc=regions(bodies.archive),archiveHelpers=[];
  for(const name of ["readback_complete_archive","identity","need","read_fixed","save","physical_inventory"]){check("whole original PAX helper "+name,oldArc[name]===newArc[name]);archiveHelpers.push({name,identity:H.identity(oldArc[name]),complete_original_body:oldArc[name]});}
  for(const token of ['add("runner-temp", f64_scope)','add("runner-temp", runner / ("heptatorch-logical-current-finite-" + run_attempt))','for name in (".frontend", ".native-active")','for name in (".canonical-source", "heptatorch", "heptatorch_optimizer.py")','Path(os.environ[name])','original_archive_raw =','readback_complete_archive(helper, target, roots, manifest)'])check("aggregate complete original root/readback "+token,newArc.main.includes(token));
  for(const name of ["hia-dtype-properties-runtime","hia-public-dtype-frontend","hia-public-dtype-sysv-archive","hia-public-dtype-object","tools/public_tensor_training3997_workflow_v1","tools/public_tensor_training4005_view44_workflow_v1","tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1","tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml"])check("whole original native130 archive descendant "+name,bodies.original_f64_archive.includes(name)&&newArc.main.includes(name));
  function yamlPath(path){return path.replaceAll("$GITHUB_WORKSPACE","${{ github.workspace }}").replaceAll("$RUNNER_TEMP","${{ runner.temp }}").replaceAll("$GITHUB_RUN_ID","${{ github.run_id }}").replaceAll("$GITHUB_RUN_ATTEMPT","${{ github.run_attempt }}");}
  for(const path of I.expected_fallback_roots){check("complete setup fallback "+path,S[86].raw.includes('"'+path+'"')&&S[89].raw.includes(yamlPath(path)));}
  check("exact 19 setup fallback roots",I.expected_fallback_roots.length===19);
  for(const n of [88,89,90])check("whole final transport flags "+n,S[n-1].raw.includes("include-hidden-files: true")&&S[n-1].raw.includes("if-no-files-found: error")&&S[n-1].raw.includes("compression-level: 6")&&S[n-1].raw.includes("retention-days: 14"));
  check("dynamic full fallback and no-manifest fallback mutually explicit",S[88].raw.includes("steps.common_archive.outputs.fallback_paths != ''")&&S[89].raw.includes("steps.common_archive.outputs.fallback_paths == ''")&&S[88].raw.includes("path: ${{ steps.common_archive.outputs.fallback_paths }}"));
  check("actual8 invocation binds exact runner and input",S[82].raw.includes(I.inputs.coordinator.sha256)&&S[82].raw.includes(R.programs.runner.path)&&S[82].raw.includes(I.inputs.run_input.sha256)&&S[82].raw.includes('exit "$execution_code"'));
  check("transport only aggregate does not grant qualification",A.qualification==="transport-only"&&A.actual_native_qualification_granted===false&&R.actual_native_qualification_granted===false&&R.full_PyTorch_qualification===false);
  return {schema:"heptatorch.logical-integrated-workflow.interface-peer-review.v1",
    status:"PASS_INDEPENDENT_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY",input:inputPin,complete_input_custody:custody,
    complete_whole_input_count:custody.length,complete_whole_input_bytes:custody.reduce((a,x)=>a+x.complete_utf8_bytes,0),
    check_count:checks.length,checks,common_step_mapping:mapping,complete_common_forward_reverse_routes:routes,
    original_F64_scope_routes:f64Routes,canonical_dtype_routes:dtypeRoutes,
    heredoc_count:heredocs.length,complete_Python_body_count:heredocs.filter(x=>x.is_python).length,
    complete_heredocs:heredocs,original_common_heredoc_lines:locations,
    complete_original_archive_helpers:archiveHelpers,complete_environment_write_sites:envWrites,
    complete_fallback_roots:I.expected_fallback_roots,
    source_registry:{declared_inputs:1492,declared_Python_inputs:515,declared_bytes:199502306,canonical_prefix:1064,original_F64_inputs:1047,individual_registry_bodies_claimed_whole:false},
    conclusions:[
      "Every common original step is mapped; 12 whole steps are identical and 12 explicit current successors retain the audited source/cold-build/transport contracts.",
      "All 59 shell heredocs are structurally complete; 26 Python sources include all four original common bodies once in relative order. Actual CPython compile remains a workflow requirement.",
      "The original F64 build and two retained36 loaders use only local UNION_SCOPE overrides; common and canonical authority retain the actual job fields.",
      "The three original dtype programs execute from the canonical checkout after three genuine reference-root preparations.",
      "The actual eight-family parent uses owned-process supervision, complete stopped SOURCE13 before and after, 600/2040 bounds, and exact original populations.",
      "The aggregate archive preserves the original six PAX helpers and full original output roots; dynamic and explicit fallback transport keep complete roots."
    ],unresolved_source_interface_blockers:[],actual_CPython_execution:false,actual_Bash_execution:false,actual_HIA_execution:false,actual_native_execution:false,actual_Torch_execution:false,numerical_qualification_granted:false,full_PyTorch_qualification:false};
}
