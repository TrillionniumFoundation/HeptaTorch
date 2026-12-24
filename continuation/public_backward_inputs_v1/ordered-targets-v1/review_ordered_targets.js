return async function review(IO, H, input) {
  const facts=new Map(), checks=[];
  function need(ok,name,details={}) { if(!ok) throw Error(name); checks.push({name,...details}); }
  function same(a,b) {
    if(typeof a!==typeof b||a===null||b===null)return a===b;
    if(typeof a!=="object")return a===b;
    if(Array.isArray(a)!==Array.isArray(b))return false;
    if(Array.isArray(a))return a.length===b.length&&a.every((x,i)=>same(x,b[i]));
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
  }
  async function read(pin) {
    const raw=await IO.read(pin), actual=H.identity(raw);
    need(actual.blob_sha===pin.blob_sha&&actual.bytes===pin.bytes&&actual.sha256===pin.sha256,
         "complete original file and all three identities",{path:pin.path,identity:actual});
    const prior=facts.get(pin.blob_sha); need(!prior||prior.raw===raw,"stable whole repeated read",{path:pin.path});
    facts.set(pin.blob_sha,{pin,raw}); return raw;
  }
  function section(raw,name) {
    const re=new RegExp("^(?:class|def) "+name+"[(:]","m"),m=re.exec(raw);
    need(!!m,"one complete top-level section",{name});
    const tail=raw.slice(m.index),n=/\n(?:class|def) [A-Za-z_][A-Za-z_0-9]*[(:]/.exec(tail);
    return n?tail.slice(0,n.index+1):tail;
  }
  const D=JSON.parse(await read(input.derivation)),I=JSON.parse(await read(input.input));
  need(D.routes.length===5,"five complete derivation routes");
  const routes=[];
  for(const row of D.routes) {
    const before=await read(row.before),after=await read(row.after);let current=before;
    if(row.kind==="complete_literals") {
      for(const e of row.edits) {
        need(Number.isSafeInteger(e.count)&&e.count>0&&typeof e.old==="string"&&typeof e.new==="string"&&e.old&&e.new&&e.old!==e.new,
             "strict positive exact literal count and unequal nonempty text",{route:row.name});
        need(current.split(e.old).length-1===e.count,"every complete forward occurrence",{route:row.name});
        current=current.split(e.old).join(e.new);
      }
      need(current===after,"entire forward program bytes",{route:row.name});
      for(const e of [...row.edits].reverse()) {
        need(current.split(e.new).length-1===e.count,"every complete inverse occurrence",{route:row.name});
        current=current.split(e.new).join(e.old);
      }
      need(current===before,"entire inverse program bytes",{route:row.name});
    } else {
      need(row.kind==="complete_json_fields","only complete declared JSON derivation");
      let value=JSON.parse(before);
      need(JSON.stringify(value,null,2)+"\n"===before,"exact original JSON serialization");
      for(const op of row.operations) {
        need(Object.hasOwn(value,op.key)===op.before_present&&(!op.before_present||same(value[op.key],op.before)),
             "complete original JSON field",{route:row.name,key:op.key});
        if(op.after_present)value[op.key]=op.after;else delete value[op.key];
      }
      need(JSON.stringify(value,null,2)+"\n"===after,"complete JSON forward bytes",{route:row.name});
      for(const op of [...row.operations].reverse()){
        need(Object.hasOwn(value,op.key)===op.after_present&&(!op.after_present||same(value[op.key],op.after)),
             "complete successor JSON field",{route:row.name,key:op.key});
        if(op.before_present)value[op.key]=op.before;else delete value[op.key];
      }
      need(JSON.stringify(value,null,2)+"\n"===before,"complete JSON inverse bytes",{route:row.name});
    }
    routes.push({name:row.name,before:row.before,after:row.after,complete_forward:true,complete_inverse:true});
  }
  const oldI=JSON.parse(await read(D.routes[4].before));
  for(const key of ["joint","none_client","function_packet","function_packet_schema","final_manifest_source",
                   "expected_manifest","expected_runtime","new_unit_sources","runtime_counts","external_source_calls",
                   "future_original46_objects","changed_existing_units","new_unit","new_case_program","original_None_case_program"])
    need(same(I[key],oldI[key]),"unchanged complete source or original plan field",{key});
  need(I.fixed_dependencies.length===147&&I.file_count===147,"exact147 fixed runtime files");
  const names=I.fixed_dependencies.map(p=>p.path);
  need(new Set(names).size===147&&same(names,[...names].sort()),"unique Python-sorted fixed paths");
  let py=0,bytes=0;const bodies=new Map();
  for(const pin of I.fixed_dependencies) { const raw=await read(pin); bodies.set(pin.path,raw);py+=Number(pin.path.endsWith(".py"));bytes+=pin.bytes; }
  need(py===80&&I.python_count===80&&bytes===7614108&&I.complete_file_bytes===bytes,"complete fixed Python/file census");
  const JI=JSON.parse(bodies.get(I.joint.input.path)),NI=JSON.parse(bodies.get(I.none_client.input.path));
  const pins=new Map();
  for(const pin of [...Object.values(I.programs),I.joint.program,I.joint.input,I.none_client.program,I.none_client.input,
                    I.function_packet,I.final_manifest_source,I.client_delta,I.final_tensor,I.predecessor_controls,
                    I.predecessor_tensor,I.new_case_program,I.original_None_case_program,...Object.values(I.new_unit_sources),
                    ...JI.fixed_dependencies,...NI.files]) {
    const prior=pins.get(pin.path);
    need(!prior||same(prior,pin),"no mixed identity in complete two-ancestor closure",{path:pin.path});
    pins.set(pin.path,pin);
  }
  need(same(I.fixed_dependencies,[...pins.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)),
       "exact complete ancestor/runtime closure");
  const tensor=bodies.get(I.final_tensor.path),previous=bodies.get(I.predecessor_tensor.path);
  const delta=JSON.parse(bodies.get(I.client_delta.path));
  need(tensor.replace(delta.ordered_target_edit.new,delta.ordered_target_edit.old)===previous,
       "single complete ordered-target production inverse");
  need(delta.ordered_target_edit.new.includes("for target in selected:")&&delta.ordered_target_edit.new.includes("target.retain_grad()"),
       "original public native retain called in exact selection order");
  for(const name of ["backward","retain_grad","retains_grad"]) {
    function method(raw,n) { const at=raw.indexOf("    def "+n+"(");need(at>=0,"complete Tensor method",{name:n});
      const next=raw.indexOf("\n    def ",at+1);return raw.slice(at,next<0?raw.length:next); }
    need(method(tensor,name)===method(previous,name),"original complete Tensor method preserved",{name});
  }
  for(const [name,pin] of Object.entries(I.expected_client14))
    need(name==="heptatorch/_tensor.py"?same(pin,H.identity(tensor)):same(pin,oldI.expected_client14[name]),
         "complete final14 identities, thirteen original modules unchanged",{name});
  const controls=bodies.get(I.programs.controls.path),oldControls=bodies.get(I.predecessor_controls.path);
  for(const name of ["params","typed_functions","complete_hia_controls"])
    need(section(controls,name)===section(oldControls,name),"whole original HIA SOURCE checker preserved",{name});
  const apply=bodies.get(I.programs.apply.path),oldApply=await read(D.routes[2].before);
  for(const name of ["verify_candidate","run","read_source_report","Custody","put_report","derive_units","checked_delta"])
    need(section(apply,name)===section(oldApply,name),"whole original execution/read/guard function unchanged",{name});
  need(controls.includes("previous_controls.input_controls(package)")&&controls.includes("original64, input_semantic_projection(observations)")
       &&controls.includes("ordered_target_population=12")&&controls.includes("ordering_mutant_total=3"),
       "full original64, successor64, ordered12 and three new mutation gates retained");
  const evidence=JSON.parse(await read(input.evidence)),actual=JSON.parse(await read(evidence.original_actual_reference));
  const census={};let total=0;
  for(const row of actual.cases)for(const step of row.steps){total++;census[step.request.kind]=(census[step.request.kind]||0)+1;}
  need(actual.cases.length===35&&total===57&&census["backward-inputs"]===48
       &&actual.observed_successes===41&&actual.observed_released_errors===2
       &&actual.observed_Saved_version_errors===3&&actual.observed_requires_grad_errors===2,
       "complete actual fixed reference35/48 and all57 steps");
  need(actual.cases[32].steps[0].retains_grad.p===true&&actual.cases[33].steps[0].retains_grad.p===false
       &&actual.cases[34].steps[0].retains_grad.v===true,
       "actual ordered retain prefix distinguishes both refusals and unused nonleaf");
  need(I.file_count+1+84+170===402,"new actual source custody exact402 distinct path domain");
  return {schema:"heptatorch.public-backward-inputs.ordered-target-hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_DERIVATION_ONLY",checks,check_count:checks.length,complete_routes:routes,
    whole_files:[...facts.values()].map(({pin})=>pin),whole_file_count:facts.size,
    whole_bytes:[...facts.values()].reduce((n,x)=>n+x.pin.bytes,0),
    original_actual_Torch_reference35_observed:true,
    candidate_actual_CPython:false,candidate_actual_native_HIA:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false};
};
