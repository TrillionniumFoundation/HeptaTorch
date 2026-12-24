
async function reviewBackwardInputsOracle(IO,H,I){
 const checks=[],facts=[],cache=new Map();
 const need=(ok,name)=>{if(!ok)throw Error(name);checks.push(name);};
 const same=(a,b)=>{if(typeof a!==typeof b)return false;if(a===null||b===null)return a===b;
  if(typeof a!=="object")return a===b;if(Array.isArray(a)!==Array.isArray(b))return false;
  if(Array.isArray(a))return a.length===b.length&&a.every((v,i)=>same(v,b[i]));
  const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));};
 const pinOK=p=>p&&typeof p.path==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)
  &&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);
 async function read(p){
  need(pinOK(p),"complete typed descriptor "+p.path);
  const key=p.path+":"+p.blob_sha;
  if(cache.has(key))return cache.get(key);
  const raw=await IO.read(p),got=H.identity(raw);
  need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,"whole three identities "+p.path);
  cache.set(key,raw);facts.push(p);return raw;
 }
 const wm=JSON.parse(await read(I.wheel_transport));
 const partResults=await Promise.allSettled(wm.parts.map(p=>IO.read(p)));
 need(partResults.every(x=>x.status==="fulfilled"),"all four original wheel parts whole-read");
 for(let i=0;i<wm.parts.length;i++){
  const p=wm.parts[i],raw=partResults[i].value;
  need(pinOK(p)&&same(H.identity(raw),Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]))),
    "whole typed original wheel part "+p.path);
  cache.set(p.path+":"+p.blob_sha,raw);facts.push(p);
 }
 const wheel=partResults.map(x=>x.value).join("");
 need(same(H.identity(wheel),Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,wm.logical_original[k]]))),
  "complete original wheel manifest exact ordered concatenation");
 cache.set(wm.logical_original.path+":"+wm.logical_original.blob_sha,wheel);facts.push(wm.logical_original);
 const D=JSON.parse(await read(I.derivation)),W=JSON.parse(await read(I.workflow_input));
 need(D.schema==="heptatorch.public-backward-inputs.oracle-complete-derivation.v1","complete derivation schema");
 need(D.status==="SOURCE_DERIVATION_ONLY_ACTUAL_PENDING","construction is explicitly not actual execution");
 for(const field of ["actual_CPython","actual_Torch","actual_HIA","native_numeric_qualification","full_PyTorch_qualification"])
  need(D[field]===false,"no construction qualification "+field);
 need(D.routes.length===4,"four complete literal routes");
 let groups=0,occurrences=0;
 for(const route of D.routes){
  const before=await read(route.before),after=await read(route.after);
  let forward=before;
  for(const e of route.edits){
   need(typeof e.before==="string"&&typeof e.after==="string"&&e.before&&e.after&&e.before!==e.after
       &&Number.isSafeInteger(e.occurrences)&&e.occurrences>0,"exact nonempty literal shape "+route.name);
   need(forward.split(e.before).length-1===e.occurrences,"exact declared forward count "+route.name+":"+groups);
   forward=forward.split(e.before).join(e.after);groups++;occurrences+=e.occurrences;
  }
  need(forward===after,"complete forward bytes "+route.name);
  for(const e of [...route.edits].reverse()){
   need(forward.split(e.after).length-1===e.occurrences,"exact declared inverse count "+route.name);
   forward=forward.split(e.after).join(e.before);
  }
  need(forward===before,"complete inverse bytes "+route.name);
 }
 function fn(raw,name){
  const at=raw.indexOf("\ndef "+name+"(");need(at>=0,"whole function exists "+name);
  let end=raw.indexOf("\ndef ",at+2);if(end<0)end=raw.indexOf("\nif __name__",at+2);
  return raw.slice(at+1,end<0?raw.length:end).replace(/\n+$/,"\n");
 }
 const oldRunner=await read(D.runner.before),runner=await read(D.runner.after);
 need(D.runner.complete_inherited_functions.length===4,"four complete original controller helpers");
 for(const row of D.runner.complete_inherited_functions){
  need(fn(oldRunner,row.name)===row.whole_body&&fn(runner,row.name)===row.whole_body
      &&same(H.identity(row.whole_body),row.identity),"unchanged complete original function "+row.name);
 }
 need(W.schema==="heptatorch.public-backward-inputs.oracle-workflow-input.v1","exact workflow schema");
 need(W.files.length===W.file_count&&W.file_count===34&&W.python_count===26,"exact34 runtime /26 Python census");
 const paths=W.files.map(p=>p.path);
 need(new Set(paths).size===34&&same([...paths].sort(),paths),"exact unique sorted full runtime paths");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===26
   &&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"full runtime byte and Python populations");
 for(const pin of W.files)await read(pin);
 const by=Object.fromEntries(W.files.map(p=>[p.path,p]));
 for(const pin of Object.values(W.programs))need(same(by[pin.path],pin),"program is a full runtime member "+pin.path);
 need(same(W.programs.runner,D.runner.after)&&same(W.programs.preflight,D.workflow.preflight)
   &&same(D.workflow.input,I.workflow_input)&&same(D.workflow.after,I.workflow),"exact all caller program bindings");
 const RI=JSON.parse(await read(W.reference_input)),ref=await read(W.reference_program);
 need(same(by[W.reference_input.path],W.reference_input)&&same(by[W.reference_program.path],W.reference_program),
  "current complete reference input and producer physically in this runtime");
 need(same(RI.programs.reference,W.reference_program)&&Object.keys(RI.dependencies).length===19,
  "same producer and all19 private dependency roles");
 for(const p of [RI.parent_reference,RI.cases,RI.layout_custody,...Object.values(RI.dependencies),...Object.values(RI.terminal_contract)])
  need(same(by[p.path],p),"complete transitive reference dependency "+p.path);
 need(same(RI.dependencies.utilities,W.programs.utilities)&&same(RI.dependencies.supervisor,W.programs.supervisor),
  "same original utilities and supervisor");
 need(RI.case_count===35&&RI.backward_attempts===48&&RI.reference_children===1&&RI.child_deadline_seconds===600,
  "actual35 cases48 attempts one child original600 deadline");
 need(RI.supported_dtypes.length===1&&RI.supported_dtypes[0]===0&&RI.maximum_targets===2,
  "explicit finite F32 two-target scope");
 const originalRef=await read(D.original_terminal_controls_from);
 need(fn(ref,"terminal_contract_source")===fn(originalRef,"terminal_contract_source"),
  "complete original16 terminal-contract controls unchanged");
 need(ref.includes('"timed_out" not in returned')&&!ref.includes('returned["timed_out"] is False'),
  "exact real supervisor absence contract with no default");
 need(W.reference_only===true&&W.actual_HIA_allowed===false&&W.native_numeric_qualification===false
   &&W.full_PyTorch_qualification===false,"no HIA or numeric qualification in reference-only workflow");
 need(same(W.phase_deadlines_seconds,{reference_source:600,reference_prepare:2040,actual_reference:2040}),
  "all original bounded stage deadlines");
 need(same(W.public_context_fields,["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB",
  "GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP"]),"exact public10 context fields");
 const preflight=await read(W.programs.preflight),emit=await read(W.programs.emit);
 need(preflight.includes('compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)')
   &&preflight.includes('W["file_count"] == 34')&&preflight.includes('W["python_count"] == 26'),
  "actual whole stdlib compile preflight count and operation");
 need(runner.includes('preflight["complete_runtime_file_count"] == W["file_count"] == 34')
   &&runner.includes('files=34, compiled=26, failures=0')
   &&runner.includes('and A.same(row["fact"], custody.files[str(root / row["pin"]["path"])]),'),
  "complete preflight actual facts and output mapping");
 need(runner.includes('FA,fcustody,RI,froot,parent,K,supervisor,bodies=F.bootstrap('),
  "actual reference bootstrap eight-field return");
 need(runner.includes('F.read_complete_reference(str(root),str(root / ip["path"]),ip["sha256"],')
    &&runner.includes('str(scope / "private-reference"),scope / "reference")'),
  "real five-argument stopped reference reader");
 need(runner.indexOf('phase("reference-source"')<runner.indexOf('cache.run_source(')
   &&runner.indexOf('cache.run_source(')<runner.indexOf('phase("reference-prepare"')
   &&runner.indexOf('phase("reference-prepare"')<runner.indexOf('phase("actual-reference"'),
  "complete SOURCE/cache before fixed preparation and one reference parent");
 need(runner.includes('reference=keep("reference",read_reference(')
   &&runner.includes('and A.same(read_reference(A,custody,F,root,scope,W),reference)')
   &&runner.includes('report["actual_Torch"]=None'),"whole stopped re-read and unknown execution preservation");
 const roles=W.console.roles;
 need(roles.length===71&&new Set(roles.map(r=>r[0])).size===71&&new Set(roles.map(r=>r[1])).size===71,
  "71 unique complete output roles");
 need(roles.filter(r=>/^reference-case-\d\d$/.test(r[0])).length===35,"all35 complete actual case originals retained");
 need(W.console.one_shared_budget_bytes===2097152&&emit.includes("len(roles) == 71")
   &&emit.includes("E.controls(scope)")&&emit.includes("E.emit_complete_or_index"),
  "original emitter controls and shared2MiB complete-or-index path");
 const generator=await read(D.workflow.program),wf=await read(I.workflow);
 need(Function(generator)()(I.workflow_input,W,preflight)===wf,"complete workflow regenerated byte-for-byte");
 const match=wf.match(/<<'PY'\n([\s\S]*?)          PY\n/);
 need(!!match&&match[1].split("\n").slice(0,-1).map(s=>s.slice(10)).join("\n")+"\n"===preflight,
  "whole exact preflight source embedded before project entry");
 const sparse=wf.match(/          sparse-checkout: \|\n((?:            .+\n)+)/);
 need(!!sparse,"one exact checkout block");
 const checkout=sparse[1].trimEnd().split("\n").map(s=>s.slice(12));
 need(same(checkout,[...new Set([I.workflow.path,I.workflow_input.path,...paths])].sort())&&checkout.length===36,
  "all36 exact checkout paths no missing runtime dependency");
 need((wf.match(/      - name: /g)||[]).length===6&&wf.includes("runs-on: ubuntu-24.04")
   &&!wf.includes("schedule:")&&wf.includes("cancel-in-progress: false"),"one bounded x86 job six steps no schedule");
 need(wf.split(I.workflow_input.sha256).length-1===3,"all three workflow input hash calls current");
 need(wf.includes("include-hidden-files: true")&&wf.includes("if: ${{ always()")
   &&wf.includes("compression-level: 0"),"always full original artifact and hidden files retained");
 return {schema:"heptatorch.public-backward-inputs.oracle-hosted-review.v1",
  status:"PASS_COMPLETE_HOSTED_BINDING_REPLAY_ONLY",checks,check_count:checks.length,
  whole_files:facts,whole_file_count:facts.length,whole_file_bytes:facts.reduce((n,p)=>n+p.bytes,0),
  literal_routes:4,literal_groups:groups,literal_occurrences:occurrences,
  runtime_files:34,runtime_python:26,runtime_bytes:W.full_file_bytes,current_checkout:36,console_roles:71,
  cases:35,backward_attempts:48,reference_children:1,source_child_deadline:600,private_child_deadline:600,
  actual_CPython:false,actual_Torch:false,actual_HIA:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
return reviewBackwardInputsOracle;
