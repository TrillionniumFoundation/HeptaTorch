/* Pure complete SOURCE declaration assembly; no Python, compiler, native or Torch execution. */
const FIXED={
  "observer": {
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/observers-contract.json",
    "blob_sha": "6b50d11f4d122c5ccdab1d8a251bc02b5c6facf8",
    "bytes": 12979,
    "sha256": "550fb492455aabd118600fec7c1f4e37f2022f96c164ba69326dbe177e54f3c3"
  },
  "worker": {
    "path": "tests/public_tensor_mse_scalar_broadcast_cases_v1/scalar_worker.py",
    "blob_sha": "07f07038887131683550b2d2ff42f44f39054fcd",
    "bytes": 15133,
    "sha256": "e6ab093815aca2e9206a780c12942aa3a28602bcb95475ba194b0e59b8600bc2"
  },
  "supervisor": {
    "path": "tests/public_tensor_mse_scalar_broadcast_cases_v1/scalar_run.py",
    "blob_sha": "be904a3ce16922336e8cf74e89b28a985c1b1376",
    "bytes": 41201,
    "sha256": "7cc7e2bcfa4aa5b1e044e4033081380d20e24a3b2522f80e154296ba0e9bad38"
  },
  "entry": {
    "path": "tests/public_tensor_mse_scalar_broadcast_cases_v1/entry.py",
    "blob_sha": "f0e2b8f0a5739b5c411028ee5e85d13d99a48f3b",
    "bytes": 11555,
    "sha256": "1988e0cf0178829585a0036505f2ad38fb89ec06af23d9f692109fd6cf2a996c"
  },
  "execution_context": {
    "path": "tests/public_tensor_mse_scalar_broadcast_cases_v1/execution_context.py",
    "blob_sha": "ca2ca713d893f230f3463a712d05fd8a948f17bd",
    "bytes": 7052,
    "sha256": "374636b714ae66f56a5cea9ee8d0d056a33c9996d0304118f6d0ac38c7bc0e19"
  },
  "profile_template": {
    "path": "tools/public_tensor_mse_scalar_broadcast_cases_v1/pending-image-profile.json",
    "blob_sha": "a60d6449149a59b7d7aea3b553a62812650ddeda",
    "bytes": 728,
    "sha256": "63d25cfc8923227e45fc9de4794945a00796d17f70703b12b0bf73a135c38483"
  },
  "installation_common": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/installation_common.py",
    "blob_sha": "ae394ba6e93d7bea7ea4c4746f531be4383289df",
    "bytes": 5117,
    "sha256": "42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1"
  },
  "backends": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/backends.py",
    "blob_sha": "eef9d1878b10bb85f46a5a50c39bcdad197311ab",
    "bytes": 12635,
    "sha256": "ca5f9612c2b12dc55390967d5f7dc7aa5d1f9974d8a4ce106e0087203fa8180c"
  },
  "parent_mse_gate": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/mse_run.py",
    "blob_sha": "26a2a07fed9ebeef86e29c64c367879f7a5890eb",
    "bytes": 29858,
    "sha256": "bc9b97ffa320ecdf2a060972eea974dc37b1b2acf04690ee47086863b875b9f2"
  },
  "parent_reductions19_gate": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/reductions19_run.py",
    "blob_sha": "31126f5854084470cef1403ade36423ce398b6ce",
    "bytes": 39051,
    "sha256": "deb2e20b483aafb2f61eea1b50f51f5a059bbd6da6199393ccd1805688d838ed"
  }
};

async function buildScalar61ExecutionDeclaration(input,readComplete,H){
  const roles=["publicC","sourceC","native_template","installed_spec","installation_common","parent_execution","parent_mse_gate","parent_reductions19_execution","parent_reductions19_gate","worker","supervisor","entry","observer","backends","execution_context","profile_template"];
  const checks=[],reads=[],raw={},pins={},clone=x=>JSON.parse(JSON.stringify(x));
  function need(ok,label){if(!ok)throw Error("scalar61 declaration: "+label);checks.push(label);}
  function plain(x){return x!==null&&typeof x==="object"&&!Array.isArray(x)&&Object.getPrototypeOf(x)===Object.prototype;}
  function same(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return false;}
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function pin(p,label){need(plain(p)&&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),label+" four fields");need(typeof p.path==="string"&&p.path&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=900000&&/^[a-f0-9]{64}$/.test(p.sha256),label+" normalized complete bounded physical identity");return clone(p);}
  function declared(map,p,label){need(plain(map)&&plain(map[p.path])&&same(id(map[p.path]),id(p))&&(!Object.hasOwn(map[p.path],"path")||map[p.path].path===p.path),label+" whole source declaration");}
  function fn(text,name){const found=[...text.matchAll(new RegExp("^def "+name+"\\([^\\n]*\\):\\n","gm"))];need(found.length===1,"unique actual Python function "+name);const start=found[0].index,body=start+found[0][0].length,next=/^def [A-Za-z_][A-Za-z_0-9]*\(/m.exec(text.slice(body));return text.slice(start,next?body+next.index:text.length);}
  need(plain(input)&&same(Object.keys(input).sort(),["roles","schema","source_publication_commit"])&&input.schema==="heptatorch.scalar61.execution-declaration-builder-input.v1","exact input");
  need(/^[a-f0-9]{40}$/.test(input.source_publication_commit)&&typeof readComplete==="function"&&H&&typeof H.identity==="function","explicit publication and complete reader");
  need(plain(input.roles)&&same(Object.keys(input.roles).sort(),roles.slice().sort()),"all sixteen source roles");
  for(const role of roles)pins[role]=pin(input.roles[role],role);
  for(const [role,p]of Object.entries(FIXED))need(same(pins[role],p),"fixed actual role "+role);
  need(new Set(roles.map(k=>pins[k].path)).size===16,"sixteen distinct paths");
  need(pins.publicC.path==="tools/public_tensor_training_f64_mse_reductions_v1/contract.json"&&pins.parent_execution.path==="tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json"&&pins.parent_reductions19_execution.path==="tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json","original canonical entry paths");
  for(const role of roles){const body=await readComplete(clone(pins[role]));need(typeof body==="string","whole UTF8 "+role);const actual=H.identity(body);need(same(id(actual),id(pins[role])),"complete three identities "+role);raw[role]=body;reads.push({role,pin:clone(pins[role]),whole_identity:id(actual)});}
  function obj(role){const v=JSON.parse(raw[role]);need(plain(v),role+" complete object");return v;}
  const P=obj("publicC"),S=obj("sourceC"),N=obj("native_template"),I=obj("installed_spec"),E=obj("parent_execution"),R=obj("parent_reductions19_execution"),O=obj("observer"),Q=obj("profile_template");
  need(P.schema==="heptatorch.training-unified.source-contract.v1"&&P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null&&P.old_image_qualification_transferred===false,"public source only");
  need(same(P.source_contract,pins.sourceC)&&same(P.native_template,pins.native_template)&&same(P.installed_package["heptatorch/profiles/training-native-source-contract.json"],pins.native_template)&&same(P.installed_package["heptatorch/profiles/training-source-spec.json"],pins.installed_spec),"complete installed source roles");
  pin(P.native_contract,"canonical native");
  need(P.native_contract.path!==pins.native_template.path&&same(id(P.native_contract),id(pins.native_template)),"immutable native alias has exact declared bytes");
  need(same(S.source,P.candidate_source)&&same(N.candidate_source,P.candidate_source)&&same(N.source_contract,pins.sourceC)&&S.native_execution_enabled===false&&N.native_execution_enabled===false&&N.actual_source_qualification===null,"complete current source/native chain");
  need(S.complete_counts.core_functions===4005&&S.complete_counts.objects===64&&S.complete_counts.external_calls<32768&&S.qualification_only_counts.external_calls<32768&&N.strict_external_call_limit===32768&&P.source_population.core_functions===4005,"original full object and relocation caps");
  need(I.schema==="heptatorch.public.training3997.source-spec.v1"&&same(I.source,P.candidate_source)&&I.profile===N.profile&&P.runtime_source_profile===N.profile&&I.native_image===null&&I.old_image_qualification_transferred===false&&same(I.f64_mse_scalar_broadcast,P.f64_mse_scalar_broadcast),"native profile is distinct from aggregate SOURCE label");
  for(const [label,D]of [["public",P],["parent execution",E]]){need(plain(D.production_files)&&plain(D.basis_files),label+" whole source maps");need(!Object.hasOwn(D.production_files,P.native_contract.path)&&!Object.hasOwn(D.basis_files,P.native_contract.path),label+" excludes active native path");}
  declared(P.production_files,pins.native_template,"native alias");
  need(same(P.production_files[pins.installation_common.path]||P.basis_files[pins.installation_common.path],pins.installation_common),"exact current installation loader");
  need(fn(raw.installation_common,"sources").includes('raw = inputs.read(ROOT / '+JSON.stringify(pins.publicC.path)+')'),"actual installation loader reads the exact current public contract path");
  need(E.schema==="heptatorch.training3997.original-populations.execution-contract.v1"&&E.status==="SOURCE_BOUND_ORIGINAL135_TYPED126_MSE21_SHARED1_REQUIRES_NEW3997_ACTUAL_EXECUTION"&&E.native_execution_enabled===false&&E.actual_native_qualification===null&&E.actual_Torch_qualification===null&&E.original_gate_populations_replaced===false&&E.old_image_qualification_transferred===false&&same(E.public_installation_contract,pins.publicC),"original execution source only");
  for(const k of ["candidate_source","source_contract","native_contract","native_template","source_population","packing_strategy","runtime_source_profile","runtime_source","installed_package","f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast"])need(Object.hasOwn(P,k)&&same(E[k],P[k]),"complete same-image parent field "+k);
  const original={original135:{status:"PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE",cases:135,comparisons:270,processes:12},typed126:{status:"PASS_FINITE_CUMSUM_OLD30_PLUS_TYPED92_PLUS_BINARY4_SAME_NEW_IMAGE",cases:126,comparisons:252,processes:10},MSE_shared:{status:"PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE",fixed_reference_cases:21,native_MSE_cases:15,shared_cases:1,comparisons:32,processes:6},old_images_or_saved_results_substituted:false,new19_population_is_separate:true};
  need(same(E.original_population_execution,original)&&E.cumsum126_gate.source_publication_commit===input.source_publication_commit,"all original270/252/32 and current publication");
  need(same(E.execution_modules.mse_run,pins.parent_mse_gate)&&same(E.mse_modules.supervisor,pins.parent_mse_gate),"complete original predecessor module");
  declared(E.production_files,pins.parent_mse_gate,"original MSE gate");declared(E.production_files,pins.backends,"original backends");
  need(fn(raw.parent_mse_gate,"prior_populations").startsWith("def prior_populations(C,inputs,spec,original135,typed126,proof):\n"),"original six-argument interface");

  const old19={reference_cases:19,native_per_cold:19,comparisons:38,MSE_calls_per_cold:21,backward_calls_per_cold:20,Saved_refusals_per_cold:3};
  need(R.schema==="heptatorch.f64-mse.reductions19.execution-source.v1"&&R.status==="SOURCE_ONLY_ACTUAL19_PENDING"&&R.actual_native_qualified===false&&R.actual_Torch_qualified===false&&R.old_populations_replaced===false&&same(R.counts,old19)&&R.process_seconds===600&&same(R.public_installation_contract,pins.publicC)&&same(R.candidate_source,P.candidate_source)&&same(R.native_contract,P.native_contract)&&same(R.runtime_profile,P.f64_mse_reductions)&&same(R.preserved_parent_execution,original),"entire same-image nineteen-case predecessor");
  need(R.source_publication_commit===input.source_publication_commit&&same(R.production_files.supervisor,pins.parent_reductions19_gate)&&same(R.basis_files.parent_execution_contract,pins.parent_execution)&&same(R.basis_files.parent_mse_gate,pins.parent_mse_gate)&&same(R.basis_files.backends,pins.backends),"nineteen-case executable source roles");
  need(O.schema==="heptatorch.f64-mse.scalar61.source-contract.v1"&&O.status==="SOURCE_ONLY_ACTUAL_GATE_PENDING"&&O.actual_native_qualified===false&&O.actual_Torch_qualified===false&&O.old_population_replaced===false,"independent scalar SOURCE");
  for(const role of ["worker","supervisor","entry","execution_context"])need(same(O.production_files[role],pins[role]),"observer exact executable "+role);
  need(same(O.production_files.image_profile,pins.profile_template)&&Q.source===null&&Q.schema==="heptatorch.f64-mse.scalar-broadcast-profile.v1"&&same(Q.function_component,O.function_component)&&same({...Q,source:P.candidate_source},P.f64_mse_scalar_broadcast),"only actual source fills the exact pending scalar profile");
  const counts={reference_cases:61,native_per_cold:61,comparisons:122,MSE_calls_per_cold:63,backward_calls_per_cold:62,Saved_refusals_per_cold:3};
  need(same({reference_cases:O.population.reference_cases,native_per_cold:O.population.native_per_cold,comparisons:O.population.comparisons,MSE_calls_per_cold:O.population.expected_MSE_calls_per_cold,backward_calls_per_cold:O.population.expected_backward_calls_per_cold,Saved_refusals_per_cold:O.population.Saved_refusals.length},counts)&&O.population.case_count===61,"entire original61/122/63/62/3 population");
  need(same(O.population.tracked_view_alias_cases,[46,47])&&same(O.population.Saved_refusals,[48,49,50])&&O.population.complete_old_19_135_126_21_and_shared_unchanged===true,"preserved view and Saved cases");
  const b=O.activation_boundary;need(b.prior_original135_comparisons===270&&b.prior_cumsum126_comparisons===252&&b.prior_fixed21_native15_comparisons===30&&b.prior_shared_mean_comparisons===2&&b.prior_reductions19_comparisons===38&&b.parent_prerequisite_gates_not_replaced===true&&b.process_seconds===600,"all original prerequisites and time limit");
  const found=[...raw.execution_context.matchAll(/COUNTS = dict\(([\s\S]*?)\)\n/g)],actual={};need(found.length===1,"one complete actual count declaration");
  for(const field of found[0][1].split(",")){const m=/^\s*([A-Za-z_][A-Za-z_0-9]*)\s*=\s*([0-9]+)\s*$/.exec(field);need(!!m&&!Object.hasOwn(actual,m[1]),"one integer context count");actual[m[1]]=Number(m[2]);}
  need(same(actual,counts),"actual context count equality");
  need(fn(raw.worker,"source_inputs")===fn(raw.supervisor,"source_inputs")&&raw.worker.includes(pins.execution_context.sha256)&&raw.supervisor.includes(pins.execution_context.sha256),"complete identical context loader");
  need(raw.execution_context.includes('E["schema"] == "heptatorch.f64-mse.scalar61.execution-source.v1"')&&raw.execution_context.includes('E["status"] == "SOURCE_ONLY_ACTUAL_SCALAR61_PENDING"')&&raw.execution_context.includes('E["process_seconds"] == 600')&&raw.execution_context.includes(pins.entry.sha256),"actual context schema/status/limit/entry");
  need(raw.worker.includes('choices=("scalar61",)')&&raw.supervisor.includes('value["actual_comparisons"] == 38')&&raw.supervisor.includes('gate.read_worker(inputs,child,backend')&&raw.supervisor.includes('gate.prior_populations(C,inputs,parent,roots[0],roots[1],proof)'),"actual full predecessor calls and unchanged61 worker");
  const result={
    schema:"heptatorch.f64-mse.scalar61.execution-source.v1",status:"SOURCE_ONLY_ACTUAL_SCALAR61_PENDING",
    actual_native_qualified:false,actual_Torch_qualified:false,old_populations_replaced:false,old_image_qualification_transferred:false,
    public_installation_contract:clone(pins.publicC),source_publication_commit:input.source_publication_commit,
    candidate_source:clone(P.candidate_source),source_contract:clone(P.source_contract),native_contract:clone(P.native_contract),
    runtime_profile:clone(P.f64_mse_scalar_broadcast),process_seconds:600,counts,
    production_files:{worker:clone(pins.worker),supervisor:clone(pins.supervisor)},
    basis_files:{installation_common:clone(pins.installation_common),entry:clone(pins.entry),observer_contract:clone(pins.observer),backends:clone(pins.backends),parent_execution_contract:clone(pins.parent_execution),parent_mse_gate:clone(pins.parent_mse_gate),parent_reductions19_execution:clone(pins.parent_reductions19_execution),parent_reductions19_gate:clone(pins.parent_reductions19_gate)},
    preserved_parent_execution:clone(original),preserved_reductions19_execution:clone(old19),
    complete_population_source:clone(O.population),known_SOURCE_blockers:clone(O.known_current_image_blockers),
    entry_points:{
      worker:{path:pins.worker.path,arguments:["--contract-sha256","--execution-sha256","--backend","--population","--side","--installation","--build","--dtype-runtime","--repository","--output"],population:"scalar61"},
      supervisor:{path:pins.supervisor.path,arguments:["--contract-sha256","--execution-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--original135","--typed126","--original-mse","--original19","--output"]},
      Prepared:clone(O.interface)},
    immutable_SOURCE_reads:{roles:roles.slice(),complete_input_count:16,no_canonical_active_native_contract_read:true,no_module_executed_by_builder:true},
    qualification:{source_declaration_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualified:false,original_gates_replaced:false}
  };
  need(same(Object.keys(result.production_files).sort(),["supervisor","worker"])&&same(Object.keys(result.basis_files).sort(),["backends","entry","installation_common","observer_contract","parent_execution_contract","parent_mse_gate","parent_reductions19_execution","parent_reductions19_gate"]),"exact two-production/eight-basis output");
  need(reads.length===16&&Object.values(result.production_files).concat(Object.values(result.basis_files)).every(p=>p.path!==P.native_contract.path),"complete16 reads without mutable native source");
  const text=JSON.stringify(result,null,2)+"\n";
  return {schema:"heptatorch.scalar61.complete-execution-declaration-generation.v1",SOURCE_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,execution_performed:false,reference_or_native_qualification_granted:false,checks:checks.length,complete_checks:checks,complete_input_reads:reads,output:{path:"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json",...H.identity(text),complete_utf8:text},native_canonical_SOURCE_read_performed:false,repository_write_performed:false,refs_written:false};
}
