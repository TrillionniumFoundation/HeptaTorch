function buildWorkerRepositoryRepair(H, originals) {
  const OP="continuation/client14_family_identity_v1/";
  const NP="continuation/client14_source_repository_v1/";
  const WF=".github/workflows/hia-i64-expanded-canonical-import-native.yml";
  const need=(ok,msg)=>{if(!ok)throw new Error(msg);};
  const same=(a,b)=>a===b||(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)&&Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k])));
  const pin=(path,raw)=>({path,...H.identity(raw)});
  const copy=x=>JSON.parse(JSON.stringify(x));
  const files={},routes=[],maps=[];
  function whole(path){const r=originals[path];need(r&&typeof r.raw==="string","whole input "+path);need(same(H.identity(r.raw),{blob_sha:r.pin.blob_sha,bytes:r.pin.bytes,sha256:r.pin.sha256}),"whole identity "+path);return r;}
  function literal(beforePath,afterPath,edits){
    const original=whole(beforePath);let raw=original.raw;
    for(const e of edits){const n=raw.split(e.before).length-1;need(n===e.count&&e.count>0,"forward literal "+beforePath);raw=raw.split(e.before).join(e.after);}
    let inverse=raw;for(const e of edits.slice().reverse()){need(inverse.split(e.after).length-1===e.count,"inverse literal "+beforePath);inverse=inverse.split(e.after).join(e.before);}
    need(inverse===original.raw,"full inverse "+beforePath);
    const after=pin(afterPath,raw);files[afterPath]=raw;maps.push({before:original.pin,after});
    routes.push({kind:"complete-literal",before:original.pin,after,edits,complete_forward_equal:true,complete_inverse_equal:true});
    return after;
  }
  function mapped(value,operations,at){
    const found=maps.find(m=>same(value,m.before));if(found){operations.push({path:at,before:copy(value),after:copy(found.after)});return copy(found.after);}
    if(Array.isArray(value))return value.map((v,i)=>mapped(v,operations,at.concat(i)));
    if(value&&typeof value==="object")return Object.fromEntries(Object.entries(value).map(([k,v])=>[k,mapped(v,operations,at.concat(k))]));
    return value;
  }
  function set(o,path,value,operations){let p=o;for(const k of path.slice(0,-1))p=p[k];const k=path.at(-1);if(!same(p[k],value)){operations.push({path,before:copy(p[k]),after:copy(value)});p[k]=value;}}
  function json(beforePath,afterPath,edit){
    const r=whole(beforePath),operations=[];let value=mapped(JSON.parse(r.raw),operations,[]);edit(value,operations);
    const raw=JSON.stringify(value,null,2)+"\n",after=pin(afterPath,raw);let inverse=copy(value);
    for(const op of operations.slice().reverse()){let p=inverse;for(const k of op.path.slice(0,-1))p=p[k];const k=op.path.at(-1);need(same(p[k],op.after),"inverse JSON exact after");p[k]=copy(op.before);}
    need(same(inverse,JSON.parse(r.raw))&&JSON.stringify(inverse,null,2)+"\n"===r.raw,"full JSON inverse "+beforePath);
    files[afterPath]=raw;maps.push({before:r.pin,after});routes.push({kind:"complete-JSON",before:r.pin,after,operations,complete_forward_equal:true,complete_inverse_equal:true});
    return {pin:after,value};
  }
  const workerPins={};
  for(const family of ["scalar","unary","arithmetic"]){
    const name="native_"+family+"_worker.py";
    const oldPrefix=OP+"native/"+family+"/",newPrefix=NP+"native/"+family+"/";
    const depth=family==="unary"?3:2;
    const edits=[
      {before:'PREFIX = "'+oldPrefix+'"',after:'PREFIX = "'+newPrefix+'"',count:1},
      {before:"def source_controls(A, reader):",after:"def source_controls(A, reader, repository):",count:1},
      {before:"    root = Path(__file__).absolute().parents["+depth+"]",
       after:"    root = Path(repository).absolute()\n    A.need(Path(__file__).absolute() == A.relative(root, PREFIX + \""+name+"\"),\n           \"SOURCE caller supplies the exact repository root and fixed complete worker\")",count:1}
    ];
    if(family==="arithmetic"){
      const scalar=maps.find(m=>m.before.path===OP+"native/scalar/native_scalar_worker.py");
      need(!!scalar,"fixed scalar before arithmetic");
      edits.push({before:JSON.stringify(scalar.before,null,4),after:JSON.stringify(scalar.after,null,4),count:1});
    }
    workerPins[family]=literal(oldPrefix+name,newPrefix+name,edits);
  }
  const inputPins={};
  for(const family of ["arithmetic","unary","scalar"]){
    const r=json(OP+"native/"+family+"/native-input.json",NP+"native/"+family+"/native-input.json",(I,ops)=>{
      if(family==="unary"){
        set(I,["native_contract","source_controls"],"source_controls(A, same_loaded_worker_module, repository)",ops);
        set(I,["fixed_checkout_files"],I.fixed_checkout_files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),ops);
        set(I,["fixed_checkout_bytes"],I.fixed_checkout_files.reduce((n,p)=>n+p.bytes,0),ops);
      }else{
        set(I,["execution_contract","source_controls_api"],"source_controls(A,reader,repository)",ops);
        set(I,["files"],I.files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),ops);
        set(I,["whole_file_bytes"],I.files.reduce((n,p)=>n+p.bytes,0),ops);
      }
    });inputPins[family]=r.pin;
  }
  const reader=literal(OP+"native/workflow/read_outputs.py",NP+"native/workflow/read_outputs.py",[
    {before:"        value = worker.source_controls(A, worker)",
     after:"        if family in (\"arithmetic\", \"unary\", \"scalar\"):\n            value = worker.source_controls(A, worker, root)\n        else:\n            value = worker.source_controls(A, worker)",count:1}
  ]);
  const w=json(OP+"native/workflow/workflow-input.json",OP+"native/workflow/workflow-input.json",(W,ops)=>{
    set(W,["files"],W.files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),ops);
    set(W,["full_file_bytes"],W.files.reduce((n,p)=>n+p.bytes,0),ops);
  });
  const oldWF=whole(WF).raw,edits=[];
  for(const m of maps.filter(m=>m.before.path!==m.after.path)){
    const n=oldWF.split(m.before.path).length-1;
    if(n)edits.push({before:m.before.path,after:m.after.path,count:n});
  }
  const oldW=whole(OP+"native/workflow/workflow-input.json").pin;
  const hashes=oldWF.split(oldW.sha256).length-1;need(hashes===4,"original four current workflow SHA sites");
  edits.push({before:oldW.sha256,after:w.pin.sha256,count:hashes});
  const workflow=literal(WF,WF,edits);
  need(w.value.file_count===171&&w.value.python_count===107&&w.value.files.length===171,"unchanged runtime census");
  for(const family of ["arithmetic","unary","scalar"]){
    need(same(w.value.families[family].native.worker,workerPins[family]),"current whole worker "+family);
    need(same(w.value.families[family].native_input,inputPins[family]),"current whole input "+family);
  }
  need(same(w.value.programs.read_outputs,reader),"current whole reader");
  const old=JSON.parse(whole(OP+"native/workflow/workflow-input.json").raw);
  for(const key of ["repair_input","repair_programs","repair_fixed_dependencies","client_source","reference_fixed_dependencies","recovery_input","recovery_programs","recovery_program_files","retained_commit","retained_tree","retained_files","public_context_fields","execution_modes","deadlines_seconds","execution_scope","console","canonical_import_source","import_successor"])
    need(same(old[key],w.value[key]),"unchanged contract "+key);
  for(const family of old.family_order){
    need(same(old.families[family].reference,w.value.families[family].reference),"complete reference unchanged "+family);
    need(same(old.families[family].native.source_expectation,w.value.families[family].native.source_expectation),"complete controls expectation unchanged "+family);
  }
  need(same(old.families.comparison,w.value.families.comparison),"complete comparison unchanged");
  return {schema:"heptatorch.client14.explicit-source-repository.construction.v1",files,pins:Object.entries(files).map(([path,raw])=>pin(path,raw)),routes,mappings:maps,workers:workerPins,inputs:inputPins,reader,workflow_input:w.pin,workflow,input_value:w.value,
    existing_control_populations_unchanged:true,native_run_and_read_APIs_unchanged:true,
    explicit_SOURCE_repository_argument:true,unchanged_runner_bridge_emitter:{runner:old.programs.runner,native_bridge:old.programs.native_bridge,emit:old.programs.emit},
    runtime_count:171,Python_count:107,whole_runtime_bytes:w.value.full_file_bytes,
    actual_CPython:false,actual_HIA:false,actual_Torch:false};
}
