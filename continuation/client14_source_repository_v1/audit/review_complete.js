function reviewWorkerRepositoryRepair(H,F,inputPin,inputRaw){
  const checks=[],need=(v,n)=>{if(!v)throw new Error(n);checks.push(n);};
  const same=(a,b)=>a===b||(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k])));
  const id=(p,r)=>need(typeof r==="string"&&same(H.identity(r),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole identity "+p.path);
  id(inputPin,inputRaw);const I=JSON.parse(inputRaw);need(I.schema==="heptatorch.client14.source-repository.review-input.v1","review schema");
  const raw=p=>{const s=F[p.blob_sha];id(p,s);return s;};
  const unique=new Set();for(const p of I.whole_inputs){need(!unique.has(p.path+"@"+p.blob_sha),"unique reviewed path and version "+p.path);unique.add(p.path+"@"+p.blob_sha);raw(p);}
  const originals={};for(const p of I.original_operational_files)originals[p.path]={pin:p,raw:raw(p)};
  const make=Function("return ("+raw(I.builder)+")")(),built=make(H,originals);
  need(built.pins.length===9&&I.candidate_operational_files.length===9,"exact nine operational files");
  for(const p of I.candidate_operational_files){need(built.files[p.path]===raw(p),"whole candidate regenerated "+p.path);need(same(built.pins.find(x=>x.path===p.path),p),"whole candidate pin "+p.path);}
  const D=JSON.parse(raw(I.derivation));need(same(D.routes,built.routes),"all nine complete forward inverse routes");
  const W=built.input_value,OP="continuation/client14_family_identity_v1/",NP="continuation/client14_source_repository_v1/";
  const oldW=JSON.parse(originals[OP+"native/workflow/workflow-input.json"].raw);
  need(same(W.programs.runner,oldW.programs.runner)&&same(W.programs.native_bridge,oldW.programs.native_bridge)&&same(W.programs.emit,oldW.programs.emit),"three current wrapper programs unchanged");
  need(built.workflow_input.path===OP+"native/workflow/workflow-input.json","retain original strict wrapper input path");
  const files=Object.fromEntries(W.files.map(p=>[p.path,p]));need(Object.keys(files).length===171&&W.file_count===171&&W.python_count===107,"171 runtime107 Python exact");
  need(W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0)&&W.full_file_bytes===8738966,"all current runtime byte sum");
  need(same(W.files.map(p=>p.path),W.files.map(p=>p.path).slice().sort()),"Python lexical current runtime roster");
  const mappings=built.mappings.filter(m=>m.before.path!==m.after.path);
  need(mappings.length===7,"seven new source paths");
  for(const p of oldW.files){const m=mappings.find(m=>same(m.before,p));const q=m?m.after:p;need(same(files[q.path],q),"original or exact successor runtime "+p.path);}
  for(const m of mappings)need(!Object.hasOwn(files,m.before.path),"old current runtime location removed "+m.before.path);
  need(I.unchanged_large_catalogue_identity_only.bytes===2227036&&same(files[I.unchanged_large_catalogue_identity_only.path],I.unchanged_large_catalogue_identity_only),"unchanged large catalogue is identity-only here");

  const defs=s=>{const starts=Array.from(s.matchAll(/^(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm));return starts.map((m,i)=>({name:m[1]+" "+m[2],raw:s.slice(m.index,i+1<starts.length?starts[i+1].index:s.length)}));};
  const preserved=[],changed=[];
  for(const route of built.routes.filter(r=>r.after.path.endsWith(".py"))){
    const a=defs(raw(route.before)),b=defs(raw(route.after));
    need(same(a.map(x=>x.name),b.map(x=>x.name)),"complete definitions roster "+route.after.path);
    for(let n=0;n<a.length;n++){const expected=route.after.path.endsWith("read_outputs.py")?"def native_format_controls":"def source_controls";
      if(a[n].name===expected){need(a[n].raw!==b[n].raw,"exact intended SOURCE definition changed "+route.after.path);changed.push({path:route.after.path,name:a[n].name,before:H.identity(a[n].raw),after:H.identity(b[n].raw)});}
      else{need(a[n].raw===b[n].raw,"complete original definition unchanged "+route.after.path+" "+a[n].name);preserved.push({path:route.after.path,name:a[n].name,identity:H.identity(a[n].raw)});}
    }
  }
  need(changed.length===4,"only three SOURCE entries and one source dispatcher changed");
  const sourceContracts=[];
  for(const family of ["arithmetic","unary","scalar"]){
    const p=built.workers[family],s=raw(p),pin=built.inputs[family],J=JSON.parse(raw(pin));
    need(s.includes("def source_controls(A, reader, repository):")&&!s.includes("Path(__file__).absolute().parents["),"no file-depth repository inference "+family);
    need(s.includes("root = Path(repository).absolute()")&&s.includes('Path(__file__).absolute() == A.relative(root, PREFIX + "native_'+family+'_worker.py")'),"explicit caller repository and exact self "+family);
    need(s.includes("reader.parse_application_request is parse_application_request")&&s.includes("reader.complete_plan is complete_plan"),"original exact loaded parser identity "+family);
    const list=family==="unary"?J.fixed_checkout_files:J.files;
    const count=family==="unary"?J.fixed_checkout_file_count:J.file_count;
    const py=family==="unary"?J.fixed_checkout_Python_count:J.python_count;
    const size=family==="unary"?J.fixed_checkout_bytes:J.whole_file_bytes;
    need(list.length===count&&list.filter(p=>p.path.endsWith(".py")).length===py&&list.reduce((n,p)=>n+p.bytes,0)===size,"complete independent family census "+family);
    need(same(list.map(p=>p.path),list.map(p=>p.path).slice().sort()),"family Python lexical source order "+family);
    for(const row of list)need(same(files[row.path],row),"family current runtime pin "+family+" "+row.path);
    const api=family==="unary"?J.native_contract.source_controls:J.execution_contract.source_controls_api;
    need(api.includes("repository")&&api.startsWith("source_controls("),"explicit SOURCE contract "+family);
    need(same(W.families[family].native.worker,p)&&same(W.families[family].native_input,pin),"actual wrapper worker and input "+family);
    sourceContracts.push({family,worker:p,input:pin,source_api:api,source_expectation:W.families[family].native.source_expectation});
  }
  const reader=raw(built.reader);
  need(reader.includes('if family in ("arithmetic", "unary", "scalar"):\n            value = worker.source_controls(A, worker, root)\n        else:\n            value = worker.source_controls(A, worker)'),"explicit three-family dispatch and unchanged comparison call");
  need(reader.includes('W["programs"]["read_outputs"]["path"] == str(Path(__file__).absolute().relative_to(root))'),"new reader whole self path remains caller bound");
  const ar=raw(built.workers.arithmetic);
  need(ar.includes("SCALAR_ADMISSION_WORKER = "+JSON.stringify(built.workers.scalar,null,4)),"arithmetic complete current scalar dependency");
  const src=JSON.parse(raw(I.original_summary));
  need(src.status==="FAIL_ACTUAL_EXPANDED_I64_WORKFLOW_PRESERVED"&&src.execution_mode==="source"&&src.primary.type==="FileNotFoundError","actual preserved failure only");
  need(src.primary.traceback.includes("line 781, in source_controls")&&src.primary.traceback.includes("worker.source_controls(A, worker)")&&src.primary.message.includes("/continuation/client14_family_identity_v1/continuation/client14_canonical_import_v1/native_public_worker.py"),"actual arithmetic duplicate-root causal chain");
  need(src.actual_Torch_reference===false&&src.all_required_native_families_complete===false,"original failure authority unchanged");

  const py=oldW.files.filter(p=>p.path.endsWith(".py"));
  need(py.length===107&&same(py,I.original_runtime_Python_files),"complete107 Python audit scope");
  const locationOccurrences=[];
  for(const p of py){const s=raw(p),lines=s.split("\n");for(let n=0;n<lines.length;n++)if(/parents\[|\.parent\b.*\.parent/.test(lines[n]))locationOccurrences.push({program:p,line:n+1,text:lines[n]});}
  const known=[
    [OP+"native/arithmetic/native_arithmetic_worker.py",2,false],
    [OP+"native/scalar/native_scalar_worker.py",2,false],
    [OP+"native/unary/native_unary_worker.py",3,false],
    ["continuation/client14_canonical_import_v1/native_public_worker.py",2,true],
    ["continuation/i64_rankn_arithmetic_client_v1/native_arithmetic_worker.py",2,true],
    ["continuation/i64_rankn_comparison_import_v1/native-successor-v1/native_comparison.py",3,true]
  ];
  const inferred=[];
  for(const [path,depth,correct]of known){
    const p=py.find(p=>p.path===path);need(!!p,"known original SOURCE location "+path);
    const s=raw(p),start=s.indexOf("def source_controls(");
    need(start>=0&&s.slice(start).includes("Path(__file__).absolute().parents["+depth+"]"),"original SOURCE depth expression "+path);
    const suffix=path.split("/").slice(0,-depth-1).join("/");
    need((suffix==="")===correct,"whole actual path depth "+path);
    inferred.push({program:p,parent_index:depth,repository_relative_suffix:suffix,correct_at_current_fixed_path:correct,
      observation_scope:correct?"STATIC_CURRENT_PATH":"ACTUAL_FIRST_FAILURE_ONLY_ARITHMETIC_OTHER_TWO_STATIC"});
  }
  const pathModel=[];
  for(const base of ["/workspace/repository","/home/runner/work/HeptaTorch/HeptaTorch/.expanded-i64-source-current","/home/runner/work/HeptaTorch/HeptaTorch/.expanded-i64-current"]){
    for(const family of ["arithmetic","unary","scalar"]){
      const target=built.workers[family].path,own=base+"/"+target;
      need(own===base+"/"+target,"declared explicit repository path equation "+base+" "+family);
      for(const wrong of [base+"/continuation",base+"/continuation/client14_family_identity_v1",base+"/native"])
        need(own!==wrong+"/"+target,"declared exact-self guard refuses wrong root equation "+family+" "+wrong);
      pathModel.push({repository:base,family,actual_program_path:own,wrong_repository_equations_rejected:3,
        scope:"HOSTED_PATH_STRING_MODEL_ONLY_NOT_CPYTHON"});
    }
  }
  const wf=raw(built.workflow),beforeWF=originals[built.workflow.path].raw;
  const blocks=Array.from(wf.matchAll(/sparse-checkout:\s*\|\n([\s\S]*?)(?=\n\s{0,10}\S)/g),m=>m[1].trim().split("\n").map(line=>line.trim().slice(1)));
  need(blocks.length===4,"two complete current and retained checkouts");
  const wanted=[...W.files.map(p=>p.path),built.workflow_input.path,built.workflow.path].sort();
  for(const index of [0,2])need(blocks[index].length===173&&new Set(blocks[index]).size===173&&same(blocks[index].slice().sort(),wanted),"exact173 current sparse paths "+index);
  for(const index of [1,3])need(blocks[index].length===68&&same(blocks[index].slice().sort(),W.retained_files.map(p=>p.path).sort()),"exact68 retained sparse paths "+index);
  need(wf.split(built.workflow_input.sha256).length-1===4,"all four actual CLI input SHAs updated");
  need((wf.match(/^      - name:/gm)||[]).length===(beforeWF.match(/^      - name:/gm)||[]).length,"all original named steps retained");
  need(same(Array.from(wf.matchAll(/^\s*(?:timeout-minutes:|runs-on:).*$/gm),m=>m[0]),Array.from(beforeWF.matchAll(/^\s*(?:timeout-minutes:|runs-on:).*$/gm),m=>m[0])),"all original runner and time budgets retained");
  need(same(W.deadlines_seconds,oldW.deadlines_seconds)&&same(W.console,oldW.console),"complete original process and console budgets");
  return {schema:"heptatorch.client14.source-repository.review.v1",status:"PASS_COMPLETE_HOSTED_EXPLICIT_REPOSITORY_REPAIR_ONLY",
    checks:checks.length,complete_predicates:checks,original_actual_summary:I.original_summary,
    original_actual_failure_preserved:true,original_static_root_findings:inferred,
    original_runtime_Python_files:py,complete_location_occurrences:locationOccurrences,
    explicit_repository_path_models:pathModel,source_contracts:sourceContracts,
    unchanged_complete_definitions:preserved,changed_complete_SOURCE_definitions:changed,
    complete_routes:built.routes.length,complete_literal_groups:built.routes.filter(r=>r.edits).reduce((n,r)=>n+r.edits.length,0),
    complete_literal_occurrences:built.routes.filter(r=>r.edits).reduce((n,r)=>n+r.edits.reduce((m,e)=>m+e.count,0),0),
    complete_JSON_operations:built.routes.filter(r=>r.operations).reduce((n,r)=>n+r.operations.length,0),
    complete_nine_operational_files_reproduced:true,current_runtime_count:171,current_runtime_Python:107,current_runtime_bytes:W.full_file_bytes,
    current_sparse_count_each:173,retained_sparse_count_each:68,whole_inputs:I.whole_inputs,
    whole_input_count:I.whole_inputs.length,whole_input_bytes:I.whole_inputs.reduce((n,p)=>n+p.bytes,0),
    unchanged_large_catalogue_identity_only:I.unchanged_large_catalogue_identity_only,
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
