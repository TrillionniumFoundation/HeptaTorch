const FIXED={
  "production": [
    {
      "path": "tests/public_tensor_f64_sub_v1/cases.py",
      "blob_sha": "0732d659b178b2a60dfc8e4bfab8a174a848a7e0",
      "bytes": 15801,
      "sha256": "b7bd4587815083c00a06ec6019e46b98f22bce8e014a4de22c70413df7bda165"
    },
    {
      "path": "tests/public_tensor_f64_sub_v1/common.py",
      "blob_sha": "a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37",
      "bytes": 23631,
      "sha256": "08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"
    },
    {
      "path": "tests/public_tensor_f64_sub_v1/worker.py",
      "blob_sha": "b3aa211d72e06f768e9d5ceffa43a22c3e44d302",
      "bytes": 8763,
      "sha256": "322370b76631528c4706e6bd0376c90a9e6388938c6842882ee69b0eca216882"
    },
    {
      "path": "tests/public_tensor_f64_sub_v1/readback.py",
      "blob_sha": "78e1228e35047954bb602df2af3f604f8433680f",
      "bytes": 16101,
      "sha256": "b0a769959cf5abdcb81d1a950d76362f3f5006ba89ece696d778ed274afda322"
    },
    {
      "path": "tests/public_tensor_f64_sub_v1/run.py",
      "blob_sha": "27f0824d595ea6551215d5d45d669cc3de2c62a6",
      "bytes": 11569,
      "sha256": "7d133f8dc960b5df065ecb84619cc03b88ecf803224ca0734066d1bf23634520"
    },
    {
      "path": "tests/public_tensor_f64_sub_v1/check_source.py",
      "blob_sha": "c5f02d903839d39019b4954c9f3c0145cd4cb9b3",
      "bytes": 25133,
      "sha256": "7b4c5884113148cc6999ee690f926203a21965b30bbdaf85187ae1d3f694845f"
    }
  ],
  "component": {
    "path": "tools/current_runtime/main3908_f64_sub_ad_v1/component.json",
    "blob_sha": "cd1cb0e33b6ac898bd43c072846ae65db486b068",
    "bytes": 186106,
    "sha256": "ec1117f567c5b7f28b7864bbdfdf16befcfd173257741bca951d908c7e8fe633"
  },
  "population_plan": {
    "path": "tools/current_runtime/main3908_f64_sub_ad_v1/cases.json",
    "blob_sha": "74ad84b8cbb1bcbe9759a63980243e4cea5594e2",
    "bytes": 11321,
    "sha256": "a48349547749048ec84c638eec7c4c7bf870392c2e6c53780c9368cf2c045c3d"
  },
  "original_module_roles": {
    "actions": {
      "path": "tests/public_tensor_cumsum_typed_training3997_v1/actions.py",
      "blob_sha": "6c1c710250eb29446056601833b440ed34c25930",
      "bytes": 17951,
      "sha256": "2e1f79886a97895ffa8ba3b7d8e75e12303bfbea100b9cc8fa6c9d5ae3525336"
    },
    "backends": {
      "path": "tests/public_tensor_training_main3908_v1/backends.py",
      "blob_sha": "eef9d1878b10bb85f46a5a50c39bcdad197311ab",
      "bytes": 12635,
      "sha256": "ca5f9612c2b12dc55390967d5f7dc7aa5d1f9974d8a4ce106e0087203fa8180c"
    },
    "private_reference": {
      "path": "tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py",
      "blob_sha": "ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66",
      "bytes": 6860,
      "sha256": "de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"
    },
    "old_readback": {
      "path": "tests/public_tensor_training_main3908_v1/readback.py",
      "blob_sha": "4e1d61475b5ab985d2840a793b6ba233bd69472f",
      "bytes": 47240,
      "sha256": "177221285ce8f6588d4ad225581c821ba4e4e78c23726fedcddb8f0b5a2c1a81"
    },
    "records": {
      "path": "tests/public_tensor_cumsum_typed_training3997_v1/records.py",
      "blob_sha": "eb797560625d00906a39addcb7cb2dbcc8cdd052",
      "bytes": 6687,
      "sha256": "2826906410d4e908172e00401f9cbcab277598ebcbfd5d735fbf991a6990b16b"
    },
    "resources": {
      "path": "tests/main3908_cumsum_autograd_f32_v1/public/resources.py",
      "blob_sha": "c3179323a55bef8827de4c5f767e456ef294700d",
      "bytes": 782,
      "sha256": "751d455f4b1994b53784273272aeb13f9adc8c1d54a380e482be60bd6be193d8"
    },
    "supervisor": {
      "path": "tests/current_runtime_process.py",
      "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
      "bytes": 9586,
      "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    "image": {
      "path": "tests/public_tensor_cumsum_typed_training3997_v1/image.py",
      "blob_sha": "bc90cbc14f74e7f2efc86b66887fa6a2e14a1c79",
      "bytes": 16932,
      "sha256": "71cd0077334c658943e7d9941f7df2a2aed9a660d2eaff89841fd9d28781f7cb"
    }
  },
  "function_successor": {
    "path": "tools/current_runtime/main3908_f64_sub_one_sided_v1/component.json",
    "blob_sha": "fb303923f73a38ce1d8b566a8cbd8b3c2711afa0",
    "bytes": 237355,
    "sha256": "6f7b28ec1f982cc3a21ba62e2c6b7736d5255a6f0ec793f5ac6689817d65ab0b"
  }
};
function validateF64Sub12FunctionSuccessor(component,successor,H,need){
  function same(a,b){
    function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
    return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  }
  const names=["binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"];
  const successorNames=["binary","f64binaryad_node_valid","f64binaryad_backward"];
  need(component&&component.schema==="heptatorch.f64-sub.complete-component.v1"
       &&Number.isInteger(component.added_functions)&&component.added_functions===0,
       "complete original zero-addition subtraction component");
  need(Array.isArray(component.complete_replacements)
       &&same(component.complete_replacements.map(x=>x.name),names),"four complete original function obligations");
  need(successor&&successor.schema==="heptatorch.f64-sub-one-sided.complete-function-component.v1"
       &&Array.isArray(successor.added_functions)&&successor.added_functions.length===0
       &&same(successor.changed_functions,successorNames),"only the three fixed independent successors");
  need(Array.isArray(successor.complete_replacements)
       &&same(successor.complete_replacements.map(x=>x.name),successorNames),"complete unique successor order");
  const old=Object.fromEntries(component.complete_replacements.map(x=>[x.name,x]));
  const newer=Object.fromEntries(successor.complete_replacements.map(x=>[x.name,x]));
  const current=[];let totalEdits=0;
  function body(text,name,pin){
    need(typeof text==="string"&&/^[\x00-\x7f]*$/.test(text)&&text.startsWith("fn "+name+"(")
         &&text.endsWith("\nend\n")&&same(H.identity(text),pin),"complete function and identity "+name);
  }
  for(const name of names){
    const original=old[name],before=original.complete_after;
    body(before,name,original.after_identity);
    let after,afterIdentity;
    if(!(name in newer)){
      const saved=successor.unchanged_saved_check;
      need(name==="f64binaryad_saved_check"&&saved.complete_body===before
           &&same(saved.identity,original.after_identity),"fourth Saved checker entirely unchanged");
      after=before;afterIdentity=original.after_identity;
    }else{
      const row=newer[name];
      need(row.complete_before===before&&row.complete_inverse===before
           &&same(row.before_identity,original.after_identity),"whole successor before and inverse equal original "+name);
      after=row.complete_after;afterIdentity=row.after_identity;body(after,name,afterIdentity);
      need(Array.isArray(row.literal_edits)&&row.literal_edits.length===({binary:2,f64binaryad_node_valid:2,f64binaryad_backward:3})[name],
           "exact per-function edit population "+name);
      let forward=before;
      for(const edit of row.literal_edits){
        const left=edit.before,right=edit.after;
        need(typeof left==="string"&&typeof right==="string"&&left.length>0&&right.length>0
             &&forward.split(left).length-1===1,"unique complete forward edit "+name);
        forward=forward.replace(left,()=>right);
      }
      need(forward===after,"all complete ordered edits produce current body "+name);
      let inverse=after;
      for(const edit of [...row.literal_edits].reverse()){
        need(inverse.split(edit.after).length-1===1,"unique complete inverse edit "+name);
        inverse=inverse.replace(edit.after,()=>edit.before);
      }
      need(inverse===row.complete_inverse&&inverse===before,"all inverse edits restore original body "+name);
      totalEdits+=row.literal_edits.length;
    }
    current.push({name,complete_current:after,current_identity:afterIdentity,original_identity:original.after_identity});
  }
  need(totalEdits===7,"exactly seven complete successor edits");
  return current;
}
function buildF64Sub12Diagnostic(input,bodies,H){
  const checks=[],reads=[];
  function need(ok,name){if(!ok)throw Error("sub12 diagnostic declaration: "+name);checks.push(name);}
  function same(a,b){
    function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
    return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  }
  function triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function pair(p){return {bytes:p.bytes,sha256:p.sha256};}
  function pathok(p){return typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.split("/").some(x=>x===""||x==="."||x==="..");}
  function read(pin){
    need(pin&&pathok(pin.path)&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete physical input pin "+(pin&&pin.path));
    const raw=bodies[pin.path];need(typeof raw==="string"&&same(H.identity(raw),triple(pin)),"whole input "+pin.path);
    reads.push(pin);return raw;
  }
  need(input.schema==="heptatorch.f64-sub.diagnostic-builder-input.v1","exact input schema");
  need(/^[0-9a-f]{40}$/.test(input.source_publication_commit),"actual published source commit supplied");
  need(same(Object.keys(input.roles).sort(),["binding","native","public","source","typed"]),"exact five late-bound declaration roles");
  need(Array.isArray(input.units)&&input.units.length>=2&&input.units.length<=4,"only actual complete provider units, not a source aggregate");
  for(const pin of FIXED.production)read(pin);
  const component=JSON.parse(read(FIXED.component)),plan=JSON.parse(read(FIXED.population_plan));
  const successor=JSON.parse(read(FIXED.function_successor));
  const current_functions=validateF64Sub12FunctionSuccessor(component,successor,H,need);
  const P=JSON.parse(read(input.roles.public)),S=JSON.parse(read(input.roles.source));
  const N=JSON.parse(read(input.roles.native)),T=JSON.parse(read(input.roles.typed)),B=JSON.parse(read(input.roles.binding));
  need(component.added_functions===0&&component.complete_replacements.length===4&&plan.population===12&&plan.native_comparisons_planned===24,"unchanged frozen sub component and twelve-case plan");
  need(same(P.candidate_source,S.source)&&same(N.candidate_source,S.source),"one exact new candidate source");
  need(same(P.source_contract,input.roles.source)&&same(P.native_contract,input.roles.native)&&same(N.source_contract,input.roles.source),"whole public/native/source declaration chain");
  need(P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null&&P.old_image_qualification_transferred===false,"public template grants no execution or inherited qualification");
  need(N.native_execution_enabled===false&&N.actual_source_qualification===null,"whole immutable disabled native template");
  need(P.native_template.path!==input.roles.native.path&&same(triple(P.native_template),triple(input.roles.native)),"separate immutable package template carries the exact native bytes");
  need(T.schema==="heptatorch.cumsum-typed3997.gate-source-contract.v1"&&T.actual_native_qualification===null&&T.actual_Torch_qualification===null&&T.current_image_binding===null&&T.old_image_qualification_transferred===false,"original typed gate remains SOURCE declaration only");
  need(same(T.population,{legacy30:30,typed92:92,F64_new:80,F32_new:12,expected_refusals:4})&&T.combined_population.cases===126&&T.combined_population.total_comparisons===252&&T.combined_population.fresh_supervised_processes===10,"original126 population retained");
  need(same(T.timeouts,{source:600,native:600,reference:600}),"unchanged process time limits");
  for(const [role,pin] of Object.entries(FIXED.original_module_roles))need(same(T.module_roles[role],pin),"complete unchanged original module "+role);
  need(same(T.required_current_image.source_contract,input.roles.source)&&same(T.required_current_image.native_contract,input.roles.native)&&same(T.required_current_image.source,S.source),"typed current image declarations join the exact new source");
  need(B.schema==="heptatorch.cumsum-typed3997.exact-image-binding.v1"&&B.status==="EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION"&&B.old_image_qualification_transferred===false,"exact typed binding is not an observed qualification");
  need(same(B.source_contract,input.roles.source)&&same(B.native_contract,input.roles.native)&&same(B.public_contract,input.roles.public)&&B.source_publication_commit===input.source_publication_commit,"whole final binding and real publication identity");
  need(same(B.required_HIA_bodies,T.required_HIA_bodies),"all original cumsum function obligations preserved");
  need(S.complete_counts.core_functions===4005&&S.complete_counts.objects===64&&S.complete_counts.external_calls<32768&&S.qualification_only_counts.external_calls<32768,"original core count, complete objects and main/probe hard bound");
  need(S.limits.strict_external_calls===32768&&S.limits.stack_bytes===8388608&&S.limits.stack_path_bytes===8384512&&S.limits.stack_reserve_bytes===4096,"all original strict stack/call limits");
  const units=input.units.map(pin=>{
    need(S.complete_units.some(row=>same(row,pin)),"exact full provider from current64 roster "+pin.name);
    const raw=read(pin);need(/^[\x00-\x7f]*$/.test(raw),"ASCII HIA byte offsets "+pin.name);
    return {pin,raw};
  });
  const required=current_functions.map(row=>{
    const matches=[];
    for(const u of units){
      const at=u.raw.indexOf(row.complete_current);
      if(at>=0){need(u.raw.indexOf(row.complete_current,at+1)<0,"unique complete afterimage "+row.name);matches.push({unit:u.pin,start:at,end:at+row.complete_current.length});}
    }
    need(matches.length===1,"actual provider contains exactly one whole subtraction function "+row.name);
    return {name:row.name,...matches[0],function:H.identity(row.complete_current),original_function:row.original_identity};
  });
  need(new Set(required.map(x=>x.name)).size===4&&new Set(units.map(x=>x.pin.path)).size===units.length&&units.every(u=>required.some(x=>x.unit.path===u.pin.path)),"no repeated or unused provider");
  const production=Object.fromEntries(FIXED.production.map(p=>[p.path,p]));
  const basis={};
  function add(p){need(!basis[p.path]||same(basis[p.path],p),"one exact source identity "+p.path);basis[p.path]=p;}
  for(const p of [input.roles.public,input.roles.source,input.roles.typed,input.roles.binding,P.native_template,FIXED.component,FIXED.function_successor,FIXED.population_plan,...input.units])add(p);
  need(!(input.roles.native.path in basis)&&!(input.roles.native.path in production)&&!(input.roles.native.path in T.basis_files)&&!(input.roles.native.path in T.production_files),"canonical mutable current native contract excluded from every immutable source set");
  const byname=Object.fromEntries(FIXED.production.map(p=>[p.path.split("/").pop(),p]));
  const D={
    schema:"heptatorch.f64-sub.actual-diagnostic.v1",status:"BOUND_SOURCE_NOT_EXECUTED",
    pending_image:false,actual_native_qualification:null,actual_Torch_qualification:null,
    population:12,comparisons:24,processes:4,timeouts:T.timeouts,original126_replaced:false,
    full_PyTorch_qualification:false,source_publication_commit:input.source_publication_commit,
    public_installation_contract:input.roles.public,source_contract:input.roles.source,
    native_contract:input.roles.native,native_template:P.native_template,candidate_source:S.source,
    typed_gate_contract:input.roles.typed,image_binding:input.roles.binding,
    component:FIXED.component,function_successor:FIXED.function_successor,
    function_bridge:{"schema":"heptatorch.f64-sub.original-function-bridge.v1","original_functions":4,"successor_functions":3,"literal_edits":7,"unchanged_saved_check":true},
    population_plan:FIXED.population_plan,required_functions:required,
    production_files:production,basis_files:basis,
    module_roles:{sub:byname["cases.py"],readback:byname["readback.py"],worker:byname["worker.py"],
                  run:byname["run.py"],check_source:byname["check_source.py"],common:byname["common.py"]},
    original_module_roles:FIXED.original_module_roles,
    process_order:["SOURCE","sub12-reference","sub12-a","sub12-b"],
    output_status:"PASS_FINITE_F64_SUB12_TWO_COLD_FIXED_REFERENCE",
    output_contract:{report:"report.json",custody:"custody.json",complete_source:"source/report.json",
      complete_observations_before_equality:"comparisons/complete24-before-equality.json",
      original_process_receipts:"processes/",whole_owner_and_case_data:"sub12/",
      comparison_receipts:"comparisons/sub12/",complete_readbacks:"readback/"},
    boundaries:{both_tracked:true,dtype:4,rank_min:0,rank_max:4,max_numel:256,
      exact_same_shape:true,alpha:1,old_populations_unchanged:true,
      source_models_are_not_numeric_qualification:true,reference_custody_checks:11,
      original_owner_reader_and_bytewise_comparison:true}
  };
  const raw=JSON.stringify(D,null,2)+"\n";
  return {schema:"heptatorch.f64-sub.diagnostic-builder-result.v1",status:"GENERATED_BOUND_SOURCE_ONLY",
    diagnostic:{path:"tools/public_tensor_f64_sub_v1/diagnostic.json",...H.identity(raw)},
    complete_diagnostic_utf8:raw,complete_inputs:reads,checks,check_count:checks.length,
    actual_CPython:false,actual_native:false,actual_Torch:false};
}
