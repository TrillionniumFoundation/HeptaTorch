function reviewAbsIntegrationSource(input,U) {
 const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
 const p=input.complete_parent_sources,o=input.complete_result,f=o.files,checks=[],identityCache=new Map();
 function identity(raw){if(!identityCache.has(raw))identityCache.set(raw,U.identity(raw));return identityCache.get(raw);}
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error("abs integration: "+label);}
 function same(a,b){if(typeof a!==typeof b)return false;if(typeof a==="number")return Object.is(a,b);if(a===null||b===null||typeof a!=="object")return a===b;const ak=Object.keys(a),bk=Object.keys(b);return Array.isArray(a)===Array.isArray(b)&&ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
 function id(raw,pin,label){const x=identity(raw);need(x.bytes===pin.bytes&&x.sha256===pin.sha256,label);}
 function def(raw,name){const re=new RegExp("^def "+name+"\\(","gm"),hits=[...raw.matchAll(re)];need(hits.length===1,"one complete top-level def "+name);const at=hits[0].index,tail=raw.slice(at+1),next=/^def /m.exec(tail);return raw.slice(at,next?at+1+next.index:undefined).trimEnd();}
 function occurrence(raw,s){return raw.split(s).length-1;}
 need(o.schema==="heptatorch.public.abs-complete-integration-source.v1"&&o.status==="PASS_COMPLETE_ABS_INTEGRATION_SOURCE_DERIVATION_ONLY","exact source-only result");
 need(Object.keys(f).length===25&&Object.keys(o.complete_file_derivations).length===23,"25 complete production files,23 complete parent derivations");
 need(Object.keys(input.expected_parent_identities).length===25,"25 exact selected parent inputs");
 for(const [path,pin]of Object.entries(input.expected_parent_identities))id(p[path],pin,"whole immutable parent "+path);
 need(Object.keys(input.expected_production_identities).length===25,"25 expected afterimages");
 for(const [path,pin]of Object.entries(input.expected_production_identities))id(f[path],pin,"whole frozen production "+path);
 let editCount=0;
 for(const [path,d]of Object.entries(o.complete_file_derivations)){
  id(p[path],d.parent_identity,"ledger parent identity "+path);id(f[path],d.current_identity,"ledger current identity "+path);
  if("complete_parent" in d)need(d.complete_parent===p[path]&&d.complete_current===f[path],"whole phase-A embedded before/after "+path);
  let forward=p[path];
  for(const [index,e]of d.complete_edits.entries()){
   need(Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward coordinate "+path+" "+index);
   forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);editCount++;
  }
  let inverse=f[path];
  for(const [index,e]of [...d.complete_edits].reverse().entries()){
   need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse coordinate "+path+" "+index);
   inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
  }
  need(forward===f[path]&&inverse===p[path]&&d.whole_forward_and_inverse===true,"whole two-way file equality "+path);
 }
 need(editCount===58,"all58 exact production edits");
 need(same(o.exact_new_paths,[N+"abs-extension.json",T+"abs_source.py"]),"only two new source files");
 const parentFixture=JSON.parse(p[T+"autograd-fixtures.json"]),fixture=JSON.parse(f[T+"autograd-fixtures.json"]),actions=fixture.cases.flatMap(c=>c.actions);
 need(parentFixture.cases.length===40&&fixture.cases.length===48,"40 original and8 appended cases");
 for(let i=0;i<40;i++)need(same(parentFixture.cases[i],fixture.cases[i]),"whole original case with Object.is numbers "+i);
 need(same(parentFixture.host_rejections,fixture.host_rejections.slice(0,18)),"all18 existing complete host refusals retained");
 need(same(fixture.host_rejections.slice(18),[{name:"closed_abs_method",type:"RuntimeError"},{name:"closed_abs_operator",type:"RuntimeError"}]),"two exact appended closed abs host boundaries");
 need(f[R+"fixtures.json"]===f[T+"autograd-fixtures.json"],"one whole fixture source for native and Torch");
 const countCaptures=actions.filter(a=>a.expected!==undefined&&a.expected!==null).length+2;
 need(actions.length===608&&countCaptures===334&&fixture.host_rejections.length===20,"actual fixture action/capture/host census");
 const addedActions=fixture.cases.slice(40).flatMap(c=>c.actions);
 need(addedActions.length===100&&addedActions.filter(a=>a.expected!==undefined&&a.expected!==null).length===57,"exact new100 actions57 captures");
 need(actions.filter(a=>a.op==="grad").length===113&&addedActions.filter(a=>a.op==="grad").length===18,"113 explicit real gradient reads,18 appended");
 need(addedActions.filter(a=>a.op==="abs").length===11,"eleven source-owned abs actions");
 const statuses=actions.filter(a=>a.native_status!==undefined).map(a=>a.native_status);
 need(same(statuses,[5,2,5,2,2,10]),"same six native refusal codes and order");
 id(input.complete_baseline,input.baseline_identity,"whole existing baseline fixture");
 need(JSON.parse(input.complete_baseline).cases.length===8,"all original8 baseline cases retained");
 const contract=JSON.parse(f[N+"contract.json"]),oldContract=JSON.parse(p[N+"contract.json"]),reference=JSON.parse(f[R+"source-contract.json"]),oldReference=JSON.parse(p[R+"source-contract.json"]),pkg=JSON.parse(f[N+"package-contract.json"]),spec=JSON.parse(f[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
 for(const [path,pin]of Object.entries(contract.production_files)){
  if(path in f)id(f[path],pin,"contract current production pin "+path);else need(same(pin,oldContract.production_files[path]),"whole unchanged production pin "+path);
 }
 need(Object.keys(contract.production_files).length===Object.keys(oldContract.production_files).length+2,"complete previous contract population plus2 new source paths");
 for(const [rel,pin]of Object.entries(contract.installed_package)){
  const path=N+"package/"+rel;
  if(path in f)id(f[path],pin,"installed current package pin "+rel);else need(same(pin,oldContract.installed_package[rel]),"installed unchanged helper "+rel);
  need(same(pin,pkg.installed_package[rel]),"installer and frontend package agree "+rel);
 }
 need(Object.keys(pkg.installed_package).length===11&&pkg.installed_files===11,"all eleven installed sources retained");
 for(const k of ["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts","current3908_integration","getw_provider_source_repair"])
  need(same(contract[k],oldContract[k]),"entire unmodified prerequisite "+k);
 need(contract.planned_finite_application.autograd_cases_per_side===48&&contract.planned_finite_application.fixture_actions_per_side===608&&contract.planned_finite_application.public_captures_per_side===334&&contract.planned_finite_application.host_only_rejections_per_side===20,"current complete finite application plan");
 need(same(contract.planned_finite_application.native_validation_refusals_per_side,statuses),"original six exact native codes in plan");
 need(contract.planned_finite_application.appended_cases_per_side===32&&contract.planned_finite_application.native_sessions_per_side===3,"48 total including original16 plus32 and same3 sessions");
 need(contract.planned_reference.complete_cases===48&&contract.planned_reference.complete_actions===608&&contract.planned_reference.complete_captures===334&&contract.planned_reference.original_eleven_predicates===11,"complete pinned reference population and provenance count");
 need(same(contract.canonical_publication_scope.created_node_operations,spec.autograd_contract.created_node_operations)&&contract.canonical_publication_scope.created_node_operations.includes(54)&&!contract.canonical_publication_scope.created_node_operations.includes(26),"recorded graph kind54 is distinct from unary operation26");
 id(f[T+"autograd-fixtures.json"],contract.autograd_fixture,"native complete fixture pin");
 id(f[R+"source-contract.json"],contract.reference_contract,"current reference contract pin");
 id(f[N+"source-derivations.json"],contract.source_derivations,"whole current lineage pin");
 for(const [path,pin]of Object.entries(reference.complete_reference_files))id(path in f?f[path]:p[path],pin,"complete reference source pin "+path);
 need(Object.keys(reference.complete_reference_files).length===6,"all six reference sources including warning controls");
 for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])
  need(same(reference[k],oldReference[k]),"exact original reference obligation "+k);
 need(reference.finite_population.cases===48&&reference.finite_population.actions===608&&reference.finite_population.captures===334&&reference.finite_population.semantic_refusals===6&&reference.finite_population.native_host_only_boundaries===20,"complete reference finite population");
 need(same(contract.local_gradient_warning_observation.policy,oldContract.local_gradient_warning_observation.policy),"whole warning policy unchanged");
 need(same(contract.local_gradient_warning_observation.source_controls,oldContract.local_gradient_warning_observation.source_controls),"unchanged complete warning controls identity");
 need(same(contract.local_gradient_warning_observation.reference_contract,contract.reference_contract),"warning policy points to current complete reference contract");
 need(same(contract.local_gradient_warning_observation.original_numeric_fixture,oldContract.local_gradient_warning_observation.original_numeric_fixture),"historical warning fixture identity not relabeled");
 for(const path of [R+"reference.py",R+"read.py"]){
  const begin=p[path].indexOf("GRADIENT_ACCESS_SCHEMA ="),end=p[path].indexOf("\ndef verify_gradient_access("),newBegin=f[path].indexOf("GRADIENT_ACCESS_SCHEMA ="),newEnd=f[path].indexOf("\ndef verify_gradient_access(");
  need(begin>=0&&end>begin&&f[path].slice(newBegin,newEnd)===p[path].slice(begin,end),"whole warning constant/policy block "+path);
  need(def(f[path],"verify_gradient_access")===def(p[path],"verify_gradient_access"),"whole exact warning validator "+path);
 }
 need(def(f[R+"reference.py"],"observed_gradient")===def(p[R+"reference.py"],"observed_gradient"),"single real gradient access helper byte-identical");
 need(def(f[R+"read.py"],"read_gradient_access")===def(p[R+"read.py"],"read_gradient_access"),"pure actual target/state/retain warning join byte-identical");
 need(occurrence(f[R+"reference.py"],"            gradient = tensor.grad")===1,"one exact actual Tensor.grad expression");
 need(!Object.keys(f).includes(R+"warning_controls.py"),"no changes to existing warning controls production");
 for(const path of [R+"reference.py",R+"read.py",R+"run.py"])
  need(occurrence(f[path],identity(f[R+"common.py"]).sha256)===1,"unique exact common importer pin "+path);
 for(const path of [T+"observe.py",R+"reference.py"])
  need(f[path].includes('elif op == "abs":')&&f[path].includes('abs(objects[action["input"]])')&&f[path].includes('else objects[action["input"]].abs()'),"actual method/operator abs dispatch "+path);
 const read=f[T+"readback.py"];
 need(read.includes('elif op == "abs":')&&read.includes('record = cursor.take((3, 26, roles[action["input"]]), label)')&&read.includes('cursor.query(handle, action["expected"], label + "/abs-metadata")'),"exact unary26 and metadata query public trace");
 need(read.includes('words[1] in (5, 6, 26)'),"unary protocol accepts precisely ReLU/Neg/Abs operation values");
 need(read.includes('len(host) == 20')&&read.includes('for row in host[18:20]:')&&read.includes('"both closed abs interfaces send no native request"'),"two new host calls require zero frames");
 need(read.includes("actual_complete_math_cases=96")&&read.includes("actual_fixture_actions=1216")&&read.includes("actual_public_observations=668"),"two side actual receiver counters match complete planned fixture");
 need(f[T+"qualify.py"].includes("== 668")&&f[T+"qualify.py"].includes("== 1216")&&f[T+"qualify.py"].includes("== 96"),"final comparison keeps complete doubled population");
 const guard=f[T+"abs_source.py"];
 need(guard.includes('dict(row["complete_callee_multiplicities"])')&&guard.includes('len(row["complete_callee_multiplicities"]) == len(set(names))'),"full original list-of-pairs multiplicity map and unique names preserved");
 need(guard.includes("def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous):"),"actual complete abs guard signature");
 const check=f[T+"check.py"],controls=f[T+"getw_source_controls.py"],neg=f[T+"neg_source.py"],lineageSource=f[T+"source_lineage.py"];
 for(const [path,source]of [[T+"check.py",check],[T+"getw_source_controls.py",controls]]){
  need(source.includes("absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)"),"actual complete verified abs invocation "+path);
  need(source.includes("negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs,\n        absolute=absolute)"),"abs beforeimages passed to exact existing Neg guard "+path);
  need(source.indexOf("absolute = abs_guard.bind")<source.indexOf("negation = neg_guard.bind"),"abs validation precedes Neg beforeimage consumption "+path);
 }
 need(occurrence(controls,"negation=negation, absolute=absolute")===2,"getw positive and325 rejection both pass complete verified layers");
 need(controls.includes('== 325')&&controls.includes('"all326 exact substitutions reach unchanged getw"')&&controls.includes('expected_forwarded_calls=326'),"existing exact326 gate and325 counterexample unchanged");
 need(check.includes("native, source_plan, inputs, negation=negation, absolute=absolute)"),"source-lineage actual caller supplies both complete layers");
 need(check.includes('complete_absolute_value_source_admission=absolute["admission"]'),"complete abs source proof retained in report");
 need(neg.includes("*, absolute=None")&&neg.includes('api = absolute["complete_parent_API"].encode("utf-8")')&&neg.includes('fixture_raw = absolute["complete_parent_fixture"].encode("utf-8")'),"explicit verified Neg API and fixture beforeimage consumption");
 need(lineageSource.includes("negation=None, absolute=None")&&lineageSource.includes('current_spec = c.decode(current_profile)'),"explicit historical core profile decoded after full abs reduction");
 need(neg.includes('c.identity(fixture_raw) == absolute["current_fixture_identity"]')&&lineageSource.includes('c.identity(current_api) == absolute["current_API_identity"]'),"actual disk current identities checked before historical replay");
 const beforeLineage=JSON.parse(p[N+"source-derivations.json"]),afterLineage=JSON.parse(f[N+"source-derivations.json"]),oldRows=beforeLineage.current3908_integration.complete_file_rebindings,newRows=afterLineage.current3908_integration.complete_file_rebindings;
 need(Object.keys(newRows).length===21&&same(Object.keys(oldRows),Object.keys(newRows)),"all exact historical21 paths");
 need(beforeLineage.complete_parent_source_derivations===afterLineage.complete_parent_source_derivations,"entire original nested parent derivation remains byte-identical");
 let changed=0;
 for(const key of Object.keys(oldRows)){
  const a=oldRows[key],b=newRows[key];need(a.path===b.path&&a.complete_parent===b.complete_parent&&same(a.parent_identity,b.parent_identity),"whole historical ancestor kept "+key);
  if(a.complete_current===b.complete_current){need(same(a,b),"unchanged entire current historical row "+key);continue;}
  changed++;need(f[b.path]===b.complete_current&&p[b.path]===a.complete_current,"complete current body joined to real before/after "+key);
  need(same(b.complete_edits.slice(0,a.complete_edits.length),a.complete_edits),"all original edit history retained "+key);
  need(same(b.complete_edits.slice(a.complete_edits.length),o.complete_file_derivations[b.path].complete_edits),"only actual complete appended production edits "+key);
  id(b.complete_current,b.current_identity,"actual current row identity "+key);
 }
 need(changed===12&&o.changed_history_rows===12,"exact twelve changed histories");
 need(same(afterLineage.local_gradient_warning_observation,beforeLineage.local_gradient_warning_observation),"whole previous warning lineage retained");
 need(same(contract.negation_extension.previous_source_checker,oldContract.negation_extension.source_checker)&&same(contract.negation_extension.source_checker,identity(f[T+"neg_source.py"])),"historical and current Neg checker identities both explicit");
 const wm=[...p[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2])),wn=[...f[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2]));
 need(wm.length===1&&wn.length===1,"unique complete main workflow dictionary before/after");
 need(f[W].replace(wn[0][0],wm[0][0])===p[W],"entire main workflow all steps/commands/budgets unchanged");
 const wp=JSON.parse(wm[0][2]),wnp=JSON.parse(wn[0][2]);
 need(Object.keys(wp).length===46&&Object.keys(wnp).length===48,"exact complete main workflow pins46to48");
 for(const [path,pin]of Object.entries(wnp))if(path in f)id(f[path],pin,"main workflow exact afterimage "+path);else need(same(pin,wp[path]),"unchanged original workflow prerequisite "+path);
 const sm=[...p[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)],sn=[...f[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)];
 need(sm.length===1&&sn.length===1&&f[S].replace(sn[0][0],sm[0][0])===p[S],"whole standalone warning workflow unchanged except exact variant pins");
 const sv=JSON.parse(sm[0][2]),nv=JSON.parse(sn[0][2]);
 need(same(sv.main3777,nv.main3777),"complete old main3777 warning variant unchanged");
 for(const [path,pin]of Object.entries(nv.main3908.pins))id(path in f?f[path]:p[path],pin,"warning workflow current exact source "+path);
 for(const key of ["native_executed","Torch_executed","CPython_executed","workflow_dispatched","refs_written"])need(o[key]===false,"scope remains unexecuted "+key);
 return {schema:"heptatorch.public.abs-complete-integration-source-review.v1",status:"PASS_COMPLETE_ABS_INTEGRATION_INTERFACES_ONLY",
  complete_checks:checks,checks:checks.length,complete_production_roster:o.complete_production_roster,production_files:25,complete_parent_files:25,complete_edits:editCount,
  historical_rows:21,changed_historical_rows:changed,planned_population:o.planned_population,main_workflow_steps:p[W].split("\n").filter(l=>/^      - (name|uses):/.test(l)).length,
  warning_workflow_steps:p[S].split("\n").filter(l=>/^      - (name|uses):/.test(l)).length,
  complete_original_warning_policy_preserved:true,warning_helper_bodies_and_controls_unchanged:true,
  original_six_refusals_and_resource_gates_unchanged:true,
  component_math_and_source_review_not_reexecuted:true,CPython_executed:false,native_executed:false,Torch_executed:false,refs_written:false};
}