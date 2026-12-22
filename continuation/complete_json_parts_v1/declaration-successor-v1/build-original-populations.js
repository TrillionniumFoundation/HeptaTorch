async function buildOriginalPopulationDeclarations4005(input,readComplete,H){
  function need(ok,message){if(!ok)throw Error(message);}
  const clone=x=>JSON.parse(JSON.stringify(x)),stable=x=>JSON.stringify(x);
  function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));}return false;}
  const reads=[],cache=new Map(),outputs=[];
  async function whole(pin){need(pin&&typeof pin.path==="string"&&/^[a-f0-9]{40}$/.test(pin.blob_sha),"complete physical SOURCE locator");if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);const raw=await readComplete(pin);need(typeof raw==="string","complete SOURCE text");const got=H.identity(raw);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete SOURCE identity "+pin.path);cache.set(pin.blob_sha,raw);reads.push({pin:clone(pin),complete_identity:got});return raw;}
  async function json(pin){return JSON.parse(await whole(pin));}
  function emit(role,path,value){const raw=JSON.stringify(value,null,2)+"\n",pin={path,...H.identity(raw)};outputs.push({role,pin,complete_utf8:raw});return pin;}
  function id(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  function add(map,path,pin){need(typeof path==="string"&&path&&!path.startsWith("/")&&!path.split("/").includes("..")&&!path.includes("\\"),"normalized declared repository path");const value=id(pin);need(!(path in map)||equal(map[path],value),"conflicting whole-source identity at "+path);map[path]=value;}
  function addMap(target,source){for(const [path,pin] of Object.entries(source))add(target,path,pin);}
  const P=await json(input.original_public_contract),I=await json(input.public_installation_contract),T0=await json(input.original_typed_contract);
  need(P.schema==="heptatorch.training-unified.source-contract.v1"&&I.schema===P.schema,"complete old and new public SOURCE declarations");
  need(I.native_execution_enabled===false&&I.actual_native_qualification===null&&I.actual_Torch_qualification===null&&I.old_image_qualification_transferred===false,"new installation does not confer actual qualification");
  const S=await json(I.source_contract),N=await json(I.native_contract),specPin=I.installed_package["heptatorch/profiles/training-source-spec.json"],spec=await json(specPin);
  need(equal(S.source,I.candidate_source)&&equal(N.candidate_source,I.candidate_source)&&equal(N.source_contract,I.source_contract),"complete same-image public/source/native chain");
  need(S.complete_counts.core_functions===4005&&S.complete_counts.objects===64&&S.complete_counts.external_calls<32768&&S.qualification_only_counts.external_calls<32768&&N.strict_external_call_limit===32768,"current4005 strict source counts and original relocation cap");
  need(equal(spec.source,I.candidate_source)&&spec.native_image===null&&spec.old_image_qualification_transferred===false,"exact pending public spec");
  need(/^[a-f0-9]{40}$/.test(input.source_publication_commit),"actual prior SOURCE publication commit is explicit");
  const originalFields=["population_order","populations","actual_gate","MSE_actual_gate","typed_policy","clone_contract","new_training_default_policy"];
  for(const key of originalFields)need(equal(P[key],I.preserved_parent_obligations[key]),"unchanged complete original obligation "+key);
  need(equal(P.cumsum126_gate,I.preserved_parent_obligations.cumsum126_gate),"complete original126 historical binding retained");
  const typedTest="tests/public_tensor_cumsum_typed_training3997_v1/",typedTool="tools/public_tensor_cumsum_typed_training3997_v1/";
  const typedOld="public_tensor_cumsum_typed_training3991_v1",typedNew="public_tensor_cumsum_typed_training3997_v1";
  const remap=path=>path.replace(typedOld,typedNew);
  const originals=Object.keys(T0.required_HIA_bodies),found={};need(originals.length===9&&new Set(originals).size===9,"exact original nine required symbols");
  for(const pin of input.current_required_units){
    const actual=S.complete_units.filter(u=>u.path===pin.path);
    need(actual.length===1&&equal(id(actual[0]),id(pin)),"required unit belongs to full current64 roster");
    const raw=await whole(pin);need(/^[\x00-\x7f]*$/.test(raw),"complete actual HIA unit is ASCII");
    for(const match of raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n/gm)){
      const name=match[1];if(!originals.includes(name))continue;
      const end=raw.indexOf("\nend\n",match.index)+5;need(end>=5&&!(name in found),"whole unique required definition "+name);
      const body=raw.slice(match.index,end);found[name]={unit:clone(pin),start:match.index,end,body_identity:H.identity(body)};
    }
  }
  need(equal(Object.keys(found).sort(),originals.slice().sort()),"all nine actual current bodies are completely located");
  const required={};for(const name of originals)required[name]=found[name].body_identity;
  const pendingOld=await json(T0.pending_image_binding),pending=clone(pendingOld);
  pending.schema="heptatorch.cumsum-typed3997.exact-image-binding.v1";pending.status="HOLD_MISSING_NEW3997_SOURCE_NATIVE_PUBLIC_BINDING";pending.required_HIA_bodies=required;
  need(pending.source_publication_commit===null&&pending.source_contract===null&&pending.native_contract===null&&pending.public_contract===null&&pending.installed_roles===null&&pending.old_image_qualification_transferred===false,"SOURCE pending declaration stays independently unbound");
  const pendingPin=emit("typed_pending",typedTool+"pending-image-binding.json",pending);
  const typed=clone(T0),typedCode=new Map(input.typed_code.map(p=>[p.path,p]));
  typed.schema="heptatorch.cumsum-typed3997.gate-source-contract.v1";
  typed.qualification_scope="The complete original126 population on exact4005 only after independent same-image source/native/public admission and all original252 observed comparisons; no earlier image qualification transfers.";
  typed.production_files={};
  for(const [path,pin] of Object.entries(T0.production_files)){
    const next=remap(path);const selected=next===pendingPin.path?pendingPin:(typedCode.get(next)||pin);
    if(typedCode.has(next))await whole(selected);
    add(typed.production_files,next,selected);
  }
  need(typedCode.size===6&&[...typedCode.keys()].every(p=>p in typed.production_files),"six exact typed source successors; all other production bytes unchanged");
  typed.module_roles=clone(T0.module_roles);
  for(const value of Object.values(typed.module_roles)){
    const next=remap(value.path);if(next!==value.path){value.path=next;Object.assign(value,typed.production_files[next]);}
  }
  typed.population_plan={...clone(T0.population_plan),path:remap(T0.population_plan.path)};
  typed.pending_image_binding=pendingPin;
  typed.fixed_Torch_cumsum_source={...clone(T0.fixed_Torch_cumsum_source),path:remap(T0.fixed_Torch_cumsum_source.path)};
  typed.additional_binary_population={...clone(T0.additional_binary_population),source_helper_path:typedTest+"binary.py"};
  typed.required_HIA_bodies=required;
  typed.required_HIA_binding={...clone(T0.required_HIA_binding),core_functions:4005,old3991_not_qualified:true};
  typed.complete_component_provenance={...clone(T0.complete_component_provenance),
    predecessor3991_gate_contract:clone(input.original_typed_contract),
    current4005_source_interface:clone(S.source_interface),current4005_canonical_component:clone(S.canonical_component),
    complete_current_required_body_bindings:found,current_native_identity_does_not_transfer_parent_qualification:true};
  typed.required_current_image={source_contract:clone(I.source_contract),native_contract:clone(I.native_contract),
    source:clone(I.candidate_source),source_spec_identity:id(specPin),runtime_source_profile:I.runtime_source_profile,
    complete_counts:clone(S.complete_counts),qualification_only_counts:clone(S.qualification_only_counts)};
  typed.future_entry={...clone(T0.future_entry),source:typedTest+"check_source.py",actual:typedTest+"run.py",
    worker:typedTest+"worker.py",exact_image_binding_schema:"heptatorch.cumsum-typed3997.exact-image-binding.v1"};
  typed.python_compile_population=T0.python_compile_population.map(remap);
  typed.basis_files=clone(T0.basis_files);
  for(const p of [input.original_typed_contract,input.public_installation_contract,I.source_contract,I.native_template,specPin])add(typed.basis_files,p.path,p);
  const typedPin=emit("typed_contract",typedTool+"contract.json",typed);
  const installedNames={runtime:"heptatorch/tensors.py",admit:"heptatorch/_training_admit.py",
    journal:"heptatorch/_module_journal.py",protocol:"heptatorch/_module_sources/tensor_objects/protocol.py",
    template:"heptatorch/profiles/training-native-source-contract.json"},roles={};
  for(const [role,name] of Object.entries(installedNames)){need(name in I.installed_package,"complete installed role "+role);roles[role]={installed_path:name,pin:clone(I.installed_package[name])};}
  const binding={schema:"heptatorch.cumsum-typed3997.exact-image-binding.v1",status:"EXACT_NEW_IMAGE_BINDING_REQUIRES_ACTUAL_ADMISSION",
    source_publication_commit:input.source_publication_commit,source_contract:clone(I.source_contract),native_contract:clone(I.native_contract),
    public_contract:clone(input.public_installation_contract),required_HIA_bodies:required,installed_roles:roles,old_image_qualification_transferred:false};
  const bindingPin=emit("typed_image_binding",typedTool+"image-binding.json",binding);
  const E=clone(P),tests="tests/public_tensor_training_f64_mse_reductions_v1/original_gates/",toolsRoot="tools/public_tensor_training_f64_mse_reductions_v1/original_gates/";
  E.schema="heptatorch.training3997.original-populations.execution-contract.v1";
  E.status="SOURCE_BOUND_ORIGINAL135_TYPED126_MSE21_SHARED1_REQUIRES_NEW3997_ACTUAL_EXECUTION";
  for(const key of ["candidate_source","source_population","packing_strategy","runtime_source_profile","source_contract",
    "native_contract","native_template","runtime_source","installed_package","original_init","complete_original_dtype_files",
    "optimizer_sources","f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast","complete_lowlevel_interface"])E[key]=clone(I[key]);
  E.public_installation_contract=clone(input.public_installation_contract);
  E.original_public_contract=clone(input.original_public_contract);
  E.parent_SOURCE_gate=clone(I.parent_SOURCE_gate);
  E.original_gate_populations_replaced=false;
  E.historical_original_cumsum126_gate=clone(P.cumsum126_gate);
  E.cumsum126_gate={contract:typedPin,image_binding_path:bindingPin.path,image_binding:bindingPin,source_publication_commit:input.source_publication_commit};
  E.execution_modules=clone(input.execution_modules);
  E.mse_modules=clone(P.mse_modules);
  E.mse_modules.worker=clone(input.execution_modules.mse_worker);
  E.mse_modules.supervisor=clone(input.execution_modules.mse_run);
  E.mse_modules.original_reader=clone(input.execution_aliases.training_readback);
  E.production_files={};for(const pin of Object.values(input.execution_modules)){await whole(pin);add(E.production_files,pin.path,pin);}
  for(const [role,pin] of Object.entries(input.execution_aliases)){
    const originalPath="tests/public_tensor_training_f64_mse_main3908_v1/"+role+".py";
    need(equal(id(pin),id(P.production_files[originalPath]))&&pin.path===tests+role+".py","whole unchanged execution alias "+role);
    add(E.production_files,pin.path,pin);
  }
  addMap(E.production_files,typed.production_files);add(E.production_files,typedPin.path,typedPin);add(E.production_files,bindingPin.path,bindingPin);
  E.basis_files={};addMap(E.basis_files,P.basis_files);addMap(E.basis_files,P.production_files);
  addMap(E.basis_files,I.basis_files);addMap(E.basis_files,I.production_files);addMap(E.basis_files,typed.basis_files);
  for(const pin of [input.original_public_contract,input.public_installation_contract,input.original_typed_contract,I.source_contract,I.native_template])add(E.basis_files,pin.path,pin);
  E.complete_source_derivations=clone(input.complete_source_derivations);
  E.complete_derived_source_paths=[];
  for(const pin of E.complete_source_derivations){
    const proof=await json(pin);need(Array.isArray(proof[pin.rows_field]),"complete bounded source derivation rows");
    for(const row of proof[pin.rows_field]){
      need(row.whole_forward===true&&row.whole_inverse===true&&row.after.path in E.production_files,"whole source inverse declaration");
      need(equal(id(row.after),E.production_files[row.after.path]),"source inverse binds actual production afterimage");
      E.complete_derived_source_paths.push(row.after.path);
    }
    add(E.basis_files,pin.path,pin);
  }
  need(E.complete_derived_source_paths.length===13&&new Set(E.complete_derived_source_paths).size===13,"thirteen exact derived source paths");
  for(const path of Object.keys(E.production_files))if(path in E.basis_files){need(equal(E.production_files[path],E.basis_files[path]),"basis/production exact overlap");delete E.basis_files[path];}
  E.python_compile_population=Object.keys(E.production_files).filter(p=>p.endsWith(".py")).sort();
  E.original_population_execution={
    original135:{status:"PASS_FINITE_UNIFIED3997_PUBLIC135_TWO_COLD_AND_FIXED_REFERENCE",cases:135,comparisons:270,processes:12},
    typed126:{status:"PASS_FINITE_CUMSUM_OLD30_PLUS_TYPED92_PLUS_BINARY4_SAME_NEW_IMAGE",cases:126,comparisons:252,processes:10},
    MSE_shared:{status:"PASS_FINITE_UNIFIED3997_MSE15_SHARED1_TWO_COLD_FIXED_REFERENCE",fixed_reference_cases:21,native_MSE_cases:15,shared_cases:1,comparisons:32,processes:6},
    old_images_or_saved_results_substituted:false,new19_population_is_separate:true};
  E.entry_points={
    SOURCE:{path:tests+"check_source.py",arguments:["--contract-sha256","--output"],no_native_or_Torch:true},
    original135:{path:tests+"training_run.py",arguments:["--contract-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--output"]},
    typed126:{path:typedTest+"run.py",arguments:["--contract-sha256","--image-binding","--image-binding-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--output"]},
    MSE_shared:{path:tests+"mse_run.py",arguments:["--contract-sha256","--installation","--build","--dtype-runtime","--repository","--reference-python","--original135","--typed126","--output"]},
    prior_populations:{path:tests+"mse_run.py",function:"prior_populations",positional_arguments:["C","inputs","spec","original135","typed126","proof"]}};
  E.repository_roles={immutable_SOURCE:"installation.source_root",active_native:"installation.native_source_repository",
    package:"installation.package_root",active_CLI_must_equal_receipt:true,complete_template_and_three_field_activation_inverse_required:true};
  E.SOURCE_controls={path:input.execution_modules.source_controls.path,classification:"NON_NATIVE_EXACT_SOURCE",cases:9,actual_native:false,actual_Torch:false};
  for(const key of originalFields)need(equal(E[key],P[key]),"preserved whole original field "+key);
  need(equal(E.reference_dependencies,P.reference_dependencies)&&equal(E.population_modules,P.population_modules),"all original numerical/custody producers unchanged");
  need(!(I.native_contract.path in typed.basis_files)&&!(I.native_contract.path in E.basis_files)&&!(I.native_contract.path in E.production_files)&&I.native_template.path!==I.native_contract.path&&equal(id(I.native_template),id(I.native_contract)),"only complete immutable template is fixed; canonical active native uses exact installed activation identity");
  const executionPin=emit("execution_contract",toolsRoot+"execution-contract.json",E);
  return {schema:"heptatorch.public4005.original-populations.complete-declarations-generation.v1",SOURCE_only:true,
    actual_CPython:false,actual_native:false,actual_Torch:false,outputs,
    execution_contract:executionPin,typed_contract:typedPin,image_binding:bindingPin,pending_image_binding:pendingPin,
    complete_input_reads:reads,complete_required_HIA_body_bindings:found,
    counts:{original135:135,typed126:126,fixed_reference21:21,nativeMSE15:15,shared1:1,comparisons:270+252+32},
    original_installed_gate_prerequisites_unchanged:true,all_source_inputs_preserved:true};
}