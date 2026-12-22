function generateParameterProofWorkflowSuccessor(I, bodies, U) {
  "use strict";
  const checks = [], changes = [], jsonEdits = [];
  const need = (ok, label, detail) => { if (!ok) throw new Error(label + (detail === undefined ? "" : ": " + JSON.stringify(detail))); checks.push(label); };
  const clone = x => JSON.parse(JSON.stringify(x));
  const encode = x => JSON.stringify(x, null, 2) + "\n";
  const eq = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const id = s => U.identity(s);
  const identityKeys = ["blob_sha","bytes","sha256"];
  const same = (a,b) => a && b && identityKeys.every(k => a[k] === b[k]);
  const pinOnly = p => ({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const pathOK = p => typeof p === "string" && p.length > 0 && !p.startsWith("/") && !p.split("/").some(x => !x || x === "." || x === "..");
  need(I.schema === "heptatorch.parameter-proof-r5-combined64-public10-input.v1", "exact workflow input schema");
  need(/^[0-9a-f]{40}$/.test(I.source_publication_commit), "real SOURCE publication commit identity");
  need(I.source_publication_commit!=="c52e2e1a55dc26df7d2c602d773eb749d81df249", "new actual Parameter SOURCE snapshot, not transferred R5 source");
  for (const [role,pin] of Object.entries(I.inputs)) {
    need(typeof bodies[role] === "string" && same(id(bodies[role]),pin), "whole immutable input " + role);
  }
  const read = role => JSON.parse(bodies[role]);
  const oldMap = read("beforeMap"), oldReady = read("beforeWorkflowREADY");
  const oldInterface = {roles:oldReady.exact_final_roles};
  const beforeSource = read("beforeSource");
  const fixedBefore = {
    beforeCombined:{blob_sha:"b09f4cea18eb447cdd4c3c15f4e1707acd4ae45d",bytes:158468,sha256:"bffa8b2a3bbee0502b6b877b2525ac1ebb2b58571aa7e7e563298bde88d880f5"},
    beforeMap:{blob_sha:"01c3411e46eb1ae644d9cccc7336e4ea7b616a17",bytes:145215,sha256:"4e46c7df063dd5dc982c6fab682706b43d46dfd0993354c669ca8ddc5b9d2342"},
    beforePublicWF:{blob_sha:"b53b9d9a5584266723b836c1a7408ec9bd7cc240",bytes:11878,sha256:"e0963760f15ded0325f32058214d6bc3468e2be1da106668f8ca8de621c1a00d"},
    beforeWorkflowREADY:{blob_sha:"d07447ec869a954eafdb7e81fa9c4578c65ae606",bytes:14457,sha256:"a9491767d7542f82073821ed475570396ec43f1eb60eef8cbb6f9758d947fb97"},
    beforeSource:{blob_sha:"6eeb4d48418cc5d1043a6f42c3395ca855c606aa",bytes:195459,sha256:"d4d4dfc4c0d78f568d778e379da287911dccf8f7732a16a5b84cdb3bbf3cac9d"},
    proofPartsProduction:{blob_sha:"b76fa8a7d49f21097122f1716cc52e9983760d16",bytes:7131,sha256:"48c0c5bb045988e698ece74af913458224189825fc8e8a956df8c8056d0d16fb"},
    proofPartsChainHandoff:{blob_sha:"67264e6eedaa6c8110df9f6d6dc1127fcf7f1059",bytes:16670,sha256:"548a363d48c24ebf116741b74d3a4c4a9086e8a276038d03c656d81e0573e28c"}
  };
  for(const [role,pin] of Object.entries(fixedBefore)) need(same(I.inputs[role],pin),"fixed complete R5 or proof input "+role);
  need(same(oldReady.production.find(x=>x.path===I.paths.combined),I.inputs.beforeCombined)
    && same(oldReady.production.find(x=>x.path===I.paths.downstream),I.inputs.beforeMap)
    && same(oldReady.production.find(x=>x.path===I.paths.public_SOURCE),I.inputs.beforePublicWF),
    "actual published R5 READY names all three complete beforeimages");
  const source = read("newSource"), sourceCore = read("newSourceCoreInterface");
  const native = read("newNative"), sourceMap = read("newSourceMap");
  const nativeRoster = read("newNativeRoster"), publicRoster = read("newPublicRoster");
  const publicContract = read("newPublicContract"), config = read("newWorkspaceConfig");
  need(encode(oldMap) === bodies.beforeMap, "complete original downstream serialization");
  need(oldMap.source_files_count === oldMap.source_files.length &&
       new Set(oldMap.source_files.map(p => p.path)).size === oldMap.source_files.length, "complete original unique SOURCE population");
  need(oldMap.archive_requested_roots === oldMap.source_files.length + 10, "ten unchanged archive parents");
  need(source.schema===beforeSource.schema && source.profile===beforeSource.profile
    && source.runtime_source_profile===beforeSource.runtime_source_profile,
    "same canonical R5 scalar-view44 SOURCE profile; no R6 permute activation");
  need(source.complete_counts.core_functions===4005 && source.complete_counts.objects===64
    && source.complete_units.length===beforeSource.complete_units.length
    && source.complete_counts.external_calls<32768
    && source.qualification_only_counts.external_calls<32768,
    "actual finite core, object population and original strict call budget");
  need(eq(sourceMap.complete_counts,source.complete_counts)
    && eq(sourceMap.qualification_only_counts,source.qualification_only_counts)
    && native.source_population.all_calls===source.complete_counts.all_calls
    && native.source_population.external_calls===source.complete_counts.external_calls
    && native.source_population.qualification_only_all_calls===source.qualification_only_counts.all_calls
    && native.source_population.qualification_only_external_calls===source.qualification_only_counts.external_calls
    && native.strict_external_call_limit===32768,
    "all main and probe counts come from the complete actual SOURCE graph");
  const oldUnits=new Map(beforeSource.complete_units.map(p=>[p.name,p]));
  need(oldUnits.size===beforeSource.complete_units.length
    && new Set(source.complete_units.map(p=>p.name)).size===oldUnits.size,
    "complete unique old and current unit roles");
  const changedUnits=source.complete_units.filter(p=>{
    need(oldUnits.has(p.name),"every current unit retains its complete original name");
    return !same(oldUnits.get(p.name),p);
  });
  need(changedUnits.length===1 && changedUnits[0].name==="main_callforward_3908_v1_54",
    "only the confirmed Parameter response unit changes from R5");
  need(sourceCore.complete_counts && eq(sourceCore.complete_counts,source.complete_counts)
    && eq(sourceCore.qualification_only_counts,source.qualification_only_counts),
    "final SOURCE interface agrees with the complete graph declaration");
  need(eq(source.packing_strategy,native.packing_strategy), "whole SOURCE native packing agreement");
  need(same(sourceMap.source_contract,I.inputs.newSource) && same(sourceMap.native_contract,I.inputs.newNative), "SOURCE map complete contract identities");
  need(same(publicContract.source_contract,I.inputs.newSource) && same(publicContract.native_contract,I.inputs.newNative), "public complete SOURCE and native identity");
  need(same(publicContract.source_native_consumer_map,I.inputs.newSourceMap), "public exact current SOURCE consumer map");
  need(same(config.consumer_map,I.inputs.newSourceMap) && same(config.native_template,I.inputs.newNative), "workspace exact map and immutable native template");
  need(native.native_execution_enabled === false && native.actual_source_qualification === null, "immutable native template remains disabled and unqualified");
  const paths = I.paths;
  for (const p of Object.values(paths)) need(pathOK(p), "output path is ordinary relative " + p);
  const byPath = new Map();
  function addChange(before, after, reason) {
    need(before && after && pathOK(before.path) && before.path === after.path, "same canonical dependency path: " + reason);
    for (const p of [before,after]) need(/^[0-9a-f]{40}$/.test(p.blob_sha) && /^[0-9a-f]{64}$/.test(p.sha256) && Number.isSafeInteger(p.bytes) && p.bytes > 0, "complete physical identity: " + reason);
    const p = before.path;
    if (byPath.has(p)) {
      const prior = byPath.get(p);
      need(same(prior.before,before) && same(prior.after,after), "duplicate dependency agrees: " + p);
      prior.reasons.push(reason);
    } else {
      const item = {path:p,before:pinOnly(before),after:pinOnly(after),reasons:[reason]};
      byPath.set(p,item);changes.push(item);
    }
  }
  need(nativeRoster.schema==="heptatorch.parameter-local-reference.native-consumer-production-roster.v1"
    && nativeRoster.production.length===23,"exact actual Parameter23 native consumer roster");
  for (const r of nativeRoster.production) addChange(r.before,r.after,"native roster " + r.role);
  for (const r of sourceMap.canonical_before_after_bindings) addChange(r.before,r.after,"SOURCE map " + r.role);
  for (const r of publicRoster.production) addChange(r.before,r.after,"public roster " + r.role);
  const sourceRoster=read("newSourceMinimalRoster");
  need(sourceRoster.rows.length===17 && sourceRoster.rows.filter(r=>r.changed).length===15,
    "complete actual Parameter17 SOURCE transitions, including two unchanged physical parts");
  for(const r of sourceRoster.rows)
    if(r.before!==null) addChange({...r.before,path:r.before.path||r.path},r.after,"actual Parameter SOURCE roster "+r.role);

  const proof9=read("proofPartsProduction"),proof6=read("proofPartsChainHandoff");
  need(proof9.files.length===9 && proof6.production.length===6,
    "exact existing nine plus six complete proof source successors");
  const proofRows=[...proof9.files,...proof6.production];
  for(const r of proofRows) {
    addChange({...r.before,path:r.before.path||r.path},r.after,"complete proof writer/reader source "+r.role);
    const sourceRole=I.proof_source_roles[r.after.path];
    need(typeof sourceRole==="string" && same(I.inputs[sourceRole],r.after),
      "each one of fifteen complete proof source bodies is a fixed input "+r.after.path);
  }
  need(Object.keys(I.proof_source_roles).length===15
    && new Set(proofRows.map(r=>r.after.path)).size===15,
    "fifteen unique existing production source paths only");
  const saved=I.saved_worker_change;
  need(saved && same(saved.before,oldMap.separate_root_retained_Saved_diagnostic.worker)
    && saved.before.path===saved.after.path
    && same(saved.before,I.inputs.savedWorkerBefore)
    && same(saved.after,I.inputs.savedWorkerAfter),"complete exact Saved worker before and after");
  addChange(saved.before,saved.after,"confirmed Saved worker response repair");
  const roles = ["P","E","T","B","R19","scalar","Saved","view","Sub12","Sub18","MSE20"];
  need(eq(Object.keys(I.roles).sort(),roles.slice().sort()), "all eleven final public execution roles");
  const declarations = {};
  for (const role of roles) {
    const before = oldInterface.roles[role], after = I.roles[role];
    need(before && after && same(id(bodies["role_"+role]),after), "whole final declared role " + role);
    declarations[role] = JSON.parse(bodies["role_"+role]);
    addChange(before,after,"final declaration " + role);
  }
  need(same(I.roles.P,I.inputs.newPublicContract), "public role equals exact new public contract");
  const oldDeclarations={};
  for(const role of roles) {
    const key="beforeRole_"+role;
    need(same(I.inputs[key],oldInterface.roles[role]),"whole fixed R5 declaration body "+role);
    oldDeclarations[role]=read(key);
    need(declarations[role].schema===oldDeclarations[role].schema,"unchanged actual declaration schema "+role);
  }
  for(const key of ["population","combined_population","families","comparison","original_limits","timeouts","module_roles"])
    need(eq(declarations.T[key],oldDeclarations.T[key]),"whole original typed126 population/control obligation "+key);
  need(Object.keys(declarations.T.module_roles).length===17,"all seventeen typed original module roles unchanged");
  need(eq(declarations.E.original_population_execution,oldDeclarations.E.original_population_execution),
    "complete original135/126/fixed21/shared population declarations unchanged");
  for(const role of ["R19","scalar","Saved","view"]) {
    need(eq(declarations[role].counts,oldDeclarations[role].counts)
      && eq(declarations[role].process_seconds,oldDeclarations[role].process_seconds),
      "whole original population and process limits "+role);
  }
  need(eq(declarations.view.production_files,oldDeclarations.view.production_files)
    && eq(declarations.view.actual_view_body,oldDeclarations.view.actual_view_body),
    "pending view observations retain their actual original complete numerical sources");
  need(eq(declarations.R19.production_files,oldDeclarations.R19.production_files)
    && eq(declarations.scalar.production_files,oldDeclarations.scalar.production_files),
    "original19 and61 numerical workers remain whole-byte unchanged");
  for (const role of ["B","R19","scalar","Saved","view","Sub12","Sub18","MSE20"]) need(declarations[role].source_publication_commit === I.source_publication_commit, "actual SOURCE publication " + role);
  need(same(declarations.E.source_contract,I.inputs.newSource), "original population execution binds complete current SOURCE");
  need(declarations.E.original_population_execution.original135.comparisons === 270 && declarations.E.original_population_execution.typed126.comparisons === 252 && declarations.E.original_population_execution.MSE_shared.comparisons === 32, "original270/252/32 comparisons remain separate");
  need(declarations.Sub12.population === 12 && declarations.Sub12.comparisons === 24 && declarations.Sub18.population === 18 && declarations.Sub18.comparisons === 36 && declarations.MSE20.population === 20 && declarations.MSE20.comparisons === 40, "independent12/18/20 populations unchanged");
  for (const role of ["Sub12","Sub18","MSE20"]) need(Object.values(declarations[role].timeouts).every(x=>x===600), "original600-second limits " + role);
  need(same(declarations.E.public_installation_contract,I.roles.P), "original population execution binds current public installation");
  need(same(declarations.E.native_contract,I.inputs.newNative), "original population native contract identity");
  need(declarations.E.complete_source_derivations.length===3
    && declarations.E.complete_derived_source_paths.length===13
    && new Set(declarations.E.complete_derived_source_paths).size===13,
    "all thirteen exact derived paths through the three complete composed proofs");
  for(const expected of proof6.execution_complete_source_derivations) {
    need(declarations.E.complete_source_derivations.some(p=>p.path===expected.path && same(p,expected)
      && p.rows_field===expected.rows_field),"current E binds complete composed proof "+expected.path);
    const sourceRole=I.composed_proof_roles[expected.path];
    need(typeof sourceRole==="string" && same(I.inputs[sourceRole],expected),
      "complete composed inverse is an actual whole input "+expected.path);
  }
  need(Object.keys(I.composed_proof_roles).length===3,"only the three complete composed inverses");
  for(const r of proofRows) {
    const live=declarations.E.production_files[r.after.path] || declarations.E.basis_files[r.after.path];
    if(r.role.startsWith("original/") || r.role.startsWith("typed/"))
      need(live && same(live,r.after),"original E exact new proof source "+r.role);
    if(r.role.startsWith("typed/"))
      need(same(declarations.T.production_files[r.after.path],r.after),"typed T exact new proof source "+r.role);
    if(["Sub12","Sub18","MSE20"].some(k=>r.role.startsWith(k+"/"))) {
      const role=r.role.split("/")[0];
      need(same(declarations[role].production_files[r.after.path],r.after),
        "actual diagnostic exact new proof source "+r.role);
    }
  }
  need(Object.values(declarations.Saved.production_files).some(p=>p.path===saved.after.path && same(p,saved.after)),
    "Saved execution declaration names the repaired actual worker");
  const canonicalNativePath = sourceMap.native_contract.path;
  const preservedHistoryFields = new Set(["sub12_workflow_extension","sub18_workflow_extension","mse_binary20_workflow_extension","combined_workflow_before","parent_downstream_inputs","historical_scalar_independent_lowlevel_workflow","parent_scalar61_known_SOURCE_boundaries","eager_original_archive_sources","pure_math_R5_workflow_successor"]);
  function updatePins(value, at) {
    if (at.length === 1 && preservedHistoryFields.has(at[0])) return clone(value);
    if (Array.isArray(value)) return value.map((v,i)=>updatePins(v,at.concat(i)));
    if (!value || typeof value !== "object") return value;
    if (typeof value.path === "string" && Number.isSafeInteger(value.bytes) && typeof value.sha256 === "string" && byPath.has(value.path)) {
      const c = byPath.get(value.path);
      need(value.bytes === c.before.bytes && value.sha256 === c.before.sha256 &&
           (!Object.hasOwn(value,"blob_sha") || value.blob_sha === c.before.blob_sha), "current original pin matches its beforeimage at " + at.join("/"));
      const out = clone(value);
      for (const k of identityKeys) out[k] = c.after[k];
      if (!eq(value,out)) jsonEdits.push({path:at,before:clone(value),after:clone(out),reason:"exact current physical identity"});
      return out;
    }
    const out = {};
    for (const [k,v] of Object.entries(value)) out[k] = updatePins(v,at.concat(k));
    return out;
  }
  const outMap = updatePins(oldMap,[]);
  const union = new Map(outMap.source_files.map(p=>[p.path,clone(p)]));
  const unionEvidence = [];
  function requireSource(pin, reason) {
    need(pathOK(pin.path) && Number.isSafeInteger(pin.bytes) && /^[0-9a-f]{64}$/.test(pin.sha256), "complete direct dependency " + reason);
    need(pin.path !== canonicalNativePath, "active native canonical file is excluded from immutable SOURCE inputs");
    const existing = union.get(pin.path);
    if (existing) {
      need(existing.bytes === pin.bytes && existing.sha256 === pin.sha256 &&
           (!existing.blob_sha || !pin.blob_sha || existing.blob_sha === pin.blob_sha), "direct SOURCE identity agrees " + pin.path);
    } else {
      need(/^[0-9a-f]{40}$/.test(pin.blob_sha), "new SOURCE dependency has Git identity " + pin.path);
      union.set(pin.path,pinOnly(pin));
    }
    unionEvidence.push({path:pin.path,reason,identity:{bytes:pin.bytes,sha256:pin.sha256,...(pin.blob_sha?{blob_sha:pin.blob_sha}:{})}});
  }
  function directDictionary(value,reason) {
    if (!value) return;
    if (Array.isArray(value)) {
      for (const [i,p] of value.entries()) if (p && typeof p.path === "string" && Number.isSafeInteger(p.bytes) && p.sha256) requireSource(p,reason+"["+i+"]");
    } else if (typeof value === "object") {
      for (const [path,p] of Object.entries(value)) {
        if (p && typeof p === "object" && Number.isSafeInteger(p.bytes) && p.sha256)
          requireSource({...p,path:p.path||path},reason+"."+path);
      }
    }
  }
  for (const role of roles) {
    const C=declarations[role];
    requireSource(I.roles[role],"final role "+role);
    for (const field of I.direct_source_fields[role] || []) directDictionary(C[field],role+"."+field);
  }
  for(const r of proofRows) requireSource(r.after,"exact bounded complete-proof production "+r.role);
  requireSource(saved.after,"exact Saved worker production");
  for(const p of proof6.execution_complete_source_derivations)
    requireSource(p,"complete original-source composed inverse");
  for(const p of changedUnits) requireSource(p,"actual changed complete Parameter unit");
  function containsPin(value,pin) {
    if(Array.isArray(value)) return value.some(v=>containsPin(v,pin));
    if(!value || typeof value!=="object") return false;
    if(value.path===pin.path && same(value,pin)) return true;
    return Object.values(value).some(v=>containsPin(v,pin));
  }
  need(Array.isArray(I.required_new_source_dependencies) && I.required_new_source_dependencies.length>0,
    "explicit actual additional Parameter SOURCE dependencies");
  for(const p of I.required_new_source_dependencies) {
    need(containsPin(source,p) || containsPin(sourceCore,p) || containsPin(sourceMap,p),
      "each additional SOURCE file is directly bound by complete actual source declarations "+p.path);
    need(Object.values(I.inputs).some(q=>same(p,q)),
      "each additional SOURCE dependency has a complete physical input "+p.path);
    requireSource(p,"direct actual Parameter source dependency");
  }
  const authored=I.parameter_component;
  need(authored && I.required_new_source_dependencies.some(p=>p.path===authored.path&&same(p,authored))
    && (containsPin(source,authored)||containsPin(sourceCore,authored)),
    "the actual one-function Parameter component is an explicit complete dependency");
  need(outMap.source_files.every(p=>union.has(p.path)), "all old SOURCE paths retained");
  const sourceRows = Array.from(union.values());
  need(new Set(sourceRows.map(p=>p.path)).size===sourceRows.length, "unique complete SOURCE union");
  need(oldMap.source_files.every(p=>sourceRows.some(q=>q.path===p.path)), "no ancestor source paths removed");
  function setField(key,value,reason) {
    const before=clone(outMap[key]);
    if (!eq(before,value)) {outMap[key]=clone(value);jsonEdits.push({path:[key],before,after:clone(value),reason});}
  }
  setField("source_files",sourceRows,"retain original ordered union and append actually required new sources");
  setField("source_files_count",sourceRows.length,"derived exact immutable SOURCE population");
  setField("archive_requested_roots",sourceRows.length+10,"derived original ten parents plus all immutable sources");
  setField("source_publication_commit",I.source_publication_commit,"actual Parameter SOURCE snapshot commit");
  need(!Object.hasOwn(outMap,"parameter_response_complete_proof_successor"),"new Parameter/proof revision is absent from R5");
  outMap.parameter_response_complete_proof_successor={
    schema:"heptatorch.parameter-response-complete-proof-workflow-successor.v1",
    before_combined:{path:paths.combined,...I.inputs.beforeCombined},
    before_downstream:{path:paths.downstream,...I.inputs.beforeMap},
    before_public_SOURCE:{path:paths.public_SOURCE,...I.inputs.beforePublicWF},
    source_publication_commit:I.source_publication_commit,
    source_contract:pinOnly(sourceMap.source_contract),
    native_contract:pinOnly(sourceMap.native_contract),
    source_native_map:{path:outMap.source_native_consumer_map.path,...I.inputs.newSourceMap},
    authored_component:pinOnly(authored),
    changed_whole_units:changedUnits.map(pinOnly),
    complete_proof_sources:proofRows.map(r=>pinOnly(r.after)),
    complete_composed_inverse_sources:proof6.execution_complete_source_derivations.map(pinOnly),
    saved_worker:{before:pinOnly(saved.before),after:pinOnly(saved.after)},
    additional_SOURCE_only_file_controls:{typed126:18,original_population_reader:7,Sub12:18,Sub18:18,MSE20:18},
    original_declaration_refusals_and_typed_controls_preserved:true,
    typed126_SOURCE_admission_invoked_without_image_binding:true,
    R6_permute_not_activated:true,
    view_observation_remains_pending_and_original_cases_unchanged:true,
    source_files_before:oldMap.source_files_count,source_files_after:sourceRows.length,
    archive_roots_before:oldMap.archive_requested_roots,archive_roots_after:sourceRows.length+10,
    combined_steps:64,public_SOURCE_steps:10,
    original_numerical_populations_unchanged:true,original_timeouts_and_failure_conditions_unchanged:true,
    original_eager24_archive_checkout_unchanged:true,
    canonical_active_native_added_to_immutable_source_inputs:false,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,qualification_transferred:false
  };
  jsonEdits.push({path:["parameter_response_complete_proof_successor"],before_missing:true,after:clone(outMap.parameter_response_complete_proof_successor),reason:"explicit Parameter and complete-proof SOURCE metadata"});
  for (const field of preservedHistoryFields) need(eq(outMap[field],oldMap[field]),"complete historical field unchanged " + field);
  const mapRaw=encode(outMap),mapPin={path:paths.downstream,...id(mapRaw)};
  function replaceAll(raw,before,after,reason,edits,required) {
    if(before===after)return raw;
    const offsets=[];let from=0,at;
    while((at=raw.indexOf(before,from))>=0){offsets.push(at);from=at+before.length;}
    if(required!==undefined)need(offsets.length===required,"exact literal cardinality "+reason,{expected:required,actual:offsets.length});
    if(!offsets.length)return raw;
    let afterRaw="",last=0;
    for(const pos of offsets){afterRaw+=raw.slice(last,pos)+after;last=pos+before.length;}
    afterRaw+=raw.slice(last);
    edits.push({reason,before,after,count:offsets.length,offsets});
    return afterRaw;
  }
  function reverseText(raw,edits) {
    let out=raw;
    for(const e of edits.slice().reverse()) {
      const delta=e.after.length-e.before.length;
      for(let j=e.offsets.length-1;j>=0;j--) {
        const at=e.offsets[j]+j*delta;
        need(out.slice(at,at+e.after.length)===e.after,"exact inverse text at "+e.reason);
        out=out.slice(0,at)+e.before+out.slice(at+e.after.length);
      }
    }
    return out;
  }
  const hashPairs=new Map();
  for(const c of changes)if(c.before.sha256!==c.after.sha256) {
    const previous=hashPairs.get(c.before.sha256);
    need(!previous || previous.after===c.after.sha256,"shared-byte dependency successor agrees");
    if(!previous)hashPairs.set(c.before.sha256,{after:c.after.sha256,paths:[c.path]});
    else previous.paths.push(c.path);
  }
  hashPairs.set(I.inputs.beforeMap.sha256,{after:mapPin.sha256,paths:[paths.downstream]});
  const wfEdits=[],publicEdits=[];
  let workflow=bodies.beforeCombined,publicWF=bodies.beforePublicWF;
  for(const [before,row] of hashPairs) {
    workflow=replaceAll(workflow,before,row.after,"SHA256 "+row.paths.join(" | "),wfEdits);
    publicWF=replaceAll(publicWF,before,row.after,"SHA256 "+row.paths.join(" | "),publicEdits);
  }
  workflow=replaceAll(workflow,"len(config_raw) == "+I.inputs.beforeMap.bytes,"len(config_raw) == "+mapPin.bytes,"whole downstream byte count",wfEdits,2);
  workflow=replaceAll(workflow,'config["source_files_count"] == len(config["source_files"]) == '+oldMap.source_files_count,'config["source_files_count"] == len(config["source_files"]) == '+sourceRows.length,"derived strict SOURCE count",wfEdits,2);
  workflow=replaceAll(workflow,'len({pin["path"] for pin in config["source_files"]}) == '+oldMap.source_files_count,'len({pin["path"] for pin in config["source_files"]}) == '+sourceRows.length,"derived strict unique SOURCE count",wfEdits,1);
  workflow=replaceAll(workflow,"all"+oldMap.source_files_count+" fixed current public declarations","all"+sourceRows.length+" fixed current public declarations","archive complete SOURCE scope text",wfEdits,1);
  const controlNames={"io":["original-single-member-cap-remains","complete-over-cap-record-roundtrip","small-unicode-and-tuple-canonical-bytes","complete-empty-JSON-object","reject-missing-manifest-part","reject-noncontiguous-part-offset","reject-wrong-part-ordinal","reject-altered-whole-logical-identity","reject-altered-part-byte-identity","reject-escaped-part-path","reject-changed-member-cap","reject-unrecognized-manifest-field","reject-missing-physical-member","reject-changed-physical-member","reject-undeclared-physical-member","reject-symbolic-physical-member","reject-overwrite-or-resume","original-write-failure-and-partial-evidence-retained"],"consumer":["actual-bound-reader-retains-entire-tuple-bearing-proof","actual-bound-reader-over16MiB-seventeen-parts","ordinary-file-receipt-cannot-masquerade-as-parts","logical-digest-without-complete-physical-parts-refused","any-original-proof-word-difference-refused","conflicting-producer-reader-source-identity-refused","later-part-change-rejected-by-original-input-recheck"]};
  function sourceObservation(kind, reportArgument, pin, names) {
    const spec={
      original:{schema:"heptatorch.public3997.original-gates.SOURCE-report.v1",status:"PASS_ORIGINAL_POPULATIONS_3997_EXECUTION_SOURCE_ONLY",identity:"execution_contract"},
      typed:{schema:"heptatorch.cumsum-typed.CPython-SOURCE-report.v1",status:"PASS_FINITE_CUMSUM_TYPED_CPYTHON_SOURCE_ONLY",identity:"contract"},
      Sub12:{schema:"heptatorch.f64-sub.actual-source-check.v1",status:"PASS_F64_SUB12_CPYTHON_SOURCE_ONLY",identity:"diagnostic",population:12,compiled:6},
      Sub18:{schema:"heptatorch.f64-sub-one-sided.actual-source-check.v1",status:"PASS_F64_SUB18_CPYTHON_SOURCE_ONLY",identity:"diagnostic",population:18,compiled:6},
      MSE20:{schema:"heptatorch.mse-binary-queue.actual-source-check.v1",status:"PASS_MSE_BINARY20_CPYTHON_SOURCE_ONLY",identity:"diagnostic",population:20,compiled:7}
    }[kind];
    if(!spec)throw new Error("unknown exact SOURCE report family");
    const py=[
      `python3.12 -I -S -B - ${reportArgument} <<'PROOF_SOURCE'`,
      "import hashlib, json, os, stat, sys",
      "from pathlib import Path",
      "def unique(pairs):",
      "    value = {}",
      "    for key, item in pairs:",
      "        if key in value:",
      "            raise ValueError('duplicate complete SOURCE report key: ' + key)",
      "        value[key] = item",
      "    return value",
      "def invalid_constant(value):",
      "    raise ValueError('nonfinite complete SOURCE report constant: ' + value)",
      "path = Path(sys.argv[1])",
      "before = path.lstat()",
      "assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1",
      "with path.open('rb') as stream:",
      "    opened = os.fstat(stream.fileno())",
      "    raw = stream.read()",
      "    closed = os.fstat(stream.fileno())",
      "after = path.lstat()",
      "fields = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')",
      "assert all(tuple(getattr(value,key) for key in fields) == tuple(getattr(before,key) for key in fields) for value in (opened,closed,after))",
      "assert len(raw) == before.st_size",
      "report = json.loads(raw.decode('utf-8','strict'), object_pairs_hook=unique, parse_constant=invalid_constant)",
      `assert report['schema'] == ${JSON.stringify(spec.schema)} and report['status'] == ${JSON.stringify(spec.status)}`,
      `assert report[${JSON.stringify(spec.identity)}] == ${JSON.stringify({bytes:pin.bytes,sha256:pin.sha256})}`
    ];
    if(kind==="original"){
      py.push(
        "assert report['actual_native'] is False and report['actual_Torch'] is False",
        "assert type(report['actual_subprocesses']) is int and report['actual_subprocesses'] == 0",
        "assert report['original_populations_executed'] is False and report['forbidden_attempts'] == []",
        "controls = report['complete_NON_NATIVE_controls']",
        "assert controls['status'] == 'PASS_FINITE_EXACT_SOURCE_CONTROLS'",
        "assert type(controls['assertions']) is int and controls['assertions'] == len(controls['cases']) == 9",
        "assert all(row['passed'] is True for row in controls['cases'])",
        "assert controls['actual_native'] is False and controls['actual_Torch'] is False",
        "assert type(controls['actual_subprocesses']) is int and controls['actual_subprocesses'] == 0",
        "assert len(report['complete_source_inverse']) == 13",
        "assert report['original_counts'] == {'public135':135,'public135_comparisons':270,'typed126':126,'typed126_comparisons':252,'fixed_reference21':21,'native_MSE15':15,'shared1':1,'MSE_shared_comparisons':32}",
        "rows = report['complete_proof_parts_reader_control_results']",
        "assert type(report['complete_proof_parts_reader_controls']) is int and report['complete_proof_parts_reader_controls'] == len(rows) == 7",
        `assert [row['name'] for row in rows] == ${JSON.stringify(names.consumer)}`,
        "assert all(row['passed'] is True and row['classification'] == 'NON_NATIVE_REAL_FILE_IO' for row in rows)",
        "assert [row['refusal_expected'] for row in rows] == [False,False,True,True,True,True,True]"
      );
    }else{
      py.push(
        "assert report['actual_native_executed'] is False and report['actual_Torch_executed'] is False",
        "rows = report['complete_json_parts_control_results']",
        "assert type(report['complete_json_parts_controls']) is int and report['complete_json_parts_controls'] == len(rows) == 18",
        `assert [row['name'] for row in rows] == ${JSON.stringify(names.io)}`,
        "assert all(row['passed'] is True and row['classification'] in ('NON_NATIVE_REAL_FILE_IO','NON_NATIVE_REAL_FILE_IO_REFUSAL') for row in rows)"
      );
      if(kind==="typed")py.push(
        "assert report['forbidden_attempts'] == [] and report['image_binding'] is None",
        "assert report['complete_original30_census']['cases'] == 30 and report['complete_original30_census']['tracked'] == 29",
        "assert report['complete_new92_census']['cases'] == 92 and report['complete_new_binary4_census']['cases'] == 4",
        "controls = report['complete_NON_NATIVE_controls']",
        "assert controls['status'] == 'PASS_FINITE_NON_NATIVE_CONTROLS'",
        "assert type(controls['assertions']) is int and controls['assertions'] == len(controls['checks']) > 0",
        "assert all(row['passed'] is True and row['domain'] == 'NON_NATIVE' for row in controls['checks'])",
        "assert controls['actual_native_executed'] is False and controls['actual_Torch_executed'] is False and controls['fabricated_actual_receipts'] is False"
      );
      else{
        py.push(
          `assert type(report['population']) is int and report['population'] == ${spec.population}`,
          `assert len(report['complete_compilation']) == ${spec.compiled}`,
          "assert report['source_only_not_reference_environment_admission'] is True",
          "assert type(report['controls']) is int and report['controls'] == len(report['complete_controls']) == 6",
          "assert all(row['passed'] is True for row in report['complete_controls'])",
          "assert type(report['module_controls']) is int and report['module_controls'] == len(report['complete_module_controls']) == 18",
          "assert all(row['passed'] is True for row in report['complete_module_controls'])",
          "contexts = report['complete_loader_contexts']",
          "assert [row['backend'] for row in contexts] == ['native','reference']",
          `assert all(row['diagnostic'] == report['diagnostic'] and row['population'] == ${spec.population} and row['actual_reference_environment_or_backend_executed'] is False for row in contexts)`
        );
        if(kind==="Sub12")py.push(
          "assert type(report['function_successor_controls']) is int and report['function_successor_controls'] == len(report['complete_function_successor_controls']) == 14",
          "assert all(row['passed'] is True for row in report['complete_function_successor_controls'])"
        );
        else py.push(
          `assert type(report['population_controls']) is int and report['population_controls'] == len(report['complete_population_controls']) == ${kind==="Sub18"?10:14}`,
          "assert all(row['passed'] is True for row in report['complete_population_controls'])"
        );
      }
    }
    py.push(
      `observation = dict(family=${JSON.stringify(kind)}, report=dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()), separate_file_IO_controls=len(rows), complete_observed_controls=[dict(name=row['name'],passed=row['passed'],classification=row['classification']) for row in rows], actual_native_executed=False, actual_Torch_executed=False)`,
      "print('COMPLETE_PROOF_PARTS_SOURCE_OBSERVATION ' + json.dumps(observation,sort_keys=True,allow_nan=False),flush=True)",
      "PROOF_SOURCE"
    );
    return py.map(line=>"          "+line).join("\n")+"\n";
  }
  function appendStep(raw,ordinal,addition,label,edits) {
    const current=parts(raw).steps[ordinal-1];
    need(current && current.raw.includes("        run: |\n"),"actual shell SOURCE step "+label);
    return replaceAll(raw,current.raw,current.raw+addition+"\n",label,edits,1);
  }
  function typedSource(publicCheckout,outDirectory,consolePath) {
    const checkerPath="tests/public_tensor_cumsum_typed_training3997_v1/check_source.py";
    const checker=declarations.T.production_files[checkerPath];
    need(checker && checker.sha256==="35c0fd42e59ee91b63fdb2bf2df6c37a2307e1c38b1bb6a707f5804dae271f0d","exact new typed18 file-control SOURCE producer");
    const lines=publicCheckout
      ? ['( cd "$GITHUB_WORKSPACE/.frontend" && sha256sum --check <<\'TYPED_PROOF_PINS\'']
      : ["sha256sum --check <<'TYPED_PROOF_PINS'"];
    lines.push(I.roles.T.sha256+"  "+I.roles.T.path,checker.sha256+"  "+checkerPath,"TYPED_PROOF_PINS");
    if(publicCheckout)lines.push(")");
    const script=publicCheckout?'"$GITHUB_WORKSPACE/.frontend/'+checkerPath+'"':checkerPath;
    lines.push("python3.12 -I -S -B "+script+" \\",
      "  --contract-sha256 "+I.roles.T.sha256+" \\",
      "  --output "+outDirectory+(consolePath?" \\":""));
    if(consolePath)lines.push("  2>&1 | tee "+consolePath);
    return lines.map(line=>"          "+line).join("\n")+"\n";
  }
  const combinedControls=
    sourceObservation("original",'"$MSE4005_PUBLIC_SCOPE/original-populations-SOURCE/report.json"',I.roles.E,controlNames)+
    typedSource(true,'"$MSE4005_PUBLIC_SCOPE/typed126-proof-SOURCE"','"$MSE4005_PUBLIC_SCOPE/typed126-proof-SOURCE.console"')+
    sourceObservation("typed",'"$MSE4005_PUBLIC_SCOPE/typed126-proof-SOURCE/report.json"',I.roles.T,controlNames);
  workflow=appendStep(workflow,17,combinedControls,"strict original9 plus reader7 and actual typed18 SOURCE",wfEdits);
  for(const [role,ordinal,subdir] of [["Sub12",18,"sub12-SOURCE"],["Sub18",19,"sub18-SOURCE"],["MSE20",20,"mse-binary20-SOURCE"]])
    workflow=appendStep(workflow,ordinal,sourceObservation(role,'"$MSE4005_PUBLIC_SCOPE/'+subdir+'/report.json"',I.roles[role],controlNames),
      "strict independent original controls plus18 complete-file IO "+role,wfEdits);
  const originalExit='          exit "$original_populations_status"\n';
  const publicControls=
    '          if [ "$original_populations_status" -eq 0 ]; then\n'+
    sourceObservation("original","build/original-populations3997-source/report.json",I.roles.E,controlNames)+
    typedSource(false,"build/typed126-proof-source",null)+
    sourceObservation("typed","build/typed126-proof-source/report.json",I.roles.T,controlNames)+
    "          fi\n"+originalExit;
  publicWF=replaceAll(publicWF,originalExit,publicControls,"retain original failure emitter/exit and observe reader7 plus typed18 only after original SOURCE success",publicEdits,1);
  for(const [role,ordinal,subdir] of [["Sub12",7,"sub12-source"],["Sub18",8,"sub18-source"],["MSE20",9,"mse20-source"]])
    publicWF=appendStep(publicWF,ordinal,sourceObservation(role,"build/"+subdir+"/report.json",I.roles[role],controlNames),
      "strict independent original controls plus18 complete-file IO "+role,publicEdits);
  const uploadAnchor="            build/original-populations3997-source/\n";
  publicWF=replaceAll(publicWF,uploadAnchor,uploadAnchor+"            build/typed126-proof-source/\n",
    "always retain all actual typed proof SOURCE outputs",publicEdits,1);
  const proofTrigger="      - continuation/complete_json_parts_v1/**\n";
  const combinedAnchor="      - continuation/f64_mse_scalar_view44_v1/source-native-v1/**\n";
  const publicAnchor="      - continuation/f64_mse_scalar_view44_v1/**\n";
  need(!bodies.beforeCombined.includes(proofTrigger)&&!bodies.beforePublicWF.includes(proofTrigger),
    "new complete inverse SOURCE trigger absent from exact R5 beforeimages");
  workflow=replaceAll(workflow,combinedAnchor,combinedAnchor+proofTrigger,
    "exact new complete-proof inverse dependency trigger",wfEdits,1);
  publicWF=replaceAll(publicWF,publicAnchor,publicAnchor+proofTrigger,
    "exact new complete-proof inverse dependency trigger",publicEdits,1);
  const authoredTrigger="      - "+authored.path.slice(0,authored.path.lastIndexOf("/"))+"/**\n";
  const authoredAnchor="      - tools/current_runtime/main3908_f64_pure_math_group_relocation_v1/**\n";
  if(!publicWF.includes(authoredTrigger))
    publicWF=replaceAll(publicWF,authoredAnchor,authoredAnchor+authoredTrigger,
      "actual new Parameter authored-component namespace trigger",publicEdits,1);

  function parts(raw) {
    const chunks=raw.split(/(?=^      - name: )/m);
    return {header:chunks.shift(),steps:chunks.map(s=>({name:s.match(/^      - name: (.+)$/m)?.[1],raw:s,
      run:(s.match(/^        run: \|\n([\s\S]*)/m)?.[1]||"").split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n").replace(/\n+$/,"\n")}))};
  }
  const cb=parts(bodies.beforeCombined),ca=parts(workflow),pb=parts(bodies.beforePublicWF),pa=parts(publicWF);
  need(cb.steps.length===64&&ca.steps.length===64&&pb.steps.length===10&&pa.steps.length===10,"exact64 and10 steps");
  need(eq(cb.steps.map(x=>x.name),ca.steps.map(x=>x.name))&&eq(pb.steps.map(x=>x.name),pa.steps.map(x=>x.name)),"all step names and order preserved");
  need(ca.header===cb.header.replace(combinedAnchor,combinedAnchor+proofTrigger),
    "complete combined header differs only by the actual new inverse SOURCE trigger");
  let expectedPublicHeader=pb.header.replace(publicAnchor,publicAnchor+proofTrigger);
  if(!expectedPublicHeader.includes(authoredTrigger))
    expectedPublicHeader=expectedPublicHeader.replace(authoredAnchor,authoredAnchor+authoredTrigger);
  need(pa.header===expectedPublicHeader,"all original public SOURCE settings and permissions preserved");
  for(let n=45;n<=55;n++) {
    let expected=cb.steps[n-1].raw;
    for(const [before,row] of hashPairs)expected=expected.split(before).join(row.after);
    need(expected===ca.steps[n-1].raw,
      "whole actual installation/numerical command differs only in exact current identities "+n);
  }
  need(cb.steps[1].raw===ca.steps[1].raw,"complete original initial checkout including24 archive sources unchanged");
  need(cb.steps[22].raw===ca.steps[22].raw,"complete original20886-character dtype command unchanged");
  const lengths=ca.steps.map(x=>x.run.length),publicLengths=pa.steps.map(x=>x.run.length);
  need(Math.max(...lengths)===20886&&lengths.every(x=>x<=21000)&&publicLengths.every(x=>x<=21000),"actual YAML run scalar hard limit preserved");
  need(reverseText(workflow,wfEdits)===bodies.beforeCombined,"whole combined exact inverse");
  need(reverseText(publicWF,publicEdits)===bodies.beforePublicWF,"whole public SOURCE exact inverse");
  const inverseMap=clone(outMap);
  for(const e of jsonEdits.slice().reverse()){
    let target=inverseMap;
    for(const key of e.path.slice(0,-1))target=target[key];
    const key=e.path[e.path.length-1];
    need(eq(target[key],e.after),"exact JSON inverse value "+e.path.join("/"));
    if(e.before_missing)delete target[key];else target[key]=clone(e.before);
  }
  need(encode(inverseMap)===bodies.beforeMap,"whole downstream exact JSON inverse");
  const outputs=[
    {role:"combined64",path:paths.combined,...id(workflow),content:workflow},
    {role:"downstream",path:paths.downstream,...id(mapRaw),content:mapRaw},
    {role:"publicSOURCE10",path:paths.public_SOURCE,...id(publicWF),content:publicWF}
  ];
  return {
    schema:"heptatorch.parameter-proof-r5-workflow-source-successor-result.v1",
    status:"COMPLETE_SOURCE_IDENTITY_SUCCESSOR_NO_ACTUAL_EXECUTION",
    inputs:I,outputs,changed_current_identities:changes,
    complete_literal_inverses:{combined64:wfEdits,publicSOURCE10:publicEdits},
    complete_JSON_inverse:jsonEdits,
    complete_SOURCE_union:sourceRows,direct_SOURCE_obligations:unionEvidence,
    SOURCE_union_before:oldMap.source_files_count,SOURCE_union_after:sourceRows.length,
    archive_roots_before:oldMap.archive_requested_roots,archive_roots_after:sourceRows.length+10,
    complete_step_evidence:{combined64:ca.steps.map((s,i)=>({ordinal:i+1,name:s.name,run_characters:s.run.length,before:id(cb.steps[i].raw),after:id(s.raw),unchanged:cb.steps[i].raw===s.raw})),
      publicSOURCE10:pa.steps.map((s,i)=>({ordinal:i+1,name:s.name,run_characters:s.run.length,before:id(pb.steps[i].raw),after:id(s.raw),unchanged:pb.steps[i].raw===s.raw}))},
    checks,check_count:checks.length,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false
  };
}
