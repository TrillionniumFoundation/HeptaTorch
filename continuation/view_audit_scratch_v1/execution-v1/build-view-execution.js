function buildF64ViewNumericsExecution(input, bodies, H) {
  const checks=[];
  function need(x,label){checks.push({label,passed:!!x});if(!x)throw Error(label);}
  function canonical(x){if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";
    if(x&&typeof x==="object")return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
    return JSON.stringify(x);}
  function equal(a,b){return canonical(a)===canonical(b);}
  const fixed={
  "diagnostic": {
    "path": "tests/public_tensor_f64_view_numerics_v1/diagnostic.py",
    "blob_sha": "b66bca4319147f60b60f1120c3ff6e0153dc8cf0",
    "bytes": 31323,
    "sha256": "6b280f127dfe36ce957fc7bb64fb4bf046cd90018f905fb249f4df1095ece3c0"
  },
  "reference_profile": {
    "path": "tests/public_tensor_f64_view_numerics_v1/reference_profile.py",
    "blob_sha": "a0aea65d91b60d8109b7e0f89420b50015b1a7e8",
    "bytes": 5745,
    "sha256": "71dd31d052965241e1592a181482ac631d7950be0b7ab145a7ca6e1315a0205e"
  },
  "population": {
    "path": "tests/public_tensor_f64_view_numerics_v1/cases.json",
    "blob_sha": "69f0e6ca370135b441bfb29fc0111f5fa5cf96e3",
    "bytes": 6907,
    "sha256": "3591cf7c0868951c7f2f9e308cf779c5912cd58a43518804075390cb313d8427"
  },
  "view_component": {
    "path": "tools/current_runtime/main3908_f64_view44_v1/function-component-inline.json",
    "blob_sha": "e092e560ae71b3f69c3926116b01edfa9c4dbcd7",
    "bytes": 48869,
    "sha256": "ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767"
  },
  "view_body": {
    "path": "tools/current_runtime/main3908_f64_view44_v1/view.hepta",
    "blob_sha": "1118dfea1a06e5b870b406ad3b4dc35070f50b06",
    "bytes": 5525,
    "sha256": "d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330"
  },
  "scalar_observers_contract": {
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/observers-contract.json",
    "blob_sha": "6b50d11f4d122c5ccdab1d8a251bc02b5c6facf8",
    "bytes": 12979,
    "sha256": "550fb492455aabd118600fec7c1f4e37f2022f96c164ba69326dbe177e54f3c3"
  },
  "worker": {
    "path": "tests/public_tensor_f64_view_numerics_v1/view_worker.py",
    "blob_sha": "71f6b6ef0bae1207fede09e5b822935c824162c4",
    "bytes": 23583,
    "sha256": "4ec662e1a199f78ab72d356ca7f9a3c1ed6675c61f496d111c4d38b7d17b29f8"
  },
  "supervisor": {
    "path": "tests/public_tensor_f64_view_numerics_v1/view_run.py",
    "blob_sha": "5a9e16331e5b65db7114a3a639807df5eb3d7689",
    "bytes": 39208,
    "sha256": "dd397af44089e3200459b2c245e866868d8818bb9c2b510d59d86b5307c64cc9"
  }
};
  const dynamic=["public_contract","scalar_execution","native_template","source_contract","actual_view_unit"];
  const roles=[...Object.keys(fixed),...dynamic].sort();
  need(input&&input.schema==="heptatorch.f64-view.nonzero-five.execution-builder-input.v1",
       "explicit finite declaration input");
  need(input.roles&&equal(Object.keys(input.roles).sort(),roles)
       &&bodies&&equal(Object.keys(bodies).sort(),roles),"all exact thirteen whole physical source roles");
  need(typeof input.source_publication_commit==="string"&&/^[0-9a-f]{40}$/.test(input.source_publication_commit),
       "explicit actual source publication commit from the caller");
  for(const [role,pin] of Object.entries(input.roles)){
    need(pin&&typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.includes("\\")
      &&pin.path.split("/").every(p=>p&&p!=="."&&p!=="..")
      &&typeof bodies[role]==="string","complete source/pin for "+role);
    const got=H.identity(bodies[role]);
    need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,
         "whole Git/bytes/SHA identity for "+role);
    if(fixed[role])need(equal(pin,fixed[role]),"unchanged exact source role "+role);
  }
  const P=JSON.parse(bodies.public_contract),E=JSON.parse(bodies.scalar_execution),
        N=JSON.parse(bodies.native_template),S=JSON.parse(bodies.source_contract),
        O=JSON.parse(bodies.scalar_observers_contract),K=JSON.parse(bodies.view_component),
        population=JSON.parse(bodies.population);
  need(P.schema==="heptatorch.training-unified.source-contract.v1"&&P.native_execution_enabled===false
    &&P.actual_native_qualification===null&&P.actual_Torch_qualification===null
    &&P.old_image_qualification_transferred===false,"SOURCE public contract never grants actual admission");
  need(E.schema==="heptatorch.f64-mse.scalar61.execution-source.v1"
    &&E.status==="SOURCE_ONLY_ACTUAL_SCALAR61_PENDING"&&E.actual_native_qualified===false
    &&E.actual_Torch_qualified===false&&E.old_populations_replaced===false
    &&E.process_seconds===600,"the independent original scalar61 authority");
  need(equal(E.public_installation_contract,input.roles.public_contract)
    &&equal(E.candidate_source,P.candidate_source)&&equal(E.native_contract,P.native_contract)
    &&equal(E.runtime_profile,P.f64_mse_scalar_broadcast)
    &&equal(E.basis_files.observer_contract,input.roles.scalar_observers_contract),
    "current whole public/scalar/source/native/profile binding");
  need(P.candidate_source&&Number.isInteger(P.candidate_source.bytes)&&P.candidate_source.bytes>0
    &&typeof P.candidate_source.sha256==="string"&&/^[0-9a-f]{64}$/.test(P.candidate_source.sha256)
    &&equal(P.candidate_source,S.source)&&equal(N.candidate_source,S.source),
    "non-null exact new source shared by immutable SOURCE and native template");
  need(equal(N.source_contract,input.roles.source_contract)
    &&S.native_execution_enabled===false&&Array.isArray(S.complete_units)&&S.complete_units.length===64,
    "the actual native template binds this exact all64 immutable SOURCE contract");
  const ni=P.installed_package["heptatorch/profiles/training-native-source-contract.json"],
        np=input.roles.native_template;
  need(["blob_sha","bytes","sha256"].every(k=>np[k]===ni[k]&&np[k]===P.native_contract[k])
    &&np.path!==P.native_contract.path
    &&equal(P.production_files[np.path]||P.basis_files[np.path],np)
    &&!Object.hasOwn(P.production_files,P.native_contract.path)
    &&!Object.hasOwn(P.basis_files,P.native_contract.path),
    "complete immutable installed native alias; never read in-place active canonical contract");
  const installation=E.basis_files.installation_common;
  need(installation.path==="tests/public_tensor_training_f64_mse_reductions_v1/installation_common.py"
    &&equal(P.production_files[installation.path]||P.basis_files[installation.path],installation),
    "actual current installation common, not a predecessor hard-coded root");
  need(E.runtime_profile.source&&equal(E.runtime_profile.source,S.source)
    &&E.runtime_profile.schema==="heptatorch.f64-mse.scalar-broadcast-profile.v1"
    &&equal(E.runtime_profile.function_component,O.function_component),
    "original scalar arithmetic profile rebound to the actual view image");
  const unitPin=input.roles.actual_view_unit;
  need(S.complete_units.filter(p=>["path","blob_sha","bytes","sha256"].every(k=>p[k]===unitPin[k])).length===1,
    "one whole actual current unit with its authoritative all64 SOURCE pin");
  need(K.schema==="heptatorch.f64-opcode17-kind44.function-component.v2"
    &&K.replacements.length===1&&K.replacements[0].name==="view"
    &&K.additions.length===0&&K.moves.length===0
    &&K.replacements[0].after===bodies.view_body,
    "the fixed exact inline view constructor and preserved fallback component");
  const unit=bodies.actual_view_unit,body=bodies.view_body,at=unit.indexOf(body);
  need(at>=0&&unit.indexOf(body,at+1)<0
    &&unit.split("\n").filter(line=>line.startsWith("fn view(")).length===1,
    "whole actual inline view body appears exactly once; old images reject");
  const start=H.utf8(unit.slice(0,at)).length,end=start+H.utf8(body).length;
  need(population.schema==="heptatorch.f64-view.nonzero-five.population.v1"
    &&population.case_count===5&&population.comparisons===10
    &&population.actual_reference_results_included===false&&population.actual_native_results_included===false
    &&population.old_populations_replaced===false
    &&H.sha256(H.utf8(canonical(population)))==="6b488919a0e1982a0c883b124b33544a65b1525828660cb6f20c6b76252a0122",
    "all five fixed inputs, exact word lexemes and independent ten comparisons");
  const D={
    schema:"heptatorch.f64-view.nonzero-five.execution-source.v1",
    status:"SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING",
    numeric_qualified:false,full_PyTorch_qualified:false,included_in_core61:false,
    old_populations_replaced:false,old_image_qualification_transferred:false,
    public_installation_contract:input.roles.public_contract,
    parent_scalar_execution:input.roles.scalar_execution,
    observers_contract:input.roles.scalar_observers_contract,
    source_publication_commit:input.source_publication_commit,
    candidate_source:P.candidate_source,native_contract:P.native_contract,runtime_profile:E.runtime_profile,
    counts:population.counts,process_seconds:600,
    production_files:{worker:input.roles.worker,supervisor:input.roles.supervisor},
    basis_files:{diagnostic:input.roles.diagnostic,reference_profile:input.roles.reference_profile,
      population:input.roles.population,view_component:input.roles.view_component,
      view_body:input.roles.view_body,view_source_contract:input.roles.source_contract,
      view_unit:input.roles.actual_view_unit,native_template:input.roles.native_template},
    actual_view_body:{name:"view",start,end,whole_body:input.roles.view_body},
    terminal_statuses:["MATCH_OBSERVED_DIAGNOSTIC_ONLY","SEMANTIC_DIFFERENCE_OBSERVED"],
    interpretation:"Complete finite observations and exact comparison; neither status grants full PyTorch qualification. Source/process/custody/Owner/cleanup failures remain errors.",
    preserved_populations:{original135:true,typed126:true,originalMSE21:true,shared1:true,
      reductions19:true,scalar61:true,none_executed_by_this_diagnostic:true},
    actual_CPython:false,actual_native:false,actual_Torch:false};
  const raw=JSON.stringify(D,null,2)+"\n",pin={path:"tools/public_tensor_f64_view_numerics_v1/execution.json",...H.identity(raw)};
  const argv=["python3","-B",input.roles.supervisor.path,"--contract-sha256",input.roles.public_contract.sha256,
    "--execution-sha256",input.roles.scalar_execution.sha256,"--diagnostic-sha256",pin.sha256,
    "--installation","<absolute installation.json>","--build","<absolute build directory>",
    "--dtype-runtime","<absolute admitted dtype runtime>","--repository","<absolute active native repository>",
    "--reference-python","<absolute fixed private reference Python>","--output","<fresh disjoint view5 directory>"];
  const interfaceMap={schema:"heptatorch.f64-view.nonzero-five.integration-interface.v1",
    status:"SOURCE_COMPLETE_ACTUAL_VIEW_DIAGNOSTIC_PENDING",diagnostic_contract:pin,
    public_installation_contract:input.roles.public_contract,parent_scalar_execution:input.roles.scalar_execution,
    production_files:{...D.production_files,...D.basis_files},counts:D.counts,
    command_tokens:argv,process_seconds:600,source_root:"Immutable same-commit frontend checkout containing exact public and scalar source contracts.",
    active_repository:"The actual native source repository; the installed immutable template is used for three-field activation inversion.",
    prerequisite:"Actual same-image native gate and complete public installation; original scalar61 must be correctly source-bound but is not numerically replaced or executed by this diagnostic.",
    output_files:["report.json","custody.json","population-results/view-nonzero-five.json",
      "processes/view-nonzero-five/{a,b,reference}/**","view-nonzero-five/{a,b,reference}/**"],
    terminal_statuses:D.terminal_statuses,body_binding:D.actual_view_body,
    numeric_qualified:false,full_PyTorch_qualified:false,old_populations_replaced:false};
  return{schema:"heptatorch.f64-view.nonzero-five.complete-declaration-build.v1",
    status:"PASS_SOURCE_BINDING_ONLY",complete_checks:checks,checks:checks.length,
    diagnostic:{pin,complete_raw:raw},
    integration_interface:{complete_raw:JSON.stringify(interfaceMap,null,2)+"\n",value:interfaceMap},
    complete_inputs:input.roles,source_publication_commit:input.source_publication_commit,
    actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
}
