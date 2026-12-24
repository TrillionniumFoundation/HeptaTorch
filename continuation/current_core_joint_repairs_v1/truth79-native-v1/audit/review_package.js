async function reviewJointTruth79(H, IO, G, I) {
 const checks=[], bodies=new Map(), pins=new Map();
 const need=(ok,label)=>{checks.push({label,passed:!!ok});if(!ok)throw Error(label);};
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
 const encode=v=>JSON.stringify(canonical(v),null,2)+"\n";
 async function whole(pin){
  if(bodies.has(pin.path)){need(same(pins.get(pin.path),pin),"consistent duplicate pin "+pin.path);return bodies.get(pin.path);}
  const raw=await IO.read(pin),id=H.identity(raw);
  if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("complete three identities "+pin.path);
  bodies.set(pin.path,raw);pins.set(pin.path,pin);return raw;
 }
 function fn(raw,name){const start=raw.indexOf("def "+name+"(");if(start<0)throw Error(name);const next=raw.indexOf("\ndef ",start+1);const end=next<0?raw.indexOf("\nif __name__",start):next;return raw.slice(start,end<0?raw.length:end);}
 const D=JSON.parse(await whole(I.derivation)),Wraw=await whole(I.workflow_input),W=JSON.parse(Wraw);
 const workflow=await whole(I.workflow),builderRaw=await whole(I.workflow_builder);
 need(D.workflow_input.blob_sha===I.workflow_input.blob_sha&&D.workflow.blob_sha===I.workflow.blob_sha,"complete derivation binds exact operational input and workflow");
 need(W.schema==="heptatorch.current-core.joint-truth79.workflow-input.v1","fixed joint truth input schema");
 need(W.files.length===W.complete_input_files&&W.files.filter(p=>p.path.endsWith(".py")).length===W.complete_python_files
      &&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"complete dependency population and byte sum");
 const paths=W.files.map(p=>p.path);
 need(new Set(paths).size===paths.length&&same(paths,paths.slice().sort()),"complete ordered unique source population");
 for(let start=0;start<W.files.length;start+=16){
  const batch=W.files.slice(start,start+16);
  const results=await Promise.allSettled(batch.map(whole));
  for(let j=0;j<results.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;
   const p=batch[j];need(Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256"&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=1048576,"whole bounded exact runtime pin "+p.path);}
 }
 const registry=new Map(W.files.map(p=>[p.path,p]));
 for(const p of [...Object.values(W.programs),...Object.values(W.inputs),W.parser_derivation])
  need(same(registry.get(p.path),p),"exact declared runtime role "+p.path);
 for(const [key,p]of Object.entries(D.ancestors))await whole(p);
 const JW=JSON.parse(await whole(W.inputs.joint_workflow)),T=JSON.parse(await whole(W.inputs.truth));
 need(same(JW.core_program,W.programs.joint_core)&&same(JW.programs.runner,W.programs.joint_runner)
      &&same(JW.core_input,W.inputs.joint_source)&&same(JW.cold_input,W.inputs.joint_cold)
      &&same(JW.programs.outer,W.programs.outer)&&same(JW.programs.phase_reader,W.programs.phase_reader),"unchanged whole joint execution and admission roles");
 for(const p of JW.files)need(same(registry.get(p.path),p),"every original joint dependency exact "+p.path);
 need(same(W.original_truth_input,W.inputs.truth)&&same(W.original_truth_client14,T.client)&&Object.keys(T.client).length===14,"all original truth14 bytes and input retained");
 for(const p of T.files)need(same(registry.get(p.path),p),"every original truth input exact "+p.path);
 const B=await whole(W.programs.support),worker=await whole(W.programs.worker),runner=await whole(W.programs.controller),emitter=await whole(W.programs.emit);
 need(same(D.new_programs.support,W.programs.support)&&same(D.new_programs.worker,W.programs.worker)
      &&same(D.new_programs.runner,W.programs.controller)&&same(D.new_programs.emit,W.programs.emit),"four new executable identities");
 for(const row of D.preserved_literal_functions){
  const before=await whole(row.before),after=await whole(row.after);
  need(same(H.identity(row.bytes),row.identity)&&before.includes(row.bytes)&&after.includes(row.bytes),"entire original preserved function "+row.name);
 }
 for(const row of [...D.original_native_callbacks,...D.original_reader_functions]){
  const raw=await whole(row.program);
  need(same(H.identity(fn(raw,row.name)),row.complete_function_identity)&&row.function_called_from_unchanged_original_module===true,"complete unmodified original callback "+row.name);
 }
 const originals=D.ancestors,oldNative=await whole(originals.truth_native_adapter),oldReader=await whole(originals.truth_reader),oldJ=await whole(originals.joint_runner);
 need(!B.includes("F.inputs(")&&!worker.includes("F.inputs(")&&!runner.includes("F.inputs(")
      &&!B.includes("F.context("),"no old workflow role or context spoofing");
 for(const [label,fragment]of[
 ["same-job public binding",'context == public'],
 ["whole original source re-read",'source = J.read_source(A, custody, R, root, scope, JW, I)'],
 ["whole original cold re-read",'cold = J.read_cold(A, custody, R, root, scope, JW, I, executable)'],
 ["full saved proof comparison",'A.same(C.decode(source_raw), source) and A.same(C.decode(cold_raw), cold)'],
 ["independent original argv",'intent["argv"] == expected_argv[name]'],
 ["new image selected only after cold",'scope / "two-cold/cold-a/native/heptatorch"'],
 ["original native whole callback",'N.one_case(C, S, H, OWNER, binary, expected["sha256"], output, case)'],
 ["original source function library",'source.run_source(C, F, root, W, own, output)'],
 ["whole original stopped native reader",'proof = E.truth_native(C, root, Tpin, T, directory, suite, owner,'],
 ["full fixed current receipt loop",'E.current_source_receipts(C, root, W, report["all_fixed_inputs_after"], report["workflow_input"])'],
 ["all79 without reduction",'len(rows) == 79 and all(r["status"] == "PASS_NATIVE_TRUTH_OBSERVATION" for r in rows)'],
 ["native observed from returned original case",'report["native_execution_performed"] |= result["native_execution_performed"]'],
 ["original source600/native2040",'for label, seconds in (("source", 600), ("native", 2040))'],
 ["whole stopped duplicate read",'both complete stopped truth outputs reconstruct identically'],
 ["failure revokes qualification",'native_numeric_qualification=False'],
 ["no historical original-four claim",'"original_four_SOURCE33_admission_stages_completed": False']
 ])need((B+"\n"+worker+"\n"+runner).includes(fragment),label);
 const liveStart=fn(oldReader,"read_native").indexOf('    for case in proof["complete_case_readbacks"]:');
 const live=fn(oldReader,"read_native").slice(liveStart,fn(oldReader,"read_native").lastIndexOf("    return proof")).trimEnd();
 need(B.includes(live),"complete original final Owner live/pointer/length condition");
 need(worker.includes('S = F.load(C, root, W["programs"]["suite"], "truth_suite")')
      &&worker.includes('N = F.load(C, root, T["programs"]["native"], "truth_original_native_functions")'),"fixed unchanged suite and original native module invoked");
 need(worker.includes('native_cases_passed=79, truth_operations_passed=395')&&worker.includes('complete_original_and_fresh_native_processes=158'),"complete original truth population");
 const oldEmitter=await whole(originals.original_emitter),ed=D.emitter_derivation.edits[0];
 need(D.emitter_derivation.edits.length===1&&oldEmitter.split(ed.before).length-1===1
      &&oldEmitter.indexOf(ed.before)===ed.offset_bytes,"one exact original emitter selection edit");
 const afterEmitter=oldEmitter.replace(ed.before,ed.after);
 need(afterEmitter.replace(ed.after,ed.before)===oldEmitter&&same(H.identity(afterEmitter),D.emitter_derivation.derived_complete_identity),"whole emitter forward/inverse");
 need(emitter.includes("E.controls(scope)")&&emitter.includes("priority_controls(E, scope)")&&emitter.includes('["index-only", "complete"]'),"original bounded emitter controls plus actual priority control");
 need(emitter.includes("assert E.LIMIT == 2 * 1024 * 1024")&&emitter.includes("assert len(complete) == receipt")&&emitter.includes('receipt["partial_JSON_payload_emitted"] is False'),"unchanged single whole-file2MiB budget and no truncation");
 const cases=JSON.parse(await whole(T.cases)).cases,roles=W.console.roles;
 need(roles.length===W.console.role_count&&new Set(roles.map(x=>x[0])).size===roles.length&&new Set(roles.map(x=>x[1])).size===roles.length,"all unique complete output roles");
 const oldRoles=new Set(JW.console.roles.map(x=>x[0]));
 need(JW.console.roles.length===32&&same(roles.filter(x=>oldRoles.has(x[0])),JW.console.roles),"all original32 roles exact and in original relative order");
 need(cases.length===79&&same(roles.filter(x=>x[0].startsWith("truth-case-")),cases.map(c=>["truth-case-"+c.id,"truth79/native/cases/"+c.id+"/result.json"])),"all original79 complete case reports retained");
 const oldWorkflow=await whole(originals.joint_workflow),build=Function("return "+builderRaw)();
 const template=build(oldWorkflow,W);
 need(template===W.workflow_template&&template.split("@JOINT_TRUTH_INPUT_SHA256@").length===3,"entire deterministic workflow template and two caller substitutions");
 need(template.replaceAll("@JOINT_TRUTH_INPUT_SHA256@",I.workflow_input.sha256)===workflow,"whole final workflow exact reproduction");
 const blocks=s=>[...s.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]*\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.trim().slice(1)));
 const wb=blocks(workflow),ob=blocks(oldWorkflow);
 need(wb.length===2&&same(wb[0],[...paths,W.self_path,W.workflow_path].sort())&&new Set(wb[0]).size===wb[0].length,"exact complete179 current sparse checkout");
 need(same(wb[1],ob[1])&&same(wb[1].slice().sort(),W.retained_files.map(p=>p.path).sort())&&wb[1].length===68,"unchanged full68 retained sparse checkout");
 const step=(s,name)=>{const at=s.indexOf("      - name: "+name+"\n");if(at<0)throw Error(name);const next=s.indexOf("\n      - name:",at+1);return s.slice(at,next<0?s.length:next);};
 need(step(workflow,"Run full recovery SOURCE composition and two original cold builds")===step(oldWorkflow,"Run full recovery SOURCE composition and two original cold builds"),"entire original cold run step byte unchanged");
 need(workflow.includes("  joint-cold:\n")&&workflow.includes("    timeout-minutes: 140\n")
      &&workflow.includes("        timeout-minutes: 50\n")
      &&!/\n    env:\n/.test(workflow),"single original job context and no invalid job runner environment");
 need(workflow.indexOf("id: execution")<workflow.indexOf("id: truth79")&&workflow.indexOf("id: truth79")<workflow.indexOf("Emit one bounded console"),"one same-job source/cold then truth then one bounded emitter");
 need(workflow.includes("always() && steps.current.outcome == 'success'")&&workflow.includes("include-hidden-files: true")&&workflow.includes("compression-level: 0"),"complete success/failure artifact preservation");
 const baseline=I.baseline_tree;
 const targets=[...W.files,I.workflow_input,I.workflow];
 const current=[];
 for(let start=0;start<targets.length;start+=16){
  const batch=targets.slice(start,start+16),results=await Promise.allSettled(batch.map(p=>G.readPath(baseline,p.path)));
  for(let j=0;j<batch.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;
   const pin=batch[j],actual=results[j].value,own=I.new_runtime_paths.includes(pin.path);
   need(own?actual===null:actual&&actual.type==="blob"&&["100644","100755"].includes(actual.mode)&&actual.sha===pin.blob_sha,"fixed baseline target "+pin.path);
   current.push({path:pin.path,expected:pin.blob_sha,before:actual?actual.sha:null,status:own?"NEW_RUNTIME_PATH":"EXACT_EXISTING_DEPENDENCY"});
  }
 }
 const complete=[...pins.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 return {schema:"heptatorch.current-core.joint-truth79.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_INTERFACE_AND_LINEAGE_REVIEW_ONLY",
 checks,checks_passed:checks.length,complete_files:complete,complete_file_count:complete.length,
 complete_file_bytes:complete.reduce((n,p)=>n+p.bytes,0),workflow_input:I.workflow_input,workflow:I.workflow,
 current_tree:baseline,current_paths:current,
 runtime_population:{files:W.complete_input_files,python:W.complete_python_files,bytes:W.full_file_bytes,current_checkout:wb[0].length,retained_checkout:68,console_roles:roles.length,case_roles:79},
 unchanged_original_callbacks:D.original_native_callbacks,unchanged_original_readers:D.original_reader_functions,
 scope:{actual_CPython:false,actual_HIA_compilation:false,actual_native_execution:false,actual_Torch:false,full_PyTorch_qualification:false},
 required_actual_execution:"Unchanged joint recovery+SOURCE+two-cold, then source600/native2040 with all original79/395/158 and full stopped outputs."};
}
