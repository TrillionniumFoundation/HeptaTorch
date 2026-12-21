function createCurrentDptrWorkflowRunReview(U,G,X) {
 "use strict";
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const need=(ok,msg)=>{if(!ok)throw new Error(msg);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function checkWhole(raw,pin){const got=identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(got[k]===pin[k],"whole review input "+k+" "+pin.blob_sha);return got;}
 function objectsAfter(raw,marker){
  const result=[];let from=0;
  while(true){
   const at=raw.indexOf(marker,from);if(at<0)break;
   const start=at+marker.length;need(raw[start]==="{","fixed JSON dictionary opener");
   let depth=0,quoted=false,escape=false,end=-1;
   for(let i=start;i<raw.length;i++){
    const ch=raw[i];
    if(quoted){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')quoted=false;continue;}
    if(ch==='"'){quoted=true;continue;}
    if(ch==="{")depth++;else if(ch==="}"&&--depth===0){end=i+1;break;}
   }
   need(end>start&&!quoted,"complete fixed JSON dictionary EOF");
   const text=raw.slice(start,end);result.push({complete_raw:text,identity:identity(text),value:JSON.parse(text)});from=end;
  }
  return result;
 }
 async function review(input,readRaw) {
  need(input.schema==="heptatorch.current-runtime-dptr.workflow-run-scripts.review-input.v1","fixed review schema");
  const checks=[],check=(ok,name)=>{need(ok,name);checks.push(name);};
  const calls=[],memo=new Map();
  async function read(pin){
   if(memo.has(pin.blob_sha)){const raw=memo.get(pin.blob_sha);checkWhole(raw,pin);return raw;}
   const raw=await readRaw(pin);checkWhole(raw,pin);memo.set(pin.blob_sha,raw);calls.push({ordinal:calls.length,path:pin.path??null,pin:identity(raw)});return raw;
  }
  const census=JSON.parse(await read(input.census)),gen=JSON.parse(await read(input.generation)),fixed=JSON.parse(await read(input.fixed_generation_input));
  check(gen.status==="PASS_COMPLETE_SOURCE_TRANSFORMATION_ONLY"&&gen.check_count===112,"complete finite generation status and112 checks");
  check(same(input.workflows,census.complete_selected_workflows.map(x=>({path:x.path,...x.pin}))),"same full Root33 SOURCE census pins and order");
  check(input.workflows.length===33&&input.consumer_sources.length===18,"bounded complete33 workflow and18 consumer scope");
  check(input.production.length===7&&gen.production.length===7,"complete seven production afterimages");
  const actual=new Map();
  for(const pin of input.production){
   const raw=await read(pin),row=gen.production.find(p=>p.path===pin.path);
   check(row&&same(row.after,identity(raw))&&row.complete_after===raw,"complete independent afterimage "+pin.path);
   actual.set(pin.path,raw);
  }
  const changedBefore=new Map();
  for(const row of gen.derivations){
   checkWhole(row.complete_before,row.before);
   const after=actual.get(row.path);check(after!==undefined,"derivation has a unique actual production "+row.path);
   let forward=row.complete_before;
   for(const edit of row.edits.slice().sort((a,b)=>b.before_offset-a.before_offset)){
    check(forward.slice(edit.before_offset,edit.before_offset+edit.before.length)===edit.before,"complete forward edit context "+row.path+":"+edit.kind);
    forward=forward.slice(0,edit.before_offset)+edit.after+forward.slice(edit.before_offset+edit.before.length);
   }
   check(forward===after,"whole independently applied forward "+row.path);
   let inverse=after;
   for(const edit of row.edits.slice().sort((a,b)=>b.after_offset-a.after_offset)){
    check(inverse.slice(edit.after_offset,edit.after_offset+edit.after.length)===edit.after,"complete reverse edit context "+row.path+":"+edit.kind);
    inverse=inverse.slice(0,edit.after_offset)+edit.before+inverse.slice(edit.after_offset+edit.after.length);
   }
   check(inverse===row.complete_before,"whole independently applied inverse "+row.path);
   changedBefore.set(row.path,row.complete_before);
  }
  const expectedKinds={
   ".github/workflows/current-runtime.yml":["exact_literal_script_to_same_shell_file:.github/scripts/current-runtime/publish-qualification.sh"],
   ".github/workflows/hia-main3908-dptr-inline-native.yml":["explicit_two_new_script_push_filters","current_checkout_contains_exact_script_directory","exact_literal_script_to_same_shell_file:.github/scripts/main3908-dptr-inline/native-source.sh","exact_literal_script_to_same_shell_file:.github/scripts/main3908-dptr-inline/historical-source.sh"],
   "tests/check_current_runtime_admission.py":["bind_complete_external_summary_and_exact_same_shell_call"],
   "tests/check_current_runtime_admission_controls.py":["actual_fourteen_controls_use_hash_matched_complete_external_fixture"]
  };
  for(const row of gen.derivations)check(same(row.edits.map(e=>e.kind).sort(),expectedKinds[row.path].slice().sort()),"exact edit whitelist "+row.path);
  const workflowRows=[],targetPaths=Object.keys(fixed.before).map(k=>fixed.before[k].path),oldDigests=Object.values(fixed.before).map(p=>p.sha256);
  for(const pin of input.workflows){
   const before=await read(pin),after=actual.get(pin.path)||before;
   const old=X.scan(before),next=X.scan(after);
   check(same(old.jobs.map(j=>j.name),next.jobs.map(j=>j.name)),"job order "+pin.path);
   check(same(old.steps.map(s=>[s.job,s.name,s.id]),next.steps.map(s=>[s.job,s.name,s.id])),"step order "+pin.path);
   check(next.runs.every(r=>(r.kind==="literal"?r.characters:[...r.header].length)<=21000),"all actual run scalars within21000 "+pin.path);
   const hits=targetPaths.map(path=>({path,occurrences:before.split(path).length-1})).filter(x=>x.occurrences);
   if(!actual.has(pin.path))check(hits.length===0&&oldDigests.every(s=>!before.includes(s)),"other selected workflow has no changed-source consumer pin "+pin.path);
   workflowRows.push({path:pin.path,before:identity(before),after:identity(after),steps:next.steps.length,runs:next.runs.length,max_characters:Math.max(...next.runs.map(r=>r.kind==="literal"?r.characters:[...r.header].length),0),changed:actual.has(pin.path),complete_current_source_mentions:hits});
  }
  check(workflowRows.filter(r=>r.changed).length===2,"only two of the33 current workflows changed");
  const current=actual.get(fixed.before.current_runtime.path),dptr=actual.get(fixed.before.dptr.path);
  check(X.scan(current).steps.length===42&&X.scan(dptr).steps.length===18,"original42 and18 actual steps retained");
  for(const [key,after] of [["current_runtime",current],["dptr",dptr]]){
   const before=changedBefore.get(fixed.before[key].path),a=X.scan(after),b=X.scan(before);
   const changedRuns=new Set(gen.scripts.filter(s=>s.source_workflow.path===fixed.before[key].path).map(s=>s.name));
   for(let i=0;i<b.steps.length;i++){
    const old=b.steps[i],now=a.steps[i];
    if(changedRuns.has(old.name)){
     check(before.slice(old.start,old.run.body_start)===after.slice(now.start,now.run.body_start),"exact same step if/env/name/id/shell/cwd prefix "+key+":"+old.name);
    }else if(key==="dptr"&&i===0){
     check(now.raw.replace("            .github/scripts/main3908-dptr-inline\n","")===old.raw,"only current dptr checkout directory added");
    }else check(old.raw===now.raw,"complete unaffected step "+key+":"+i);
   }
  }
  const scriptPins=gen.scripts.map(s=>({path:s.path,pin:s.pin}));
  for(const s of gen.scripts){
   const raw=actual.get(s.path),old=changedBefore.get(s.source_workflow.path);
   const r=X.scan(old).runs.find(x=>x.name===s.name&&x.job===s.job&&x.id===s.id);
   check(raw===r.value,"every byte of original decoded scalar "+s.path);
   check(raw.indexOf("$"+"{{")<0,"no extracted GitHub expression "+s.path);
   const wf=actual.get(s.source_workflow.path),row=X.scan(wf).runs.find(x=>x.name===s.name&&x.job===s.job&&x.id===s.id);
   const expected="printf '%s\\n' '"+identity(raw).sha256+"  ./"+s.path+"' | sha256sum --check --strict\n. \"./"+s.path+"\"\n";
   check(row.value===expected,"same-shell complete script hash check and call "+s.path);
  }
  const primary=objectsAfter(actual.get(".github/scripts/main3908-dptr-inline/native-source.sh"),"pins = ");
  const historical=objectsAfter(actual.get(".github/scripts/main3908-dptr-inline/historical-source.sh"),"pins = ");
  check(primary.length===1&&Object.keys(primary[0].value).length===397,"all397 original current dptr source pins");
  check(historical.length===2&&Object.keys(historical[0].value).length===135&&Object.keys(historical[1].value).length===5,"all135 original historical and five current transport source pins");
  const consumerRows=[],consumers=new Map();
  for(const pin of input.consumer_sources){
   const raw=await read(pin);consumers.set(pin.path,raw);
   check(oldDigests.every(s=>!raw.includes(s)),"identified consumer has no stale full-source pin to four modified paths "+pin.path);
   consumerRows.push({path:pin.path,pin:identity(raw),unchanged:true,changed_source_path_mentions:targetPaths.map(path=>({path,occurrences:raw.split(path).length-1})).filter(x=>x.occurrences)});
  }
  const nativeContract=JSON.parse(consumers.get("tools/current_runtime/main3908_dptr_inline_native_v1/contract.json"));
  const appContract=JSON.parse(consumers.get("tools/current_runtime/main3908_dptr_inline_application_gate_v1/contract.json"));
  for(const map of [nativeContract.base_inputs,nativeContract.local_inputs,nativeContract.repository_inputs,appContract.local_inputs,appContract.complete_repository_inputs]){
   check(map&&targetPaths.every(p=>!Object.prototype.hasOwnProperty.call(map,p)),"actual dptr source-input map does not pin a changed workflow/checker");
  }
  check(nativeContract.workflow_path===fixed.before.dptr.path&&appContract.workflow_path===fixed.before.dptr.path,"same dptr workflow path metadata");
  check(appContract.original_native_workflow.bytes===123970&&appContract.original_application_workflow.bytes===123970
    &&appContract.original_native_workflow.sha256==="d826965d159d4bd882226579c44f3e14bcbf8a36db0a6bf99aa4112d8847fa9a"
    &&same(appContract.original_native_workflow,appContract.original_application_workflow),"explicit historical workflow identities retained, not relabelled current");
  const common=consumers.get("tools/current_runtime/main3908_dptr_inline_native_v1/common.py");
  const windows=consumers.get("tools/current_runtime/main3908_dptr_inline_application_gate_v1/archive_windows.py");
  check(common.includes('for root, name in ((base, "base_inputs"), (HERE, "local_inputs"), (ROOT, "repository_inputs")):')
    &&windows.includes('for name, pin in contract["complete_repository_inputs"].items():')
    &&windows.includes('for name, pin in contract["local_inputs"].items():'),"complete actual dptr source consumers use inspected unchanged maps");
  for(const [path,pin] of Object.entries(primary[0].value)){
   if(consumers.has(path))check(same(U.identity(consumers.get(path)),pin),"actual397 map binds inspected consumer "+path);
  }
  for(const [path,pin]of Object.entries(historical[1].value)){
   if(consumers.has(path))check(same(U.identity(consumers.get(path)),pin),"actualfive transport map binds inspected consumer "+path);
  }
  const checker=actual.get(fixed.before.checker.path),controls=actual.get(fixed.before.controls.path);
  const checkerTail="    expected = {'required_cases_total': total";
  check(checker.slice(checker.indexOf(checkerTail))===changedBefore.get(fixed.before.checker.path).slice(changedBefore.get(fixed.before.checker.path).indexOf(checkerTail)),"all original summary AST refusals and current checker main unchanged");
  const controlTail="        coordinator = checker['load']";
  check(controls.slice(controls.indexOf(controlTail))===changedBefore.get(fixed.before.controls.path).slice(changedBefore.get(fixed.before.controls.path).indexOf(controlTail)),"all fourteen control recipes/rejections and report validation unchanged");
  check(controls.includes("sha(script_raw)")&&controls.includes("'<<SUMMARY'")===false
    &&controls.includes("+ body + 'SUMMARY\\n').encode()"),"each synthetic changed Python body has its own matching full script digest");
  check(checker.includes("inputs.bind(repository / script_path)")&&checker.includes("shell == expected_shell")
    &&checker.includes("step = workflow.split(marker, 1)[1].split('\\n      - ', 1)[0]")
    &&checker.includes("script[len(prefix):-len('SUMMARY\\n')]"),"actual checker binds file, unique correct step, exact hash-call and whole Python body");
  const summary=actual.get(".github/scripts/current-runtime/publish-qualification.sh");
  const match=summary.match(/expected_control_names = \{([\s\S]*?)\}/);need(match,"original control names");
  const names=Array.from(match[1].matchAll(/'([^']+)'/g),m=>m[1]);
  check(names.length===14&&new Set(names).size===14,"fourteen original control identities retained in complete unchanged summary");
  check(summary.includes("'check_current_runtime_admission.py', 'check_current_runtime_admission_controls.py'")
    &&summary.includes("controls['executed_controls'] != 14")&&summary.includes("controls['required_controls'] != 14"),"summary still requires exact original control counts and both current physical sources");
  return {
   schema:"heptatorch.current-runtime-dptr.workflow-run-scripts.source-review.v1",
   status:"PASS_FINITE_SOURCE_REVIEW_NOT_CPYTHON_OR_ACTIONS_EXECUTION",check_count:checks.length,complete_checks:checks,
   read_count:calls.length,complete_read_identities:calls,
   generation:input.generation,workflows:workflowRows,consumer_sources:consumerRows,
   production:input.production,complete_original_script_pins:scriptPins,
   complete_original_control_names:names,
   original_dptr_source_maps:{current397:primary[0].identity,historical135:historical[0].identity,transport5:historical[1].identity},
   actual_AST_controls_executed:false,shell_or_Python_executed:false,native_or_Torch_executed:false,
   numerical_counts_or_qualification_changed:false,old_actual_scopes_reclassified:false,
   source_map_inspection_scope:"Complete33 selected workflows and18 identified current consumer/dependency files, not every repository historical source.",
   original_physical_numeric_lexemes_reencoded:false,
   original_source_bytes_preserved_in_generation:true
  };
 }
 return Object.freeze({review});
}
