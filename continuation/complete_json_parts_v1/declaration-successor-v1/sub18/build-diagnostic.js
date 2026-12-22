const FIXED={
  "production": [
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/cases.py",
      "blob_sha": "552c8ada9975e2beae7cb313bac19683da39c2f7",
      "bytes": 20125,
      "sha256": "8b9f3521e2953e533113b49ceeb80797ec19e516b91ac8fdd62cdc3955c8aea1"
    },
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/common.py",
      "blob_sha": "5c18fdd2fa585642ccce7757545cd98acbd1161d",
      "bytes": 18541,
      "sha256": "c9a7533b51bbb5e847a5226be2b53dd6327f24cf816c7276c93e031a75575262"
    },
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/worker.py",
      "blob_sha": "83e08f4c38ae152796b8d0e867d0a3fedce07274",
      "bytes": 8773,
      "sha256": "bf46d8c15d6080f91fdc56b498188d28a7fff7c319d30b498a8c8e2ec61d012b"
    },
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/readback.py",
      "blob_sha": "6f2a1fc72e35186ee82918359e3e8f3d222eebf9",
      "bytes": 16217,
      "sha256": "3e5197ffc316b05416bde00c470a0526ebec0daa40f8d65a6e856d609dfa6829"
    },
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/run.py",
      "blob_sha": "4bb50d3f13f48868d13db60f9c38b55b52dae7e5",
      "bytes": 12516,
      "sha256": "913dd09799c1284f3ff9ab017682a4ab801eef3aa6ac10d2e462fd4f54360ea3"
    },
    {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/check_source.py",
      "blob_sha": "93f4e0cabb7e6dceed5fb489e749e3bbde648b52",
      "bytes": 22498,
      "sha256": "175afc559bd4ccd3c5d11cc7d6a015ce37a5f3a44050c6f80292bdb6f4b465ce"
    }
  ],
  "component": {
    "path": "tools/current_runtime/main3908_f64_sub_one_sided_v1/component.json",
    "blob_sha": "fb303923f73a38ce1d8b566a8cbd8b3c2711afa0",
    "bytes": 237355,
    "sha256": "6f7b28ec1f982cc3a21ba62e2c6b7736d5255a6f0ec793f5ac6689817d65ab0b"
  },
  "population_plan": {
    "path": "tests/public_tensor_f64_sub_one_sided_v1/cases.json",
    "blob_sha": "a3fcffe4346a16cac728f6819a5cbd6a20908d9c",
    "bytes": 23742,
    "sha256": "79250897fcae2ff3a1b09ef1f99013894504ebe75c7f67ea0b6274231a3df9ce"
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
  }
};
function buildF64Sub18OneSidedDiagnostic(input,bodies,H){
  const checks=[],reads=[];
  function need(ok,name){if(!ok)throw Error("sub18 diagnostic declaration: "+name);checks.push(name);}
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
  need(input.schema==="heptatorch.f64-sub-one-sided.diagnostic-builder-input.v1","exact input schema");
  need(/^[0-9a-f]{40}$/.test(input.source_publication_commit),"actual published source commit supplied");
  need(same(Object.keys(input.roles).sort(),["binding","native","public","source","typed"]),"exact five late-bound declaration roles");
  need(Array.isArray(input.units)&&input.units.length>=2&&input.units.length<=4,"only actual complete provider units, not a source aggregate");
  for(const pin of FIXED.production)read(pin);
  const component=JSON.parse(read(FIXED.component)),plan=JSON.parse(read(FIXED.population_plan));
  const P=JSON.parse(read(input.roles.public)),S=JSON.parse(read(input.roles.source));
  const N=JSON.parse(read(input.roles.native)),T=JSON.parse(read(input.roles.typed)),B=JSON.parse(read(input.roles.binding));
  need(Array.isArray(component.added_functions)&&component.added_functions.length===0&&component.complete_replacements.length===3&&component.schema==="heptatorch.f64-sub-one-sided.complete-function-component.v1"&&plan.population===18&&plan.native_comparisons_planned===36,"whole frozen three-function one-sided component and eighteen-case plan");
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
  need(same(component.changed_functions,["binary","f64binaryad_node_valid","f64binaryad_backward"])&&component.scope.operation===2&&component.scope.dtype===4&&component.scope.equal_shape===true&&component.scope.broadcast===false&&component.scope.rank_min===0&&component.scope.rank_max===4&&component.scope.numel_max===256,"exact finite one-sided HIA selector");
  need(same(component.scope.new_captured_requires,[[1,0],[0,1]])&&component.scope.tracking_flags_not_mutated===true&&component.scope.prior_dual_tracked_preserved===true&&component.scope.unchanged_add_and_multiply===true,"no change to prior operators or tracking flags");
  const units=input.units.map(pin=>{
    need(S.complete_units.some(row=>same(row,pin)),"exact full provider from current64 roster "+pin.name);
    const raw=read(pin);need(/^[\x00-\x7f]*$/.test(raw),"ASCII HIA byte offsets "+pin.name);
    return {pin,raw};
  });
  const required=component.complete_replacements.map(row=>{
    const matches=[];
    for(const u of units){
      const at=u.raw.indexOf(row.complete_after);
      if(at>=0){need(u.raw.indexOf(row.complete_after,at+1)<0,"unique complete afterimage "+row.name);matches.push({unit:u.pin,start:at,end:at+row.complete_after.length});}
    }
    need(matches.length===1,"actual provider contains exactly one whole subtraction function "+row.name);
    return {name:row.name,...matches[0],function:H.identity(row.complete_after)};
  });
  need(new Set(required.map(x=>x.name)).size===3&&new Set(units.map(x=>x.pin.path)).size===units.length&&units.every(u=>required.some(x=>x.unit.path===u.pin.path)),"no repeated or unused provider");
  const savedBody=component.unchanged_saved_check.complete_body,savedMatches=[];
  for(const u of units){const at=u.raw.indexOf(savedBody);if(at>=0){need(u.raw.indexOf(savedBody,at+1)<0,"unique whole unchanged Saved selector");savedMatches.push({name:"f64binaryad_saved_check",unit:u.pin,start:at,end:at+savedBody.length,function:H.identity(savedBody)});}}
  need(savedMatches.length===1&&same(savedMatches[0].function,component.unchanged_saved_check.identity),"one exact complete unchanged Saved selector in the actual new image");
  const production=Object.fromEntries(FIXED.production.map(p=>[p.path,p]));
  const basis={};
  function add(p){need(!basis[p.path]||same(basis[p.path],p),"one exact source identity "+p.path);basis[p.path]=p;}
  for(const p of [input.roles.public,input.roles.source,input.roles.typed,input.roles.binding,P.native_template,FIXED.component,FIXED.population_plan,...input.units])add(p);
  need(!(input.roles.native.path in basis)&&!(input.roles.native.path in production)&&!(input.roles.native.path in T.basis_files)&&!(input.roles.native.path in T.production_files),"canonical mutable current native contract excluded from every immutable source set");
  const byname=Object.fromEntries(FIXED.production.map(p=>[p.path.split("/").pop(),p]));
  const D={
    schema:"heptatorch.f64-sub-one-sided.actual-diagnostic.v1",status:"BOUND_SOURCE_NOT_EXECUTED",
    pending_image:false,actual_native_qualification:null,actual_Torch_qualification:null,
    population:18,comparisons:36,processes:4,timeouts:T.timeouts,original126_replaced:false,original_sub12_replaced:false,
    full_PyTorch_qualification:false,source_publication_commit:input.source_publication_commit,
    public_installation_contract:input.roles.public,source_contract:input.roles.source,
    native_contract:input.roles.native,native_template:P.native_template,candidate_source:S.source,
    typed_gate_contract:input.roles.typed,image_binding:input.roles.binding,
    component:FIXED.component,population_plan:FIXED.population_plan,required_functions:required,
    unchanged_saved_check:savedMatches[0],
    production_files:production,basis_files:basis,
    module_roles:{sub:byname["cases.py"],readback:byname["readback.py"],worker:byname["worker.py"],
                  run:byname["run.py"],check_source:byname["check_source.py"],common:byname["common.py"]},
    original_module_roles:FIXED.original_module_roles,
    process_order:["SOURCE","sub18-reference","sub18-a","sub18-b"],
    output_status:"PASS_FINITE_F64_SUB18_TWO_COLD_FIXED_REFERENCE",
    output_contract:{report:"report.json",custody:"custody.json",complete_source:"source/report.json",
      complete_observations_before_equality:"comparisons/complete36-before-equality.json",
      original_process_receipts:"processes/",whole_owner_and_case_data:"sub18/",
      comparison_receipts:"comparisons/sub18/",complete_readbacks:"readback/"},
    boundaries:{exactly_one_tracked:true,constant_gradient_must_be_null:true,dtype:4,rank_min:0,rank_max:4,max_numel:256,
      exact_same_shape:true,no_broadcasting:true,alpha:1,old_populations_unchanged:true,
      explicit_seed_only:true,per_backend:plan.per_backend,
      source_models_are_not_numeric_qualification:true,reference_custody_checks:11,
      original_owner_reader_and_bytewise_comparison:true}
  };
  const raw=JSON.stringify(D,null,2)+"\n";
  return {schema:"heptatorch.f64-sub-one-sided.diagnostic-builder-result.v1",status:"GENERATED_BOUND_SOURCE_ONLY",
    diagnostic:{path:"tools/public_tensor_f64_sub_one_sided_v1/diagnostic.json",...H.identity(raw)},
    complete_diagnostic_utf8:raw,complete_inputs:reads,checks,check_count:checks.length,
    actual_CPython:false,actual_native:false,actual_Torch:false};
}
