async function deriveF64MeanADFixture(I,B,H) {
  const checks=[],need=(ok,message)=>{checks.push({check:message,passed:!!ok});if(!ok)throw Error(message);},
    clone=x=>JSON.parse(JSON.stringify(x)),canonical=x=>Array.isArray(x)?x.map(canonical):(x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x),same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),
    enc=x=>JSON.stringify(x,null,2)+"\n",ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p){const raw=await B(p);need(typeof raw==="string"&&same(H.identity(raw),ident(p)),"whole input "+p.path);return raw;}
  const before=await read(I.before),F=JSON.parse(before);
  need(enc(F)===before,"complete fixed fixture serialization");
  need(F.schema==="heptatorch.f64.mean-noad.native-fixture-input.v1"&&F.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE","unchanged pending noAD predecessor");
  const construction=JSON.parse(await read(I.source.construction)),CI=JSON.parse(await read(I.source.input)),
    component=JSON.parse(await read(I.source.component)),plan=JSON.parse(await read(I.suite.plan)),
    outerRaw=await read(I.outer.template),outer=JSON.parse(outerRaw);
  await read(I.source.constructor);await read(I.outer.program);
  need(same(CI.component,I.source.component)&&same(construction.component,I.source.component),"whole current component aliases");
  need(same(construction.candidate_source,I.candidate_source),"complete reconstructed candidate source");
  need(same(construction.main,{core_functions:4012,native_definitions:4040,global_exports:4023,all_calls:45404,external_calls:31835,objects:64}),"exact actual complete SOURCE main counts");
  need(construction.probe.all_calls===45412&&construction.probe.external_calls===31842,"complete SOURCE probe counts");
  need(component.changed_functions.length===11&&component.added_functions.length===7&&component.moves.length===0&&CI.candidate_units.length===7,"complete HIA composition population");
  need(plan.schema==="heptatorch.f64.mean-ad.actual-plan.v1"&&plan.cases.length===71&&plan.native_only.length===14,"complete reviewed AD case plan");
  need(typeof I.publication==="string"&&/^[0-9a-f]{40}$/.test(I.publication),"exact published SOURCE commit");
  const G=clone(F),edits=[];
  function set(path,value){
    const fields=path.split("."),key=fields.pop();let parent=G;
    for(const p of fields){need(Object.prototype.hasOwnProperty.call(parent,p),"existing fixture parent "+path);parent=parent[p];}
    const existed=Object.prototype.hasOwnProperty.call(parent,key),old=existed?clone(parent[key]):null;
    need(!existed||!same(old,value),"nonempty exact field edit "+path);
    edits.push({path,before_exists:existed,before:old,after:clone(value)});
    parent[key]=clone(value);
  }
  set("schema","heptatorch.f64.mean-ad.native-fixture-input.v1");
  set("baseline_commit",I.publication);set("candidate_source_publication",I.publication);
  for(const role of ["driver","prepare","build","gate","qualifier","runtime_candidate"])
    set("programs."+role,I.programs[role]);
  set("programs.suite",I.suite.suite);set("programs.api_extension",I.suite.api);
  set("dependencies.candidate_typed_calls",I.programs.typed);
  set("source_construction",I.source.construction);set("source_constructor",I.source.constructor);
  set("source_constructor_input",I.source.input);set("candidate_component",I.source.component);
  set("candidate_units",CI.candidate_units);
  set("candidate",I.programs.runtime_candidate);set("component",I.programs.runtime_component);
  set("runtime_loading_component",I.programs.runtime_component);set("plan",I.suite.plan);
  set("paired_cases",71);set("native_only_controls",14);set("full_comparisons_planned",142);
  set("actual_native_only_controls_planned",28);
  set("scope.candidate_core_functions",4012);set("scope.candidate_scoped_functions",4040);
  set("scope.main_calls",45404);set("scope.main_external_calls",31835);
  set("scope.probe_calls",45412);set("scope.probe_external_calls",31842);
  set("scope.changed_HIA_functions",component.changed_functions.map(x=>x.name));
  set("scope.added_functions",7);set("scope.f64_mean_ad_candidate_included",true);
  const additions=[...Object.values(I.programs),...Object.values(I.suite),
    I.source.construction,I.source.constructor,I.source.input,I.source.component,
    CI.complete_unit_inputs,CI.function_component,...CI.candidate_units.map(x=>x.after)];
  const files=new Map(F.files.map(p=>[p.path,p]));
  need(files.size===F.files.length&&F.files.length===138,"entire unique138 predecessor inputs retained");
  const verified=new Map();
  for(const p of additions){
    need(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes(".."),"canonical added input path "+p.path);
    if(files.has(p.path))need(same(files.get(p.path),p),"same-path complete identity preserved "+p.path);
    else files.set(p.path,p);
    if(!verified.has(p.path)){await read(p);verified.set(p.path,p);}
  }
  set("files",[...files.values()].sort((a,b)=>a.path.localeCompare(b.path)));
  const rows=new Map(G.files.map(p=>[p.path,p]));
  for(const p of F.files)need(same(rows.get(p.path),p),"whole predecessor input preserved "+p.path);
  for(const [role,p]of Object.entries(G.programs))need(same(rows.get(p.path),p),"actual complete program role "+role);
  for(const [role,p]of Object.entries(G.dependencies))need(same(rows.get(p.path),p),"actual complete dependency role "+role);
  for(const role of ["candidate","component","runtime_loading_component","source_construction","source_constructor","source_constructor_input","candidate_component","plan"])
    need(same(rows.get(G[role].path),G[role]),"actual closed fixture alias "+role);
  need(G.programs.native_adapter.blob_sha==="d83fbddd6567070bd500fa399cae40b15b319800"&&same(G.original_roles,F.original_roles)&&same(G.private_boundary,F.private_boundary),"original adapter and private role dictionaries unchanged");
  need(G.per_child_timeout_seconds===600&&G.complete_empty_Owner_proofs_planned===2&&G.empty_owner_proofs_per_cold_execution===1&&G.actual_reference_processes_planned===1&&G.actual_native_Runtime_processes_planned===2,"three original600-second child processes and two original empty proofs");
  for(const k of ["original_private_boundary_SOURCE_controls_planned","actual_supervised_smoke_processes_planned","actual_SOURCE_control_processes_planned","original_Prepared_SOURCE_controls_planned"])
    need(G[k]===F[k],"original SOURCE controls retained "+k);
  for(const k of ["canonical_installation_modified","candidate_installation_admitted","old_image_qualification_transferred","actual_CPython","actual_Torch","actual_native","full_PyTorch_qualification"])
    need(G[k]===false&&F[k]===false,"original pending qualification flag "+k);
  const qualifier=await read(I.programs.qualifier),m=qualifier.match(/FIXED = json\.loads\(r'''([\s\S]*?)'''\)/);
  need(!!m,"whole qualifier closed FIXED input");const fixed=JSON.parse(m[1]);
  for(const k of ["base_source","base_native","candidate_component","source_construction","runtime_base","source_spec","public_contract","native_tools"])
    need(same(fixed[k],G[k]),"actual qualifier fixture join "+k);
  for(const k of ["prepare","build"])need(same(fixed[k],G.programs[k]),"actual qualifier producer "+k);
  for(const [k,p]of Object.entries(fixed.dependencies))need(same(p,G.dependencies[k]),"actual qualifier dependency "+k);
  const restored=clone(G);
  for(const e of [...edits].reverse()){const fields=e.path.split("."),key=fields.pop();let parent=restored;for(const p of fields)parent=parent[p];need(same(parent[key],e.after),"reverse complete field "+e.path);if(e.before_exists)parent[key]=clone(e.before);else delete parent[key];}
  need(enc(restored)===before,"complete fixture whole inverse");
  const after=enc(G),afterPin={path:I.prefix+"fixture-input.json",...H.identity(after)};
  need(outer.schema==="heptatorch.collector.outer-supervision.fixed-input.v1"&&same(outer.wrapper,I.outer.program),"exact final external supervision template");
  need(same(outer.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),"independent fixed3600/30/60 deadlines");
  const newOuter=clone(outer);
  newOuter.collectors=[{key:"f64_mean_ad",driver:G.programs.driver,fixture:afterPin,fixture_argument:"--fixture-sha256",fixture_path_argument:null}];
  const newOuterRaw=enc(newOuter),outerPin={path:I.prefix+"collector-supervision-input.json",...H.identity(newOuterRaw)};
  const inverseOuter=clone(newOuter);inverseOuter.collectors=clone(outer.collectors);
  need(enc(inverseOuter)===outerRaw,"single full collector-list inverse restores original four-input template");
  need(!rows.has(outerPin.path)&&!rows.has(I.outer.program.path),"outer identity input is outside fixture to prevent a self-reference cycle");
  return {schema:"heptatorch.f64.mean-ad.complete-fixture-and-supervision-derivation.v1",
    status:"PASS_FINITE_WHOLE_FORWARD_INVERSE_ONLY",fixture:{before:I.before,after:afterPin,edits,complete_before:before,complete_after:after,complete_inverse:enc(restored)},
    supervision:{before:I.outer.template,after:outerPin,edits:[{path:"collectors",before:outer.collectors,after:newOuter.collectors}],complete_before:outerRaw,complete_after:newOuterRaw,complete_inverse:enc(inverseOuter)},
    original_inputs_retained:F.files.length,actual_fixture_inputs:G.files.length,added_inputs:verified.size,
    complete_new_input_pins:[...verified.values()],checks,complete_checks:checks.length,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
