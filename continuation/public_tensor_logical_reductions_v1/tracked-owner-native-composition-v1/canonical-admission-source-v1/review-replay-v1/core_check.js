async function loadReviewPackage(H, IO, G, entry, mode) {
  const mem = {}, eq = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const load = k => mem[k], store = (k,v) => { mem[k]=v; };
  async function readObject(pin) { const raw=await IO.read(pin); return {pin,raw,object:JSON.parse(raw)}; }
  const core=await readObject(entry.core_READY);store("A:Ready",core);
  const chosen=mode==="core"?core:await readObject(entry.wrapper_READY);
  if(mode!=="core")store("Y:Ready",chosen);
  const needCore=new Set(["qualifier","runtime","stage","source_profile","source_contract","source_controls","component","fixture","execution_contract","source_derivation","fixture_derivation","component_derivation","profile_derivation","hosted_review","closure"]);
  const needWrapper=new Set(["source_gate","post_stop_emitter","input","workflow","workflow_derivation","gate_derivation","emitter_derivation","input_derivation","hosted_review","closure"]);
  const requests=core.object.publication.files.filter(x=>needCore.has(x.role)).map(x=>({tag:"A:Candidate:"+x.role,row:x}));
  if(mode!=="core")requests.push(...chosen.object.publication.files.filter(x=>needWrapper.has(x.role)).map(x=>({tag:"Y:Candidate:"+x.role,row:x})));
  const results=await Promise.allSettled(requests.map(async ({tag,row})=>{
    const pin=row.after,raw=await IO.read(pin);
    return {tag,value:pin.path.endsWith(".json")?{pin,raw,object:JSON.parse(raw)}:{pin,raw}};
  }));
  for(const result of results){if(result.status!=="fulfilled")throw result.reason;store(result.value.tag,result.value.value);}
  const F=load("A:Candidate:fixture").object,C=load("A:Candidate:component").object;
  store("N:Candidate:fixture",await readObject(core.object.provenance.original_canonical_fixture));
  store("N:Candidate:component",await readObject(C.original_HELD_parent_component));
  store("N:LogicalFixture",await readObject(C.original_logical_source_fixture));
  store("N:Candidate:verifier",{pin:core.object.provenance.original_package_verifier,raw:await IO.read(core.object.provenance.original_package_verifier)});
  function jsonConstant(raw,name){const line=raw.split("\n").filter(x=>x.startsWith(name+" = "));if(line.length!==1)throw Error("one constant "+name);let expr=line[0].slice(name.length+3);if(expr.startsWith("json.loads(r'''")&&expr.endsWith("''')"))expr=expr.slice("json.loads(r'''".length,-4);return JSON.parse(expr);}
  const source=load("A:Candidate:source_controls").raw;
  store("A:SourceFixed",jsonConstant(source,"FIXED"));
  store("A:ExpectedProgramNames",jsonConstant(source,"EXPECTED_PROGRAM_NAMES"));
  store("A:NativePublicRoutes",core.object.provenance.complete16_native_public_routes);
  store("A:SourceAncestryRoutes",core.object.provenance.complete18_SOURCE_ancestry_routes);
  for(const [i,role]of ["qualifier","runtime","stage"].entries())store("A:Route:"+role,C.complete_code_routes[i]);
  const sourceDerivation=load("A:Candidate:source_derivation").object;
  function replay(before,after,edits){let value=before;for(const e of edits){if(!e.old||value.split(e.old).length-1!==e.count)throw Error("exact forward anchor");value=value.split(e.old).join(e.new)}if(value!==after)throw Error("whole forward bytes");for(let i=edits.length-1;i>=0;i--){const e=edits[i];if(!e.new||value.split(e.new).length-1!==e.count)throw Error("exact inverse anchor");value=value.split(e.new).join(e.old)}if(value!==before)throw Error("whole inverse bytes");}
  replay(await IO.read(sourceDerivation.before),source,sourceDerivation.edits);
  function regions(raw){const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)/gm)];return Object.fromEntries(matches.map((m,i)=>[m[1],raw.slice(m.index,matches[i+1]?.index||raw.length)]));}
  const oldRegions=regions(await IO.read(sourceDerivation.before)),newRegions=regions(source);
  for(const row of sourceDerivation.custody){if(oldRegions[row.name]!==newRegions[row.name]||!eq(H.identity(oldRegions[row.name]),row.complete_before)||!eq(H.identity(newRegions[row.name]),row.complete_after))throw Error("custody original complete region "+row.name);}
  if(sourceDerivation.custody.length!==12)throw Error("12 complete custody regions");
  store("A:SourcePresealReview",sourceDerivation);
  const tree=mode==="core"?entry.core_baseline.tree:entry.wrapper_baseline.tree;
  const pins=mode==="core"?F.files:[...load("Y:Candidate:input").object.files,load("Y:Candidate:input").pin,load("Y:Candidate:workflow").pin];
  const treeResults=await Promise.allSettled(pins.map(async pin=>({pin,entry:await G.readPath(tree,pin.path)})));
  const rows=[];
  for(const result of treeResults){if(result.status!=="fulfilled")throw result.reason;const row=result.value;if(row.entry===null){if(!row.pin.path.startsWith(core.object.prefix)&&!(mode!=="core"&&row.pin.path===load("Y:Candidate:workflow").pin.path))throw Error("missing inherited path "+row.pin.path);rows.push({...row,state:"ABSENT_NEW_PATH"})}else{if(row.entry.sha!==row.pin.blob_sha||row.entry.type!=="blob"||row.entry.mode!=="100644")throw Error("exact regular tree path "+row.pin.path);rows.push({...row,state:"EXACT_EXISTING_REGULAR_BLOB"})}}
  if(mode==="core"){load("A:Candidate:closure").object.checkout_rows=rows;}
  else{
    load("Y:Candidate:closure").object.complete_checkout_rows=rows;
    store("Y:CheckoutPaths",load("Y:Candidate:closure").object.exact_checkout_paths);
    store("Y:TriggerPaths",load("Y:Candidate:closure").object.exact_push_trigger_paths);
    for(const [name,role]of [["WorkflowDerivation","workflow_derivation"],["GateDerivation","gate_derivation"],["EmitterDerivation","emitter_derivation"],["InputDerivation","input_derivation"]])store("Y:"+name,load("Y:Candidate:"+role).object);
  }
  return {load,store,replay,preflight:{complete_SOURCE_forward_inverse_reexecuted:true,complete_original12_custody_regions_recomputed:true,whole_tree_rows:rows.length,tree,no_author_PASS_rows_used_as_predicates:true}};
}

async function runCore(H, IO, G, entry) {
const context=await loadReviewPackage(H,IO,G,entry,"core"),load=context.load;
const checks=[];function need(ok,label,detail){if(!ok)throw Error(label);checks.push({label,status:"PASS",...(detail===undefined?{}:{detail})})}
const I=load("A:Candidate:fixture").object,C=load("A:Candidate:component").object,P=load("A:Candidate:source_profile").object,parent=load("N:Candidate:fixture").object,contract=load("A:Candidate:source_contract").object,fixed=load("A:SourceFixed"),registry=new Map(I.files.map(x=>[x.path,x]));
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(I.files.length===862&&registry.size===862,"exact862 current source inputs");need(I.files.filter(x=>x.path.endsWith(".py")).length===326,"exact326 complete Python inputs");need(equal(I.files.slice(0,854),parent.files),"original854 ordered prefix unchanged");
for(const pin of [...Object.values(fixed),...Object.values(I.programs),I.component,I.runtime_loading_component])need(equal(registry.get(pin.path),pin),"exact source dependency "+pin.path);
need(equal(Object.keys(I.programs).sort(),load("A:ExpectedProgramNames")),"exact25 executable profile roles");
for(const k of ["actual_native","actual_Torch","actual_HIA_compiler","old_image_qualification_transferred","full_PyTorch_qualification","native_execution_enabled","native_constructor_enabled"])need(I[k]===false,"HELD flag "+k);
for(const k of ["admitted_composition","required_common_build_fixture","required_actual_native_admission"])need(I[k]===null,"absent native prerequisite "+k);
need(equal(I.required_actual_evidence,parent.required_actual_evidence),"no new native qualification evidence fabricated");
need(equal(I.qualifier_fixed_contract,parent.qualifier_fixed_contract)&&equal(I.qualifier_public_contract,parent.qualifier_public_contract),"whole qualifier FIXED and PUBLIC unchanged");
need(equal(I.source_control_contract,contract),"exact three-key source consumer contract");
need(equal(Object.keys(contract).sort(),["complete_control_groups","fields","whole_parent_routes"]),"original finite consumer exact contract schema");
need(equal(I.original_HELD_guard_source_control_contract,parent.source_control_contract),"original34 guard schema retained separately");
need(equal(contract.whole_parent_routes,load("A:NativePublicRoutes"))&&contract.whole_parent_routes.length===16,"all16 native-public routes retained");
need(equal(I.complete_source_ancestry_routes,load("A:SourceAncestryRoutes"))&&I.complete_source_ancestry_routes.length===18,"all18 source ancestry routes retained");
need(equal(P.source_bindings.runtime,I.programs.runtime_candidate)&&equal(P.source_bindings.qualifier,I.programs.qualifier)&&equal(P.source_bindings.initializer,I.programs.initializer)&&equal(P.source_bindings.functional,I.programs.functional),"final staged profile bindings");
need(equal(P.source_bindings.package_verifier,I.programs.package_verifier)&&equal(P.source_bindings.held_parent_component,load("N:Candidate:component").pin),"profile verifier and historical complete component bindings");
need(P.status==="HELD_EXPLICIT_COMPOSITION_PENDING_CURRENT_SOURCE_BUILD_AND_ADMISSION"&&P.native_admission===null&&P.native_constructor_enabled===false&&P.common_build_fixture===null,"source profile remains explicitly HELD");
need(equal(P.reviewed_common_source_fixture,I.common_build_fixture)&&equal(P.complete_unit_inputs,I.complete_core_unit_inputs),"current repaired common and complete tracked unit inputs");
for(const [field,role]of [["runtime","runtime_candidate"],["qualifier","qualifier"],["stage_package","stage_package"],["source_controls","source_controls"]])need(equal(C[field],I.programs[role]),"current component role "+field);
need(equal(C.original_HELD_parent_component,load("N:Candidate:component").pin)&&equal(C.canonical_admission_source_contract,load("A:Candidate:source_contract").pin)&&equal(C.source_profile,I.programs.source_profile),"current component has full current SOURCE bindings");
need(C.current_native_admission===null&&C.current_finite_qualification===null&&C.admitted_composition===null,"component remains native HELD");
need(equal(C.finite_counts,{collectors:8,calls_per_cold:840,retained_calls_per_cold:768,parser_calls_per_cold:72,reference_comparisons:1680,cold_comparisons:840,native_children:16,reference_children:8,child_seconds:600}),"all original finite plans and1680/840 requirements");
need(C.native_counts.cold_builds===2&&C.native_counts.objects_per_cold===64&&C.native_counts.main_relocations===31889&&C.native_counts.probe_relocations===31896&&C.native_counts.all_calls===45478,"whole native source construction counts unchanged");
need(equal(C.whole_public_refusal_owner_scope,parent.whole_public_refusal_owner_scope),"strict whole Owner refusal equality, metadata0/1/2/4/5/6 and op13/96 retained");
const priorNames=load("N:LogicalFixture").object;
for(const k of ["method_source_control_names","composition_source_control_names","report_json_boundary_control_names"])need(equal(I[k],priorNames[k]),"complete original control names "+k);
for(const [group,n]of Object.entries({method_controls:322,composition_controls:18,report_json_boundary_controls:7,canonical_held_guard_controls:34,real_file_controls:2,native_route_source_controls:3}))need(contract.complete_control_groups[group].length===n&&contract.complete_control_groups[group].every(x=>x[1]==="PASS"),"complete fixed control group "+group);
for(const [k,n]of Object.entries({complete_file_count:862,complete_python_count:326,staging_original_roles:26,staging_changed_original_roles:2,staging_additional_roles:4,staging_complete_files:30,complete_runtime_declarations:216,complete_runtime_qualified_names:215,unchanged_runtime_declarations:214,method_report_tuple_field_count:684}))need(contract.fields[k]===n,"complete consumer field "+k);
const fullRoutes=[];
for(const role of ["qualifier","runtime","stage"]){const route=load("A:Route:"+role),before=await IO.read(route.before),after=await IO.read(route.after);let forward=before;for(const [i,e]of route.edits.entries()){need(forward.split(e.old).length-1===e.count,role+" forward anchor "+i);forward=forward.split(e.old).join(e.new)}need(forward===after,role+" complete forward bytes");let inverse=after;for(let i=route.edits.length-1;i>=0;i--){const e=route.edits[i];need(inverse.split(e.new).length-1===e.count,role+" inverse anchor "+i);inverse=inverse.split(e.new).join(e.old)}need(inverse===before,role+" complete inverse bytes");fullRoutes.push(route)}
need(fullRoutes.reduce((n,r)=>n+r.edits.length,0)===53&&fullRoutes.reduce((n,r)=>n+r.edits.reduce((s,e)=>s+e.count,0),0)===57,"three whole source routes53 groups57 occurrences");
for(const k of ["qualifier","runtime","stage","source_controls","source_profile","source_contract","component","fixture"]){const v=load("A:Candidate:"+k),raw=await IO.read(v.pin);need(equal(H.identity(raw),{blob_sha:v.pin.blob_sha,bytes:v.pin.bytes,sha256:v.pin.sha256}),"whole immutable candidate triple identity "+k)}
need(load("A:SourcePresealReview").custody.length===12&&load("A:SourcePresealReview").full_forward_inverse,"original12 custody regions and full19-edit SOURCE replay");
const rows=load("A:Candidate:closure").object.checkout_rows;for(const row of rows)need(row.state==="ABSENT_NEW_PATH"?row.entry===null:row.entry.sha===row.pin.blob_sha,"complete checkout tree "+row.pin.path);
const previous=load("A:Candidate:hosted_review").object;
if(checks.length!==1081||!equal(checks,previous.results))throw Error("1081 independently recomputed predicates differ from original full ordered author review");
return {schema:"heptatorch.canonical-source-independent-hosted-replay.v1",status:"PASS_REEXECUTED_ORIGINAL1081_PREDICATES",checks:checks.length,results:checks,original_author_review:load("A:Candidate:hosted_review").pin,preflight:context.preflight,author_results_used_only_after_execution_for_exact_equality:true,actual_CPython:false,native_qualification:false};
}
