/* SOURCE-only deterministic declaration builder. No filesystem/network/modules.
 * readComplete(pin) supplies an entire verified immutable UTF8 body.
 * H.identity(UTF8) uses the caller's fixed integrity helpers and returns
 * {blob_sha,bytes,sha256}. Exactly eight bodies are requested, in fixed order.
 * Final contracts must be supplied as real complete inputs, never placeholders.
 */
const ROOT19_ROLES=["publicC","parent_execution","parent_gate","worker","supervisor","entry","observer","backends"];
const ROOT19_FIXED={
  "worker": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/reductions19_worker.py",
    "blob_sha": "5ec02d49c561ffb1b67ca4e0839b4e277c975233",
    "bytes": 18206,
    "sha256": "1922270371af19cce6edaf843f9614d6d3684c316adfa0fba2cb4a93a3cbb424"
  },
  "supervisor": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/reductions19_run.py",
    "blob_sha": "31126f5854084470cef1403ade36423ce398b6ce",
    "bytes": 39051,
    "sha256": "deb2e20b483aafb2f61eea1b50f51f5a059bbd6da6199393ccd1805688d838ed"
  },
  "entry": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/entry.py",
    "blob_sha": "48fdeb163116f8223e4b21b773b504cfcc69c713",
    "bytes": 11489,
    "sha256": "8264afc3d9a7e979c8db23b465a358d9406044ff0623ffe5f132244cc151d829"
  },
  "observer": {
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/observers-contract.json",
    "blob_sha": "08a10039bc7664c5af7d32ddba6ca1244fa93e03",
    "bytes": 8497,
    "sha256": "4ac420d7f23a67b5059dbb3f5f1389a9480cc363d5e902c49d98123e21d2ff6e"
  },
  "backends": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/backends.py",
    "blob_sha": "eef9d1878b10bb85f46a5a50c39bcdad197311ab",
    "bytes": 12635,
    "sha256": "ca5f9612c2b12dc55390967d5f7dc7aa5d1f9974d8a4ce106e0087203fa8180c"
  },
  "parent_gate": {
    "path": "tests/public_tensor_training_f64_mse_reductions_v1/original_gates/mse_run.py",
    "blob_sha": "865e3809e5aeeedf3d40095b02e5924c70306513",
    "bytes": 32237,
    "sha256": "6d8ac83dbbfc2905db7d07bfe3da4ee0ed1832aaa4f847bafd69ac899d1b410e"
  }
};
const ROOT19_PUBLIC="tools/public_tensor_training_f64_mse_reductions_v1/contract.json";
const ROOT19_PARENT="tools/public_tensor_training_f64_mse_reductions_v1/original_gates/execution-contract.json";
const ROOT19_OUTPUT="tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json";

async function buildRoot19ExecutionDeclaration(input,readComplete,H){
  const ROOT19_SOURCE_PUBLICATION=input.source_publication_commit;
  const checks=[],reads=[],raws={},pins={};
  const clone=x=>JSON.parse(JSON.stringify(x));
  function need(ok,name){if(!ok)throw Error("Root19 declaration: "+name);checks.push(name);}
  function equal(a,b){
    if(a===b)return true;
    if(a===null||b===null||typeof a!==typeof b)return false;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
    if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));}
    return false;
  }
  function plain(x){return x!==null&&typeof x==="object"&&!Array.isArray(x)&&Object.getPrototypeOf(x)===Object.prototype;}
  function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function pathOK(p){return typeof p==="string"&&p&&!p.startsWith("/")&&!p.includes("\\")&&p.split("/").every(s=>s!==""&&s!=="."&&s!=="..");}
  function pin(p,label){
    need(plain(p)&&equal(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),label+" exact four pin fields");
    need(pathOK(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256),label+" complete normalized storage identity");
    return clone(p);
  }
  function json(role){const value=JSON.parse(raws[role]);need(plain(value),role+" complete JSON object");return value;}
  function declared(map,p,label){
    need(plain(map)&&Object.hasOwn(map,p.path),label+" declared physical source");
    need(plain(map[p.path])&&equal(id(map[p.path]),id(p))&&(!Object.hasOwn(map[p.path],"path")||map[p.path].path===p.path),label+" whole declared source identity");
  }
  function functionText(raw,name){
    const matches=[...raw.matchAll(new RegExp("^def "+name+"\\([^\\n]*\\):\\n","gm"))];
    need(matches.length===1,"unique actual Python function "+name);
    const start=matches[0].index,bodyStart=start+matches[0][0].length;
    const next=/^def [A-Za-z_][A-Za-z_0-9]*\(/m.exec(raw.slice(bodyStart));
    return raw.slice(start,next?bodyStart+next.index:raw.length);
  }
  need(plain(input)&&equal(Object.keys(input).sort(),["roles","schema","source_publication_commit"])&&input.schema==="heptatorch.root19.execution-declaration-builder-input.v1","exact input schema");
  need(/^[a-f0-9]{40}$/.test(ROOT19_SOURCE_PUBLICATION),"explicit actual current SOURCE publication");
  need(typeof readComplete==="function"&&H&&typeof H.identity==="function","explicit whole reader and fixed identity helper");
  need(plain(input.roles)&&equal(Object.keys(input.roles).sort(),ROOT19_ROLES.slice().sort()),"exact eight whole roles");
  for(const role of ROOT19_ROLES)pins[role]=pin(input.roles[role],role);
  need(pins.publicC.path===ROOT19_PUBLIC&&pins.parent_execution.path===ROOT19_PARENT,"exact public and parent execution paths");
  for(const [role,p]of Object.entries(ROOT19_FIXED))need(equal(pins[role],p),"published fixed source "+role);
  need(new Set(ROOT19_ROLES.map(k=>pins[k].path)).size===8,"eight distinct physical paths");
  for(const role of ROOT19_ROLES){
    const raw=await readComplete(clone(pins[role]));
    need(typeof raw==="string","complete UTF8 "+role);
    const got=H.identity(raw);
    need(plain(got)&&equal(id(got),id(pins[role])),"complete Git/bytes/SHA "+role);
    raws[role]=raw;reads.push({role,pin:clone(pins[role]),whole_identity:id(got)});
  }
  const P=json("publicC"),E=json("parent_execution"),O=json("observer");
  need(P.schema==="heptatorch.training-unified.source-contract.v1"&&P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null&&P.old_image_qualification_transferred===false,"public installation is SOURCE-only");
  need(E.schema==="heptatorch.training3997.original-populations.execution-contract.v1"&&E.status==="SOURCE_BOUND_ORIGINAL135_TYPED126_MSE21_SHARED1_REQUIRES_NEW3997_ACTUAL_EXECUTION"&&E.native_execution_enabled===false&&E.actual_native_qualification===null&&E.actual_Torch_qualification===null&&E.old_image_qualification_transferred===false&&E.original_gate_populations_replaced===false,"parent population declaration is exact SOURCE-only pending execution");
  need(equal(E.public_installation_contract,pins.publicC),"parent binds the entire current public declaration");
  for(const field of ["candidate_source","source_contract","native_contract","native_template","source_population","packing_strategy","runtime_source_profile","runtime_source","installed_package","f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast"])
    need(Object.hasOwn(P,field)&&equal(E[field],P[field]),"same complete public/parent field "+field);
  need(P.source_population.core_functions===4005&&equal(P.candidate_source,{bytes:13317100,sha256:"be4e137f02607c316b6b38cf9beda9d53a08656d416e997639a3e35c0c98490c"}),"actual scalar4005 source declaration");
  pin(P.source_contract,"SOURCE contract declaration");pin(P.native_contract,"native contract declaration");
  need(equal(id(P.native_contract),{blob_sha:"b5fca0b5d5335d27917e2082a13d2385892e234b",bytes:220056,sha256:"0d289126b16440d38ffae51775ccfc3378c358d5fd0f51f358781e8a20cdd8c4"}),"immutable scalar4005 native template declaration");
  for(const [label,D]of [["publicC",P],["parent_execution",E]]){
    need(plain(D.production_files)&&plain(D.basis_files),label+" complete SOURCE maps");
    need(!Object.hasOwn(D.production_files,P.native_contract.path)&&!Object.hasOwn(D.basis_files,P.native_contract.path),label+" excludes mutable canonical active-native path from SOURCE maps");
  }
  const template=P.installed_package["heptatorch/profiles/training-native-source-contract.json"];
  need(plain(template)&&template.path!==P.native_contract.path&&equal(id(template),id(P.native_contract)),"separate immutable package-native alias");
  declared(P.production_files,template,"immutable package template");
  for(const key of ["population_order","populations","actual_gate","MSE_actual_gate","typed_policy","clone_contract","new_training_default_policy"])
    need(equal(E[key],P.preserved_parent_obligations[key]),"whole inherited obligation "+key);
  need(equal(E.historical_original_cumsum126_gate,P.preserved_parent_obligations.cumsum126_gate),"historical126 declaration remains explicit");
  need(E.cumsum126_gate.source_publication_commit===ROOT19_SOURCE_PUBLICATION,"parent binds actual repaired SOURCE publication");
  const predecessorCounts={
    original135:{status:"PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE",cases:135,comparisons:270,processes:12},
    typed126:{status:"PASS_FINITE_CUMSUM_OLD30_PLUS_TYPED92_PLUS_BINARY4_SAME_NEW_IMAGE",cases:126,comparisons:252,processes:10},
    MSE_shared:{status:"PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE",fixed_reference_cases:21,native_MSE_cases:15,shared_cases:1,comparisons:32,processes:6},
    old_images_or_saved_results_substituted:false,new19_population_is_separate:true
  };
  need(equal(E.original_population_execution,predecessorCounts),"complete original135/126/21/shared population counts270/252/32 and12/10/6 processes");
  need(equal(E.execution_modules.mse_run,pins.parent_gate)&&equal(E.mse_modules.supervisor,pins.parent_gate),"actual parent gate identity in both module roles");
  declared(E.production_files,pins.parent_gate,"parent prior population gate");
  declared(E.production_files,pins.backends,"unchanged actual backends");
  const priorInterface={path:pins.parent_gate.path,function:"prior_populations",positional_arguments:["C","inputs","spec","original135","typed126","proof"]};
  need(equal(E.entry_points.prior_populations,priorInterface)&&E.entry_points.MSE_shared.path===pins.parent_gate.path,"complete actual six-argument prior-population interface");
  need(functionText(raws.parent_gate,"prior_populations").startsWith("def prior_populations(C,inputs,spec,original135,typed126,proof):\n"),"actual parent function has exactly six positional arguments");
  const workerSource=functionText(raws.worker,"source_inputs"),supervisorSource=functionText(raws.supervisor,"source_inputs");
  need(workerSource===supervisorSource,"whole worker/supervisor SOURCE loader identical");
  need(workerSource.includes('execution["schema"]=="heptatorch.f64-mse.reductions19.execution-source.v1"')
    &&workerSource.includes('execution["status"]=="SOURCE_ONLY_ACTUAL19_PENDING"')
    &&workerSource.includes('execution["process_seconds"]==600'),"exact schema/status/600-second limit from actual worker");
  const matches=[...workerSource.matchAll(/execution\["counts"\]==dict\(([\s\S]*?)\),\n/g)];
  need(matches.length===1,"unique exact worker count dictionary");
  const counts={};
  for(const field of matches[0][1].split(",")){
    const m=/^\s*([A-Za-z_][A-Za-z_0-9]*)\s*=\s*([0-9]+)\s*$/.exec(field);
    need(!!m&&!Object.hasOwn(counts,m[1]),"one exact integer worker count");
    counts[m[1]]=Number(m[2]);
  }
  need(O.schema==="heptatorch.f64-mse.reductions19.source-contract.v1"&&O.actual_native_qualified===false&&O.actual_Torch_qualified===false&&O.old_population_replaced===false,"original observer SOURCE contract");
  need(equal(O.production_files.entry,pins.entry),"observer exact Prepared entry");
  need(equal(P.new_reductions_population.observer_contract,pins.observer)&&P.new_reductions_population.case_count===19&&P.new_reductions_population.exact_two_cold_comparisons===38,"public contract preserves full19 observer");
  const fromObserver={reference_cases:O.population.reference_cases,native_per_cold:O.population.native_per_cold,comparisons:O.population.comparisons,MSE_calls_per_cold:O.population.expected_MSE_calls_per_cold,backward_calls_per_cold:O.population.expected_backward_calls_per_cold,Saved_refusals_per_cold:O.population.Saved_refusals.length};
  need(equal(counts,fromObserver)&&equal(counts,{reference_cases:19,native_per_cold:19,comparisons:38,MSE_calls_per_cold:21,backward_calls_per_cold:20,Saved_refusals_per_cold:3}),"actual worker and original observer exact19/38/21/20/3");
  need(equal(O.population.Saved_refusals,[11,12,18])&&equal(O.population.shared_training_cases,[15,16])&&O.population.steps_per_shared_case===2,"original Saved and shared-case identities");
  const boundary=O.activation_boundary;
  need(boundary.parent_prerequisite_gates_not_replaced===true&&boundary.prior_original135_comparisons===270&&boundary.prior_cumsum126_comparisons===252&&boundary.prior_fixed21_native15_comparisons===30&&boundary.prior_shared_mean_comparisons===2,"original observer retains all predecessor comparisons");
  for(const sig of ["def prepare(repository, contract_path, contract_sha256):","    def collect_native(self, api, runtime, provenance, binding, retained):","    def collect_reference(self, torch, provenance, retained):","    def compare(self, reference, cold_a, cold_b, binding, retained):"])
    need(raws.entry.includes(sig+"\n"),"actual Prepared API "+sig.trim());
  need(raws.supervisor.includes("gate.prior_populations(C,inputs,parent,roots[0],roots[1],proof)"),"actual supervisor invokes unchanged six-argument gate");
  need(raws.worker.includes('C.decode(observation_raw)')&&raws.worker.includes('observation_raw==C.encode(report["complete_component_result"])'),"published worker keeps strict JSON decode and original encoded-result equality");
  const result={
    schema:"heptatorch.f64-mse.reductions19.execution-source.v1",
    status:"SOURCE_ONLY_ACTUAL19_PENDING",
    actual_native_qualified:false,actual_Torch_qualified:false,
    old_populations_replaced:false,old_image_qualification_transferred:false,
    public_installation_contract:clone(pins.publicC),
    source_publication_commit:ROOT19_SOURCE_PUBLICATION,
    candidate_source:clone(P.candidate_source),source_contract:clone(P.source_contract),
    native_contract:clone(P.native_contract),runtime_profile:clone(P.f64_mse_reductions),
    process_seconds:600,counts,
    production_files:{worker:clone(pins.worker),supervisor:clone(pins.supervisor)},
    basis_files:{entry:clone(pins.entry),observer_contract:clone(pins.observer),backends:clone(pins.backends),parent_execution_contract:clone(pins.parent_execution),parent_mse_gate:clone(pins.parent_gate)},
    preserved_parent_execution:clone(predecessorCounts),predecessor_interface:clone(priorInterface),
    entry_points:{
      worker:{path:pins.worker.path,arguments:["--contract-sha256","--execution-sha256","--backend","--population","--side","--installation","--build","--dtype-runtime","--repository","--output"],population:"reductions19"},
      supervisor:{path:pins.supervisor.path,arguments:["--contract-sha256","--execution-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--original135","--typed126","--original-mse","--output"]},
      Prepared:clone(O.interface)
    },
    complete_population_source:clone(O.population),
    immutable_SOURCE_reads:{roles:ROOT19_ROLES.slice(),complete_input_count:8,no_canonical_active_native_contract_read:true,no_module_executed_by_builder:true},
    qualification:{source_declaration_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualified:false,original_gates_replaced:false}
  };
  need(equal(Object.keys(result.production_files).sort(),["supervisor","worker"])&&equal(Object.keys(result.basis_files).sort(),["backends","entry","observer_contract","parent_execution_contract","parent_mse_gate"]),"output exact two-production/five-basis role census");
  need(Object.values(result.production_files).concat(Object.values(result.basis_files)).every(p=>p.path!==P.native_contract.path),"no mutable active native contract added to execution SOURCE reads");
  need(reads.length===8,"all and only eight complete input callbacks");
  const raw=JSON.stringify(result,null,2)+"\n",got=H.identity(raw);
  need(plain(got)&&/^[0-9a-f]{40}$/.test(got.blob_sha)&&Number.isSafeInteger(got.bytes)&&got.bytes>0&&/^[0-9a-f]{64}$/.test(got.sha256),"complete deterministic output identity");
  return {schema:"heptatorch.root19.complete-execution-declaration-generation.v1",
    SOURCE_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,
    execution_performed:false,reference_or_native_qualification_granted:false,
    checks:checks.length,complete_checks:checks,complete_input_reads:reads,
    output:{path:ROOT19_OUTPUT,...id(got),complete_utf8:raw},
    native_canonical_SOURCE_read_performed:false,repository_write_performed:false,refs_written:false};
}
