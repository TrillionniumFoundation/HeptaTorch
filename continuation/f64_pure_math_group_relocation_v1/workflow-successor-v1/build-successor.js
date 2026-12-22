function generateR5WorkflowSuccessor(I, bodies, U) {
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
  need(I.schema === "heptatorch.r5-combined64-public10-workflow-successor-input.v1", "exact workflow input schema");
  need(/^[0-9a-f]{40}$/.test(I.source_publication_commit), "real SOURCE publication commit identity");
  for (const [role,pin] of Object.entries(I.inputs)) {
    need(typeof bodies[role] === "string" && same(id(bodies[role]),pin), "whole immutable input " + role);
  }
  const read = role => JSON.parse(bodies[role]);
  const oldMap = read("beforeMap"), oldInterface = read("beforeInterface");
  const source = read("newSource"), sourceCore = read("newSourceCoreInterface");
  const native = read("newNative"), sourceMap = read("newSourceMap");
  const nativeRoster = read("newNativeRoster"), publicRoster = read("newPublicRoster");
  const publicContract = read("newPublicContract"), config = read("newWorkspaceConfig");
  need(encode(oldMap) === bodies.beforeMap, "complete original downstream serialization");
  need(oldMap.source_files_count === oldMap.source_files.length &&
       new Set(oldMap.source_files.map(p => p.path)).size === oldMap.source_files.length, "complete original unique SOURCE population");
  need(oldMap.archive_requested_roots === oldMap.source_files.length + 10, "ten unchanged archive parents");
  need(source.complete_counts.all_calls === 45255 && source.complete_counts.external_calls === 31700 &&
       source.qualification_only_counts.all_calls === 45263 && source.qualification_only_counts.external_calls === 31707, "actual R5 graph census");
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
  for (const r of nativeRoster.files) addChange(r.before,r.after,"native roster " + r.role);
  for (const r of sourceMap.canonical_before_after_bindings) addChange(r.before,r.after,"SOURCE map " + r.role);
  for (const r of publicRoster.production) addChange(r.before,r.after,"public roster " + r.role);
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
  for (const role of ["B","R19","scalar","Saved","view","Sub12","Sub18","MSE20"]) need(declarations[role].source_publication_commit === I.source_publication_commit, "actual SOURCE publication " + role);
  need(same(declarations.E.source_contract,I.inputs.newSource), "original population execution binds complete current SOURCE");
  need(declarations.E.original_population_execution.original135.comparisons === 270 && declarations.E.original_population_execution.typed126.comparisons === 252 && declarations.E.original_population_execution.MSE_shared.comparisons === 32, "original270/252/32 comparisons remain separate");
  need(declarations.Sub12.population === 12 && declarations.Sub12.comparisons === 24 && declarations.Sub18.population === 18 && declarations.Sub18.comparisons === 36 && declarations.MSE20.population === 20 && declarations.MSE20.comparisons === 40, "independent12/18/20 populations unchanged");
  for (const role of ["Sub12","Sub18","MSE20"]) need(Object.values(declarations[role].timeouts).every(x=>x===600), "original600-second limits " + role);
  need(same(declarations.E.public_installation_contract,I.roles.P), "original population execution binds current public installation");
  need(same(declarations.E.native_contract,I.inputs.newNative), "original population native contract identity");
  const canonicalNativePath = sourceMap.native_contract.path;
  const preservedHistoryFields = new Set(["sub12_workflow_extension","sub18_workflow_extension","mse_binary20_workflow_extension","combined_workflow_before","parent_downstream_inputs","historical_scalar_independent_lowlevel_workflow","parent_scalar61_known_SOURCE_boundaries","eager_original_archive_sources"]);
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
  need(sourceCore.relative_current_R4.changed_units.length === 4, "four actual relocated unit identities");
  for (const p of sourceCore.relative_current_R4.changed_units) {
    need(source.complete_units.some(x=>x.path===p.path&&same(x,p)), "relocated unit bound to complete SOURCE contract "+p.path);
    requireSource(p,"new four-unit whole-body relocation");
  }
  const authored = sourceCore.required_new_authored_dependency;
  need(same(authored,source.pure_math_component), "exact authored relocation body");
  requireSource(authored,"whole authored six-function relocation component");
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
  setField("source_publication_commit",I.source_publication_commit,"real published R5 SOURCE commit");
  need(!Object.hasOwn(outMap,"pure_math_R5_workflow_successor"),"new R5 revision field is absent in parent");
  outMap.pure_math_R5_workflow_successor={
    schema:"heptatorch.pure-math-r5.complete-workflow-identity-successor.v1",
    before_combined:{path:paths.combined,...I.inputs.beforeCombined},
    before_downstream:{path:paths.downstream,...I.inputs.beforeMap},
    before_public_SOURCE:{path:paths.public_SOURCE,...I.inputs.beforePublicWF},
    source_publication_commit:I.source_publication_commit,
    source_contract:pinOnly(sourceMap.source_contract),
    native_contract:pinOnly(sourceMap.native_contract),
    source_native_map:{path:outMap.source_native_consumer_map.path,...I.inputs.newSourceMap},
    authored_component:pinOnly(authored),
    changed_whole_units:sourceCore.relative_current_R4.changed_units.map(pinOnly),
    source_files_before:oldMap.source_files_count,source_files_after:sourceRows.length,
    archive_roots_before:oldMap.archive_requested_roots,archive_roots_after:sourceRows.length+10,
    combined_steps:64,public_SOURCE_steps:10,
    original_numerical_populations_unchanged:true,original_timeouts_and_failure_conditions_unchanged:true,
    original_eager24_archive_checkout_unchanged:true,
    canonical_active_native_added_to_immutable_source_inputs:false,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,qualification_transferred:false
  };
  jsonEdits.push({path:["pure_math_R5_workflow_successor"],before_missing:true,after:clone(outMap.pure_math_R5_workflow_successor),reason:"explicit R5 SOURCE-only metadata"});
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
  const triggerLine="      - tools/current_runtime/main3908_f64_pure_math_group_relocation_v1/**\n";
  const triggerAnchor="      - tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/**\n";
  need(!publicWF.includes(triggerLine),"new authored SOURCE trigger absent from parent");
  publicWF=replaceAll(publicWF,triggerAnchor,triggerAnchor+triggerLine,"new actually-bound authored SOURCE trigger",publicEdits,1);
  function parts(raw) {
    const chunks=raw.split(/(?=^      - name: )/m);
    return {header:chunks.shift(),steps:chunks.map(s=>({name:s.match(/^      - name: (.+)$/m)?.[1],raw:s,
      run:(s.match(/^        run: \|\n([\s\S]*)/m)?.[1]||"").split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n").replace(/\n+$/,"\n")}))};
  }
  const cb=parts(bodies.beforeCombined),ca=parts(workflow),pb=parts(bodies.beforePublicWF),pa=parts(publicWF);
  need(cb.steps.length===64&&ca.steps.length===64&&pb.steps.length===10&&pa.steps.length===10,"exact64 and10 steps");
  need(eq(cb.steps.map(x=>x.name),ca.steps.map(x=>x.name))&&eq(pb.steps.map(x=>x.name),pa.steps.map(x=>x.name)),"all step names and order preserved");
  need(cb.header===ca.header,"complete combined header and permissions preserved");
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
    schema:"heptatorch.r5-workflow-source-successor-result.v1",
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
