function buildView44CombinedWorkflow(input, bodies, H) {
  const FIXED = {
  "parent_workflow": {
    "path": ".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml",
    "blob_sha": "55776fe6548f5ca6b3556b5278f99e47a785211e",
    "bytes": 143408,
    "sha256": "3f0a37860b9655200a00fe720172d3d640b2479f58f77ccf8bfbd442dd571a3f"
  },
  "parent_inputs": {
    "path": "tools/public_tensor_training4005_workflow_v1/downstream-inputs.json",
    "blob_sha": "9d17b83e1d8f1a24002f8da6828b8b58efce90a1",
    "bytes": 98395,
    "sha256": "0f174108b06bfaca2d65de2dddf293e64148dfffe67fcd4ea31d832286e5bd82"
  },
  "parent_public_contract": {
    "blob_sha": "ebd68363c97240fe714bf376aee670ea227e620a",
    "bytes": 98469,
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/contract.json",
    "sha256": "33d68cf6f6232de5d91ed91dece7f47a67659ea047abb037362099db54ea1e06"
  },
  "parent_execution_contract": {
    "blob_sha": "4ff923230c001a75d07f46a58856222af20f9c6e",
    "bytes": 168813,
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json",
    "sha256": "b59a9aad286bb7aa53a370e589359fa100e08149c7f22ed7031fa837d231a9a7"
  },
  "parent_typed_contract": {
    "blob_sha": "734fd6d58c91fbb0f194307a80169994374db658",
    "bytes": 32863,
    "path": "tools/public_tensor_cumsum_typed_training3997_v1/contract.json",
    "sha256": "03ad63af023e82ebccd89e45ab7ab0169ed6e6f22e062cd2d67dcac7166716cc"
  },
  "parent_reductions19": {
    "blob_sha": "62413863b5123fede171960f1c307254e7cd24af",
    "bytes": 8104,
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json",
    "sha256": "a978df37285ad51a3aaedb9de122ca94f01e9805981b49d7cae1b28de56bfe74"
  },
  "parent_scalar61": {
    "blob_sha": "9b90a1b4a8a0accc88c9820208bc434477b3619d",
    "bytes": 11088,
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json",
    "sha256": "6d25561571a326ad8a3d9951378d88a7444f252cac71911959a7bab2faa79ddb"
  },
  "parent_source_native_map": {
    "blob_sha": "9d85c663d6ae73a620fec212081139393af7bada",
    "bytes": 25311,
    "path": "continuation/f64_mse_scalar_broadcast_v1/source-native-v1/source-native-consumer-map.json",
    "sha256": "5be2e875d06d748554c695a2b23fd31850c9f7a3cc38bc4d5112de70d0799dfe"
  },
  "parent_workspace_config": {
    "blob_sha": "d34ab19f1431370731cf552e8fe51f078a90e1ce",
    "bytes": 12805,
    "path": "tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/toolchain-workspace-contract.json",
    "sha256": "c2cb04f550049394eebc9053056288273bec86b257ae25812539ede281d840f5"
  },
  "parent_workspace_activation": {
    "blob_sha": "075f17d3d395bd9f2df70c9540c33c8ba2788407",
    "bytes": 21583,
    "path": "tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/activate_source_workspace.py",
    "sha256": "12dfe4157a1dace60ac8493421b68dfcde2d83d271c51c694bd0c3eb628311a0"
  },
  "parent_saved_diagnostic": {
    "blob_sha": "9a144cf18a43a98948dc1f2fa39ed7fa97019124",
    "bytes": 6486,
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/retained-root-diagnostic-execution.json",
    "sha256": "9cba766952a8abc241346f0a11b26518685c0bb88e4dfac60c0da897970ba820"
  },
  "scalar_observer_contract": {
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/observers-contract.json",
    "blob_sha": "6b50d11f4d122c5ccdab1d8a251bc02b5c6facf8",
    "bytes": 12979,
    "sha256": "550fb492455aabd118600fec7c1f4e37f2022f96c164ba69326dbe177e54f3c3"
  },
  "view5_source_interface": {
    "path": "tools/public_tensor_f64_view_numerics_v1/SOURCE-interface.json",
    "blob_sha": "198b947776da76046c933a3be8477277f04a4acb",
    "bytes": 9146,
    "sha256": "03101bbbb268e7ea66c002410da4a8646624d41639d3c0d2bcaa2eb3fe0846b8"
  },
  "view5_source_checker": {
    "path": "tests/public_tensor_f64_view_numerics_v1/check_source.py",
    "blob_sha": "b81a604c2e52c51a6621adb8a3a6ea006060fa57",
    "bytes": 11101,
    "sha256": "7414397230ca8e1e5dcf1544a694b11915e235cb26d4dd90817b5f5961c5130d"
  },
  "view5_worker": {
    "path": "tests/public_tensor_f64_view_numerics_v1/view_worker.py",
    "blob_sha": "71f6b6ef0bae1207fede09e5b822935c824162c4",
    "bytes": 23583,
    "sha256": "4ec662e1a199f78ab72d356ca7f9a3c1ed6675c61f496d111c4d38b7d17b29f8"
  },
  "view5_supervisor": {
    "path": "tests/public_tensor_f64_view_numerics_v1/view_run.py",
    "blob_sha": "5a9e16331e5b65db7114a3a639807df5eb3d7689",
    "bytes": 39208,
    "sha256": "dd397af44089e3200459b2c245e866868d8818bb9c2b510d59d86b5307c64cc9"
  },
  "view_execution_source_checker": {
    "path": "tests/public_tensor_f64_view_numerics_v1/check_execution_source.py",
    "blob_sha": "de6fa97abf24065203caa8aa50b0e9b9e819e832",
    "bytes": 9656,
    "sha256": "b3b1dd1cd0aacaf3898941c294a85d5c339ad4b47ec12065fa8806b411168837"
  },
  "reference_copy_helper": {
    "path": "tools/private_reference_single_link_v1/prepare.py",
    "blob_sha": "36fa1289367fbb9a709c498f34883678dfa0d9e8",
    "bytes": 13176,
    "sha256": "a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599"
  },
  "reference_copy_controls": {
    "path": "tests/private_reference_single_link_v1/source_controls.py",
    "blob_sha": "7000ff67a91ac5474f35dd321ba9d4e315f4a59d",
    "bytes": 9778,
    "sha256": "d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9"
  },
  "reference_copy_step": {
    "path": "continuation/private_reference_single_link_v1/complete-step-proposal.json",
    "blob_sha": "debcc299c7a927c83d44cc8d2357e0c116d3fc0f",
    "bytes": 11619,
    "sha256": "6fba3444c6b21d1b6107f5770f7873e6f6fd1fbbd8867e40a3a331cba8afec26"
  }
};
  const DYNAMIC = ["public_contract","execution_contract","typed_contract","image_binding",
    "reductions19","scalar61","saved_diagnostic","view5_diagnostic","source_native_map",
    "source_contract","native_contract","workspace_config","workspace_activation",
    "workspace_controls","toolchain_controller","unit49_diagnostic","native_prepare",
    "native_gate","installer","installation_source_checker","original_source_checker"];
  const checks=[];
  function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error(label);}
  function canonical(x){if(Array.isArray(x))return"["+x.map(canonical).join(",")+"]";
    if(x&&typeof x==="object")return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
    return JSON.stringify(x);}
  function eq(a,b){return canonical(a)===canonical(b);}
  function clone(x){return JSON.parse(JSON.stringify(x));}
  function identity(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function samePin(a,b){return!!a&&!!b&&a.path===b.path&&eq(identity(a),identity(b));}
  function safePath(p){return typeof p==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(p)
    &&!p.startsWith("/")&&p.split("/").every(x=>x&&x!=="."&&x!=="..");}
  function pin(raw,path){return{path,...H.identity(raw)};}
  const names=[...Object.keys(FIXED),...DYNAMIC].sort();
  need(input&&input.schema==="heptatorch.view44.combined-workflow-builder-input.v1","explicit input schema");
  need(eq(Object.keys(input).sort(),["roles","schema","source_publication_commit"].sort()),"only declared input fields");
  need(input.roles&&eq(Object.keys(input.roles).sort(),names)&&bodies&&
    eq(Object.keys(bodies).sort(),names),"all fixed and final whole source roles; no pending/extra roles");
  need(/^[0-9a-f]{40}$/.test(input.source_publication_commit||""),"actual SOURCE publication commit");
  const values={};
  for(const role of names){const q=input.roles[role],raw=bodies[role];
    need(q&&safePath(q.path)&&/^[0-9a-f]{40}$/.test(q.blob_sha||"")
      &&Number.isSafeInteger(q.bytes)&&q.bytes>0&&/^[0-9a-f]{64}$/.test(q.sha256||"")
      &&typeof raw==="string","complete physical declaration "+role);
    need(eq(H.identity(raw),identity(q)),"whole bytes/SHA/Git "+role);
    if(FIXED[role])need(samePin(q,FIXED[role]),"exact fixed source "+role);
    if(q.path.endsWith(".json"))values[role]=JSON.parse(raw);
  }
  const P0=values.parent_inputs,C0=values.parent_public_contract,E0=values.parent_execution_contract,
    T0=values.parent_typed_contract,R0=values.parent_reductions19,Q0=values.parent_scalar61,
    K0=values.parent_source_native_map,W0=values.parent_workspace_config,
    SD0=values.parent_saved_diagnostic,O=values.scalar_observer_contract,V=values.view5_source_interface;
  const C=values.public_contract,E=values.execution_contract,T=values.typed_contract,
    B=values.image_binding,R=values.reductions19,Q=values.scalar61,SD=values.saved_diagnostic,
    VD=values.view5_diagnostic,K=values.source_native_map,S=values.source_contract,
    N=values.native_contract,W=values.workspace_config;
  const sourceRoot="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1",
    nativeRoot="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1",
    workflowPath=".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml",
    inputPath="tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json",
    workflowName="Unified4005 F64 MSE scalar view44 native";
  need(input.roles.source_contract.path===sourceRoot+"/contract.json"
    &&input.roles.native_contract.path===nativeRoot+"/contract.json"
    &&samePin(K.source_contract,input.roles.source_contract)&&samePin(K.native_contract,input.roles.native_contract),
    "new independent view44 namespaces and exact consumer map");
  need(C.schema==="heptatorch.training-unified.source-contract.v1"&&C.native_execution_enabled===false
    &&C.actual_native_qualification===null&&C.actual_Torch_qualification===null
    &&C.old_image_qualification_transferred===false,"public SOURCE gives no actual qualification");
  need(N.native_execution_enabled===false&&N.actual_source_qualification===null
    &&N.actual_native_image===null&&N.native_qualification===null
    &&S.native_execution_enabled===false,"disabled immutable native/SOURCE templates");
  need(eq(C.candidate_source,S.source)&&eq(N.candidate_source,S.source)&&eq(K.source,S.source)
    &&samePin(N.source_contract,input.roles.source_contract)&&samePin(C.source_contract,input.roles.source_contract)
    &&samePin(C.native_contract,input.roles.native_contract),"one actual complete candidate source");
  need(K.complete_counts.core_functions===4005&&K.complete_counts.objects===64
    &&K.complete_counts.external_calls<32768&&K.qualification_only_counts.external_calls<32768
    &&eq(C.source_population,K.complete_counts),"actual main/probe graph counts, unchanged strict caps");
  need(C.runtime_source_profile==="main3908-unified-f64-mse-scalar-view44-native-v1"
    &&Array.isArray(S.complete_units)&&S.complete_units.length===64
    &&new Set(S.complete_units.map(x=>x.path)).size===64,"exact profile and all64 physical units");
  need(samePin(C.source_native_consumer_map,input.roles.source_native_map)
    ||samePin(C.complete_lowlevel_interface,input.roles.source_native_map),"public binds the new complete interface");
  const nativeAlias=C.installed_package["heptatorch/profiles/training-native-source-contract.json"];
  need(nativeAlias&&eq(identity(nativeAlias),identity(input.roles.native_contract))
    &&nativeAlias.path!==input.roles.native_contract.path
    &&!Object.hasOwn(C.production_files,input.roles.native_contract.path)
    &&!Object.hasOwn(C.basis_files,input.roles.native_contract.path),"immutable native alias excludes in-place active canonical C");
  need(eq(C.complete_original_dtype_files,C0.complete_original_dtype_files),"all original dtype identities unchanged");
  need(E.schema===E0.schema&&samePin(E.public_installation_contract,input.roles.public_contract)
    &&eq(E.candidate_source,S.source)&&samePin(E.native_contract,input.roles.native_contract)
    &&samePin(E.source_contract,input.roles.source_contract)
    &&eq(E.original_population_execution,E0.original_population_execution)
    &&eq(E.entry_points,E0.entry_points)&&eq(E.population_order,E0.population_order)
    &&eq(E.MSE_actual_gate,E0.MSE_actual_gate),"original135/typed126/MSE32 populations and actual API unchanged");
  need(samePin(E.cumsum126_gate.contract,input.roles.typed_contract)
    &&samePin(E.cumsum126_gate.image_binding,input.roles.image_binding)
    &&E.cumsum126_gate.source_publication_commit===input.source_publication_commit,"exact final typed prerequisite");
  need(T.schema===T0.schema&&eq(T.families,T0.families)&&eq(T.comparison,T0.comparison)
    &&eq(T.original_limits,T0.original_limits)&&eq(T.timeouts,T0.timeouts)
    &&eq(T.population,T0.population)&&eq(T.additional_binary_population,T0.additional_binary_population)
    &&eq(T.combined_population,T0.combined_population)
    &&samePin(T.required_current_image.source_contract,input.roles.source_contract)
    &&samePin(T.required_current_image.native_contract,input.roles.native_contract)
    &&eq(T.required_current_image.source,S.source),"original126 cases/252 comparisons and exact unchanged limits");
  need(B.schema==="heptatorch.cumsum-typed3997.exact-image-binding.v1"
    &&samePin(B.public_contract,input.roles.public_contract)&&samePin(B.source_contract,input.roles.source_contract)
    &&samePin(B.native_contract,input.roles.native_contract)&&B.source_publication_commit===input.source_publication_commit,
    "exact final image binding");
  for(const [label,v,parent]of [["reductions19",R,R0],["scalar61",Q,Q0]]){
    need(v.schema===parent.schema&&v.status===parent.status&&v.process_seconds===parent.process_seconds
      &&eq(v.counts,parent.counts)&&eq(v.entry_points,parent.entry_points)
      &&v.actual_native_qualified===false&&v.actual_Torch_qualified===false
      &&v.old_populations_replaced===false&&v.old_image_qualification_transferred===false
      &&samePin(v.public_installation_contract,input.roles.public_contract)
      &&samePin(v.source_contract,input.roles.source_contract)&&samePin(v.native_contract,input.roles.native_contract)
      &&eq(v.candidate_source,S.source)&&v.source_publication_commit===input.source_publication_commit,
      "complete unchanged "+label+" population and current binding");
  }
  need(eq(Q.production_files,Q0.production_files)&&samePin(Q.basis_files.observer_contract,input.roles.scalar_observer_contract),
    "complete scalar61 workers and cases46/47 remain unchanged");
  need(SD.schema===SD0.schema&&eq(SD.counts,SD0.counts)&&SD.process_seconds===SD0.process_seconds
    &&eq(SD.production_files,SD0.production_files)&&eq(SD.basis_files,SD0.basis_files)
    &&eq(SD.terminal_statuses,SD0.terminal_statuses)
    &&samePin(SD.public_installation_contract,input.roles.public_contract)
    &&samePin(SD.parent_scalar_execution,input.roles.scalar61)&&samePin(SD.native_contract,input.roles.native_contract)
    &&eq(SD.candidate_source,S.source)&&SD.source_publication_commit===input.source_publication_commit
    &&SD.numeric_qualified===false&&SD.full_PyTorch_qualified===false,"original independent Saved diagnostic preserved");
  need(VD.schema==="heptatorch.f64-view.nonzero-five.execution-source.v1"
    &&VD.status==="SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING"
    &&samePin(VD.public_installation_contract,input.roles.public_contract)
    &&samePin(VD.parent_scalar_execution,input.roles.scalar61)&&samePin(VD.native_contract,input.roles.native_contract)
    &&eq(VD.candidate_source,S.source)&&VD.source_publication_commit===input.source_publication_commit
    &&eq(VD.runtime_profile,Q.runtime_profile)&&VD.process_seconds===600&&eq(VD.counts,V.population_counts)
    &&VD.numeric_qualified===false&&VD.full_PyTorch_qualified===false&&VD.included_in_core61===false
    &&VD.old_populations_replaced===false,"separate view5/10 comparison/3 process diagnostic");
  need(samePin(VD.production_files.worker,FIXED.view5_worker)&&samePin(VD.production_files.supervisor,FIXED.view5_supervisor)
    &&samePin(VD.basis_files.view_component,V.function_component)&&samePin(VD.basis_files.view_body,V.required_complete_view_body)
    &&samePin(VD.basis_files.view_source_contract,input.roles.source_contract)
    &&S.complete_units.filter(q=>samePin(q,VD.basis_files.view_unit)).length===1
    &&VD.actual_view_body.name==="view"&&VD.actual_view_body.end-VD.actual_view_body.start===5525
    &&samePin(VD.actual_view_body.whole_body,V.required_complete_view_body),"exact actual whole view unit/range and constructor");
  for(const role of ["diagnostic","reference_profile","population"])
    need(samePin(VD.basis_files[role],V.production_files[role]),"fixed view5 body "+role);
  const copyStep=values.reference_copy_step;
  need(copyStep.schema==="heptatorch.private-reference.independent-wheel-step-proposal.v1"
    &&samePin(copyStep.before_workflow,FIXED.parent_workflow)
    &&copyStep.source_only===true&&copyStep.actual_CPython===false&&copyStep.actual_native===false
    &&copyStep.original_all_regular_and_nlink_predicates_unchanged===true
    &&copyStep.control_count===5&&copyStep.production.length===2
    &&samePin(copyStep.production[0],FIXED.reference_copy_helper)
    &&samePin(copyStep.production[1],FIXED.reference_copy_controls),
    "exact independent wheel repair with original strict custody preserved");
  need(W.workflow_name===workflowName&&W.repository==="TrillionniumFoundation/HeptaTorch"
    &&W.active_repository==="GITHUB_WORKSPACE/.native-active"&&eq(W.checkout_layout,W0.checkout_layout)
    &&eq(W.allowed_refs,W0.allowed_refs)&&samePin(W.consumer_map,input.roles.source_native_map)
    &&samePin(W.source_contract,input.roles.source_contract)&&samePin(W.native_template,input.roles.native_contract)
    &&eq(W.candidate_source,S.source),"actual workflow/job context and original canonical dtype layout");
  for(const [key,role]of [["activation_controller","workspace_activation"],["activation_controls","workspace_controls"],
    ["controller","toolchain_controller"],["unit49_diagnostic","unit49_diagnostic"]])
    need(samePin(W[key],input.roles[role]),"whole workspace producer "+key);
  need(samePin(K.native_files["prepare.py"],input.roles.native_prepare)&&samePin(K.native_files["native_gate.py"],input.roles.native_gate)
    &&samePin(C.production_files[input.roles.installer.path],input.roles.installer)
    &&samePin(C.production_files[input.roles.installation_source_checker.path],input.roles.installation_source_checker)
    &&samePin(E.execution_modules.source_checker,input.roles.original_source_checker),"exact actual direct CLI producer bodies");
  need(input.roles.installer.path===P0.installer.path&&input.roles.installation_source_checker.path===P0.installation_SOURCE_checker.path
    &&input.roles.original_source_checker.path===P0.original_population_SOURCE_checker.path,"canonical public CLI paths unchanged");
  function hasArg(raw,name){
    if(raw.includes('add_argument("'+name+'"')||raw.includes("add_argument('"+name+"'"))return true;
    for(const match of raw.matchAll(/for ([A-Za-z_][A-Za-z0-9_]*) in \(([^()]*)\):\s*\n\s*(?:p|parser)\.add_argument\("--"\s*\+\s*\1\s*[,)]/g)){
      const list=match[2];
      if(list.replace(/"[a-z0-9-]+"|[\s,]/g,"")===""&&
         [...list.matchAll(/"([a-z0-9-]+)"/g)].some(row=>"--"+row[1]===name))return true;
    }
    return false;
  }
  for(const [role,args]of Object.entries({
    reference_copy_helper:["--repository","--prefix","--wheel","--copied-manifest","--output"],
    reference_copy_controls:["--output"],
    workspace_activation:["--phase","--contract-sha256","--toolchain-contract-sha256","--commit","--scope"],
    native_prepare:["--contract-sha256","--output"],
    native_gate:["--contract-sha256","--source","--compiler","--session-linker","--runtime-linker","--runtime-tool-report","--reference-python","--output"],
    installer:["--contract-sha256","--legacy-root","--dtype-frontend","--dtype-installation","--dtype-qualification","--native-gate","--repository","--output"],
    installation_source_checker:["--contract-sha256","--output"],original_source_checker:["--contract-sha256","--output"],
    view5_source_checker:["--repository","--report"],
    view_execution_source_checker:["--contract-sha256","--execution-sha256","--diagnostic-sha256","--output"],
    view5_supervisor:["--contract-sha256","--execution-sha256","--diagnostic-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--output"]}))
    need(args.every(a=>hasArg(bodies[role],a)),"actual complete CLI arguments "+role);
  need(bodies.workspace_activation.includes('"build/unified4005-scalar-native/"')
    &&bodies.workspace_activation.includes('os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]'),
    "actual activation retains the exact scope and workflow binding");
  function activeStatus(raw){const matches=[...raw.matchAll(/report\.update\(status="([A-Z0-9_]+SOURCE_BOUND_ACTIVE_TEMPLATE_ONLY)"/g)];
    need(matches.length===1,"one exact actual activation receipt success expression");return matches[0][1];}
  const oldActive=activeStatus(bodies.parent_workspace_activation),newActive=activeStatus(bodies.workspace_activation);
  function rowsFor(v){const out=[];
    for(const table of ["production_files","basis_files","installed_package","complete_original_dtype_files"])
      for(const [key,value]of Object.entries(v[table]||{}))
        if(value&&typeof value.sha256==="string"&&Number.isSafeInteger(value.bytes))
          out.push({...value,path:value.path||key});
    return out;}
  function union(pins,label){const map=new Map();
    for(const q of pins){
      if(!safePath(q.path)||!Number.isSafeInteger(q.bytes)||q.bytes<=0||!/^[0-9a-f]{64}$/.test(q.sha256))
        throw Error(label+": invalid physical path/identity "+q.path);
      const v={path:q.path,bytes:q.bytes,sha256:q.sha256,...(q.blob_sha?{blob_sha:q.blob_sha}:{})},old=map.get(v.path);
      if(old&&(old.bytes!==v.bytes||old.sha256!==v.sha256||(old.blob_sha&&v.blob_sha&&old.blob_sha!==v.blob_sha)))
        throw Error(label+": conflicting whole identity "+v.path);
      map.set(v.path,{...old,...v});
    }
    checks.push({label:label+" complete physical identity union",passed:true,paths:map.size});return map;}
  const beforeUnion=union([...rowsFor(C0),...rowsFor(E0),...rowsFor(T0),...rowsFor(R0),...rowsFor(Q0),
    ...rowsFor(SD0),...rowsFor(O),P0.public_installation_contract,P0.execution_contract,P0.typed_contract,
    P0.image_binding,P0.reductions19_contract,P0.scalar61_contract,
    P0.separate_root_retained_Saved_diagnostic.execution_contract,P0.original_archive_helper],"original");
  need(beforeUnion.size===306&&P0.source_files_count===306&&P0.source_files.length===306
    &&P0.source_files.every(q=>{const v=beforeUnion.get(q.path);return v&&v.bytes===q.bytes&&v.sha256===q.sha256
      &&(!q.blob_sha||v.blob_sha===q.blob_sha);}),"all original306 SOURCE files independently reconstructed");
  const retainedTypedHistory=P0.source_files.filter(q=>q.path===
    "continuation/f64_mse_scalar_broadcast_v1/original-gates/complete-typed-five-source-derivation-native-profile-v2.json");
  need(retainedTypedHistory.length===1&&retainedTypedHistory[0].blob_sha==="59163d62e7c879cddfc9980f56d23b73d15362f7"
    &&retainedTypedHistory[0].bytes===233513&&retainedTypedHistory[0].sha256===
      "b6b1188c05a1770fac153345b3f3483aa429d03829f0e5029ad3448042b9fe80",
    "preserve the exact original complete typed five-source derivation");
  const currentUnion=union([...retainedTypedHistory,...rowsFor(C),...rowsFor(E),...rowsFor(T),...rowsFor(R),...rowsFor(Q),
    ...rowsFor(SD),...rowsFor(VD),...rowsFor(O),...Object.values(V.production_files),
    input.roles.public_contract,input.roles.execution_contract,input.roles.typed_contract,input.roles.image_binding,
    input.roles.reductions19,input.roles.scalar61,input.roles.saved_diagnostic,input.roles.view5_diagnostic,
    FIXED.view5_source_interface,FIXED.view_execution_source_checker,
    FIXED.reference_copy_helper,FIXED.reference_copy_controls,FIXED.reference_copy_step,P0.original_archive_helper],"current");
  need(!currentUnion.has(input.roles.native_contract.path),"no activated canonical nativeC in immutable SOURCE roster");
  const sourceFiles=[],used=new Set();
  for(const q of P0.source_files)if(currentUnion.has(q.path)){sourceFiles.push(currentUnion.get(q.path));used.add(q.path);}
  for(const path of [...currentUnion.keys()].filter(x=>!used.has(x)).sort())sourceFiles.push(currentUnion.get(path));
  need(sourceFiles.length===currentUnion.size&&sourceFiles.every((p,i)=>sourceFiles.every((q,j)=>j>=i
    ||!p.path.startsWith(q.path+"/")&&!q.path.startsWith(p.path+"/"))),"every source retained with no parent-child archive overlap");
  const removed=P0.source_files.filter(q=>!currentUnion.has(q.path));
  need(removed.every(q=>q.path.startsWith("tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/")
    ||q.path===P0.source_native_consumer_map.path),"no unrelated previous SOURCE input silently removed");
  const config=clone(P0);
  config.schema="heptatorch.training4005.view44-canonical-workspace-workflow-inputs.v1";
  config.combined_workflow_before=clone(FIXED.parent_workflow);
  config.historical_scalar_independent_lowlevel_workflow=config.independent_lowlevel_workflow;
  delete config.independent_lowlevel_workflow;
  config.parent_downstream_inputs=clone(FIXED.parent_inputs);
  for(const [key,role]of Object.entries({public_installation_contract:"public_contract",execution_contract:"execution_contract",
    typed_contract:"typed_contract",image_binding:"image_binding",reductions19_contract:"reductions19",scalar61_contract:"scalar61",
    source_native_consumer_map:"source_native_map",workspace_configuration:"workspace_config",workspace_activation:"workspace_activation",
    workspace_controls:"workspace_controls",installer:"installer",installation_SOURCE_checker:"installation_source_checker",
    original_population_SOURCE_checker:"original_source_checker"}))config[key]=clone(input.roles[role]);
  config.original_toolchain_configuration=clone(W.original_fresh_toolchain_contract);
  config.private_reference_independent_wheel_repair={helper:clone(FIXED.reference_copy_helper),
    controls:clone(FIXED.reference_copy_controls),complete_step_proposal:clone(FIXED.reference_copy_step),
    original_custody:clone(copyStep.unchanged_original_custody),
    original_environment:clone(copyStep.unchanged_original_environment),
    original_strict_predicates_unchanged:true,control_count:5,
    output_root:"MSE4005_AUX_SCOPE",actual_CPython:false,actual_native:false};
  config.source_publication_commit=input.source_publication_commit;
  config.source_files=sourceFiles;config.source_files_count=sourceFiles.length;
  config.retained_original_typed_derivation=clone(retainedTypedHistory[0]);
  config.parent_scalar61_known_SOURCE_boundaries=clone(config.scalar61_known_SOURCE_boundaries);
  delete config.scalar61_known_SOURCE_boundaries;
  config.current_view_SOURCE_binding={function_component:VD.basis_files.view_component,
    actual_unit:VD.basis_files.view_unit,actual_body:VD.actual_view_body,original_scalar61_ordinals:[46,47],
    original_complete_population_unchanged:true,actual_constructor_or_derivative_qualification:false,
    nonzero_cases_are_the_separate_view5_diagnostic:true};
  config.separate_root_retained_Saved_diagnostic.execution_contract=clone(input.roles.saved_diagnostic);
  delete config.separate_root_retained_Saved_diagnostic.integration_interface;
  config.separate_root_retained_Saved_diagnostic.historical_scalar_integration_interface=
    clone(P0.separate_root_retained_Saved_diagnostic.integration_interface);
  config.separate_nonzero_view_diagnostic={included:true,execution_contract:clone(input.roles.view5_diagnostic),
    SOURCE_interface:clone(FIXED.view5_source_interface),production_files:clone(V.production_files),
    actual_SOURCE_loader:clone(FIXED.view_execution_source_checker),counts:clone(VD.counts),
    output_relative:"view5-nonzero-diagnostic",independent_of_core61_success:true,
    independent_of_saved_diagnostic_success:true,requires_successful_same_image_installation:true,
    terminal_statuses:clone(VD.terminal_statuses),numeric_qualified:false,full_PyTorch_qualified:false,
    actual_CPython:false,actual_native:false,actual_Torch:false};
  config.independent_after_installation=["retained-root-Saved-diagnostic","view5-nonzero-diagnostic"];
  config.workflow={path:workflowPath,name:workflowName,job:"native",
    concurrency_group:"hia-unified4005-view44-public-${{ github.ref }}",cancel_in_progress:false,
    before_steps:56,after_steps:57,canonical_dtype_checkout_unchanged:true};
  config.archive_requested_roots=10+sourceFiles.length;
  const mapRaw=JSON.stringify(config,null,2)+"\n",mapPin=pin(mapRaw,inputPath);
  const oldSourceRoot=C0.source_contract.path.replace(/\/contract\.json$/,""),
    oldNativeRoot=C0.native_contract.path.replace(/\/contract\.json$/,""),pairs=new Map();
  function pair(old,after,label){need(typeof old==="string"&&old.length>0&&typeof after==="string","literal binding "+label);
    if(old===after)return;need(!pairs.has(old)||pairs.get(old).after===after,"unambiguous binding "+label);
    pairs.set(old,{after,label});}
  pair(oldSourceRoot,sourceRoot,"SOURCE namespace");pair(oldNativeRoot,nativeRoot,"native namespace");
  pair(FIXED.parent_inputs.path,inputPath,"downstream input path");
  pair(P0.source_native_consumer_map.path,input.roles.source_native_map.path,"consumer map path");
  for(const [label,old,next]of [
    ["SOURCE",K0.source_contract,K.source_contract],["native",K0.native_contract,K.native_contract],
    ["checker",K0.source_checker,K.source_checker],["consumer",K0.consumer_checker,K.consumer_checker],
    ["workspace",P0.workspace_configuration,input.roles.workspace_config],
    ["activation",W0.activation_controller,W.activation_controller],
    ["activation controls",W0.activation_controls,W.activation_controls],["toolchain",W0.controller,W.controller],
    ["unit49",W0.unit49_diagnostic,W.unit49_diagnostic],
    ["original toolchain",W0.original_fresh_toolchain_contract,W.original_fresh_toolchain_contract],
    ["map",P0.source_native_consumer_map,input.roles.source_native_map],
    ["public",P0.public_installation_contract,input.roles.public_contract],["E",P0.execution_contract,input.roles.execution_contract],
    ["T",P0.typed_contract,input.roles.typed_contract],["B",P0.image_binding,input.roles.image_binding],
    ["R19",P0.reductions19_contract,input.roles.reductions19],["E61",P0.scalar61_contract,input.roles.scalar61],
    ["SavedD",P0.separate_root_retained_Saved_diagnostic.execution_contract,input.roles.saved_diagnostic],
    ["downstream",FIXED.parent_inputs,mapPin]])pair(old.sha256,next.sha256,label+" SHA256");
  pair(oldActive,newActive,"actual activation receipt status");
  const keys=[...pairs.keys()].sort((a,b)=>b.length-a.length);
  const pattern=keys.map(s=>s.replace(/[.*+?^{}$()|[\]\\]/g,"\\$&")).join("|");
  const tokenRe=pattern?new RegExp(pattern,"g"):null;
  function substitute(raw){return tokenRe?raw.replace(tokenRe,s=>pairs.get(s).after):raw;}
  function splitSteps(raw){const ms=[...raw.matchAll(/^      - name: (.+)$/gm)];
    need(ms.length>0,"complete fixed-format step boundaries");
    return{header:raw.slice(0,ms[0].index),rows:ms.map((m,i)=>({name:m[1],raw:raw.slice(m.index,
      i+1<ms.length?ms[i+1].index:raw.length)}))};}
  const original=splitSteps(bodies.parent_workflow);
  need(original.rows.length===56&&original.rows[41].name.startsWith("Install one qualified")
    &&original.rows[47].name==="Observe retained-root Saved behavior independently of population success",
    "exact complete original56 and installation/independent Saved order");
  const mutable=new Set([7,8,9,11,12,13,14,15,16,17,42,43,44,45,46,47,48,54,55,56]);
  const rows=original.rows.map((s,i)=>({...s,raw:mutable.has(i+1)?substitute(s.raw):s.raw}));
  need(original.rows[10].name===copyStep.step_name&&rows[10].raw===copyStep.complete_before_step,
    "the complete original named wheel-preparation step exactly matches the proposed beforeimage");
  let copyCurrent=copyStep.complete_before_step;
  need(copyStep.ordered_literal_edits.length===2,"two exact independent wheel repair edits");
  for(const e of copyStep.ordered_literal_edits){
    need(copyCurrent.split(e.before).length===2,"one exact wheel repair before occurrence");
    copyCurrent=copyCurrent.replace(e.before,e.after);
  }
  need(copyCurrent===copyStep.complete_after_step,"whole independent wheel repair forward");
  for(const e of copyStep.ordered_literal_edits.slice().reverse()){
    need(copyCurrent.split(e.after).length===2,"one exact wheel repair after occurrence");
    copyCurrent=copyCurrent.replace(e.after,e.before);
  }
  need(copyCurrent===original.rows[10].raw,"whole original wheel step inverse");
  rows[10].raw=copyStep.complete_after_step;
  const nativeCompile=[K.source_checker,K.lineage,K.lineage_controls,K.typed_calls,K.consumer_checker,
    ...Object.entries(K.native_files).filter(([name])=>name.endsWith(".py")).map(([,q])=>q),
    W.controller,W.activation_controller,W.activation_controls,
    ...Object.entries(W.runtime_builder_sources).filter(([name])=>name.endsWith(".py")).map(([,q])=>q),W.unit49_diagnostic];
  need(nativeCompile.every(q=>q&&safePath(q.path))&&new Set(nativeCompile.map(q=>q.path)).size===nativeCompile.length,
    "complete current compile population; one entry per actual producer");
  function once(raw,old,next,label){const at=raw.indexOf(old);
    need(at>=0&&raw.indexOf(old,at+old.length)<0,"one exact edit "+label);
    return raw.slice(0,at)+next+raw.slice(at+old.length);}
  rows[6].raw=once(rows[6].raw,'assert len(rows) == len({pin["path"] for pin in rows}) == 23',
    'assert len(rows) == len({pin["path"] for pin in rows}) == '+nativeCompile.length,"native compile census");
  rows[6].raw=once(rows[6].raw,'"PASS_23_COMPLETE_PYTHON_SOURCES_COMPILED_ONLY"',
    '"PASS_'+nativeCompile.length+'_COMPLETE_PYTHON_SOURCES_COMPILED_ONLY"',"native compile status");
  for(const index of [16,53]){
    let raw=once(rows[index].raw,"len(config_raw) == "+FIXED.parent_inputs.bytes,"len(config_raw) == "+mapPin.bytes,"whole input bytes step"+(index+1));
    raw=once(raw,'config["source_files_count"] == len(config["source_files"]) == 306',
      'config["source_files_count"] == len(config["source_files"]) == '+sourceFiles.length,"whole SOURCE count step"+(index+1));
    if(index===16)raw=once(raw,'len({pin["path"] for pin in config["source_files"]}) == 306',
      'len({pin["path"] for pin in config["source_files"]}) == '+sourceFiles.length,"unique source count");
    if(index===53)raw=once(raw,"all306 fixed current public declarations and their direct bound physical sources",
      "all"+sourceFiles.length+" fixed current public declarations and their direct bound physical sources","archive census");
    rows[index].raw=raw;
  }
  rows[53].raw=once(rows[53].raw,'"workspace/.native-active/tools/public_tensor_training4005_workflow_v1"',
    '"workspace/.native-active/tools/public_tensor_training4005_view44_workflow_v1"',"complete new workflow namespace archive");
  rows[16].raw+=
    '          python3.12 -I -S -B "$GITHUB_WORKSPACE/.frontend/'+FIXED.view5_source_checker.path+'" \\\n'+
    '            --repository "$GITHUB_WORKSPACE/.frontend" \\\n'+
    '            --report "$MSE4005_PUBLIC_SCOPE/view5-SOURCE.json" \\\n'+
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/view5-SOURCE.console"\n'+
    '          python3.12 -I -S -B "$GITHUB_WORKSPACE/.frontend/'+FIXED.view_execution_source_checker.path+'" \\\n'+
    '            --contract-sha256 '+input.roles.public_contract.sha256+' \\\n'+
    '            --execution-sha256 '+input.roles.scalar61.sha256+' \\\n'+
    '            --diagnostic-sha256 '+input.roles.view5_diagnostic.sha256+' \\\n'+
    '            --output "$MSE4005_PUBLIC_SCOPE/view5-execution-SOURCE" \\\n'+
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/view5-execution-SOURCE.console"\n';
  const condition="        if: ${{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}\n";
  need(original.rows[47].raw.includes(condition)&&rows[47].raw.includes(condition),"Saved exact independent condition preserved");
  const extra='      - name: Observe five nonzero and empty view cases independently of population success\n'+condition+
    '        shell: bash\n        run: |\n          set -euo pipefail\n'+
    '          cd "$GITHUB_WORKSPACE/.frontend"\n          sha256sum --check <<\'PINS\'\n'+
    "          "+FIXED.view5_worker.sha256+"  "+FIXED.view5_worker.path+"\n"+
    "          "+FIXED.view5_supervisor.sha256+"  "+FIXED.view5_supervisor.path+"\n"+
    "          "+input.roles.view5_diagnostic.sha256+"  "+input.roles.view5_diagnostic.path+"\n"+
    '          PINS\n          python3.12 -I -S -B '+FIXED.view5_supervisor.path+' \\\n'+
    '            --contract-sha256 '+input.roles.public_contract.sha256+' \\\n'+
    '            --execution-sha256 '+input.roles.scalar61.sha256+' \\\n'+
    '            --diagnostic-sha256 '+input.roles.view5_diagnostic.sha256+' \\\n'+
    '            --installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json" \\\n'+
    '            --build "$MSE4005_SCOPE/native" \\\n'+
    '            --dtype-runtime "$MSE4005_DTYPE_RUNTIME" \\\n'+
    '            --repository "$GITHUB_WORKSPACE/.native-active" \\\n'+
    '            --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\\n'+
    '            --output "$MSE4005_PUBLIC_SCOPE/view5-nonzero-diagnostic" \\\n'+
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/view5-nonzero-diagnostic.console"\n';
  let header=once(original.header,"name: Unified4005 F64 MSE scalar broadcast native\n","name: "+workflowName+"\n","workflow name");
  header=once(header,"group: hia-unified4005-canonical-public-${{ github.ref }}",
    "group: hia-unified4005-view44-public-${{ github.ref }}","independent non-cancelling concurrency");
  const trigger=input.roles.source_native_map.path.slice(0,input.roles.source_native_map.path.lastIndexOf("/"))+"/**";
  need(!header.includes("      - "+trigger+"\n"),"new current interface trigger");
  header=once(header,"  workflow_dispatch: {}\n","      - "+trigger+"\n  workflow_dispatch: {}\n","new continuation metadata trigger");
  const finalRows=[...rows.slice(0,48),{name:"Observe five nonzero and empty view cases independently of population success",raw:extra},...rows.slice(48)];
  const after=header+finalRows.map(s=>s.raw).join("");
  need(finalRows.length===57&&splitSteps(after).rows.length===57,"complete56 original steps plus one independent view5 step");
  need(after.includes("  actions: read\n")&&after.includes("  contents: read\n")
    &&after.includes("  cancel-in-progress: false\n"),"original necessary permissions and no cancellation");
  need(original.rows.every((s,i)=>rows[i].name===s.name),"every original step name/order preserved");
  const unchanged=[];
  for(let i=0;i<original.rows.length;i++)if(!mutable.has(i+1)){
    need(rows[i].raw===original.rows[i].raw,"whole unchanged original step "+(i+1));unchanged.push(i+1);}
  need(rows[41].raw.includes("        id: public_installation\n")&&extra.includes(condition)
    &&!extra.includes("--original135")&&!extra.includes("--original19")&&!extra.includes("--original-mse")
    &&!extra.includes("steps.scalar"),"view5 runs after actual successful installation even when populations or Saved fail");
  const runs=[];
  for(let i=0;i<finalRows.length;i++){
    const lines=finalRows[i].raw.split("\n"),hits=[];
    for(let j=0;j<lines.length;j++)if(/^        run:/.test(lines[j]))hits.push(j);
    need(hits.length<=1,"one actual run key per step "+(i+1));
    if(!hits.length)continue;
    need(lines[hits[0]]==="        run: |","literal run syntax at step "+(i+1));
    const body=[];
    for(let j=hits[0]+1;j<lines.length;j++){
      if(lines[j]===""){body.push("");continue;}
      if(!lines[j].startsWith("          "))break;body.push(lines[j].slice(10));
    }
    const text=body.join("\n").replace(/\n*$/,"")+"\n";
    need([...text].length<=21000,"complete run under21000 characters at step "+(i+1));
    runs.push({step:i+1,name:finalRows[i].name,characters:[...text].length,identity:H.identity(text)});
  }
  const edits=[];
  if(header!==original.header)edits.push({kind:"header",index:0,before:original.header,after:header});
  for(let i=0;i<original.rows.length;i++)if(rows[i].raw!==original.rows[i].raw)
    edits.push({kind:"step",index:i+1,before:original.rows[i].raw,after:rows[i].raw});
  need(original.header+original.rows.map(s=>s.raw).join("")===bodies.parent_workflow,"complete original partition and EOF");
  const parsed=splitSteps(after),withoutView=parsed.rows.filter((s,i)=>i!==48);
  const inverse=original.header+withoutView.map((s,i)=>{
    need(s.raw===rows[i].raw,"whole successor step at inverse "+(i+1));
    const e=edits.find(e=>e.kind==="step"&&e.index===i+1);return e?e.before:s.raw;}).join("");
  need(inverse===bodies.parent_workflow,"complete literal inverse restores all56 original steps and EOF");
  return{schema:"heptatorch.view44.complete-combined-workflow-derivation.v1",
    status:"PASS_SOURCE_DERIVATION_ONLY_ACTUAL_WORKFLOW_PENDING",
    checks:checks.length,complete_checks:checks,complete_inputs:clone(input.roles),
    source_publication_commit:input.source_publication_commit,
    downstream_inputs:{pin:mapPin,complete_raw:mapRaw},
    workflow:{pin:pin(after,workflowPath),complete_raw:after},
    workflow_derivation:{complete_before:bodies.parent_workflow,complete_after_identity:H.identity(after),
      complete_literal_edits:edits,added_step:{after_original_step:48,complete_raw:extra},
      complete_inverse_identity:H.identity(inverse),whole_inverse_equals_before:true,original_steps:56,current_steps:57,
      all_original_step_names_and_order_preserved:true,whole_unchanged_original_steps:unchanged,
      run_scalars:runs,maximum_run_characters:Math.max(...runs.map(x=>x.characters)),run_character_limit:21000},
    input_map_derivation:{complete_before:bodies.parent_inputs,complete_after_identity:H.identity(mapRaw),
      original_SOURCE_files:306,current_SOURCE_files:sourceFiles.length,
      changed_current_paths:P0.source_files.filter(q=>currentUnion.has(q.path)&&
        (q.bytes!==currentUnion.get(q.path).bytes||q.sha256!==currentUnion.get(q.path).sha256))
        .map(q=>({before:q,after:currentUnion.get(q.path)})),
      old_paths_not_in_current_union:removed,new_current_paths:sourceFiles.filter(q=>!beforeUnion.has(q.path))},
    native_compile_population:nativeCompile,actual_CPython:false,actual_Torch:false,actual_native:false,
    refs_written:false,workflows_dispatched:false,native_qualification_granted:false};
}
