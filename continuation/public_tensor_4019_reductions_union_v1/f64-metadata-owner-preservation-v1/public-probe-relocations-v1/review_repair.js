async function reviewPublicProbeRepair(H, IO, G, inputPin) {
  const files = new Map(), checks = [], routeChecks = [], segments = [];
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value==="object" ? Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])) : value;
  const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const ids=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  function need(ok,label){if(!ok)throw Error("independent whole repair replay: "+label);checks.push(label);}
  async function read(pin){
    need(pin&&typeof pin.path==="string"&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&pin.bytes<=1048576,
         "fixed bounded whole immutable blob "+(pin&&pin.path));
    const key=pin.path+"@"+pin.blob_sha;
    if(files.has(key))return files.get(key).raw;
    const raw=await IO.read(pin);
    need(equal(H.identity(raw),ids(pin)),"three complete physical identities "+pin.path);
    files.set(key,{pin,raw}); return raw;
  }
  const inputRaw=await read(inputPin),I=JSON.parse(inputRaw);
  need(I.schema==="heptatorch.f64-public-probe-relocations.replay-input.v1","closed replay input identity");
  const F={};
  for(const [role,pin]of Object.entries(I.construction_sources)){const raw=await read(pin);F[role]={pin,raw};}
  const constructRaw=await read(I.constructor);
  const constructed=Function(constructRaw+";return constructPublicProbeRepair")()(H,F);
  const findingRaw=await read(I.proofs.construction_finding);
  need(JSON.stringify(constructed,null,2)+"\n"===findingRaw,
       "complete actual2308-predicate construction result equals its whole retained bytes");
  need(constructed.predicate_count===2308&&constructed.unique_predicate_labels===1532&&
       constructed.actual_CPython===false&&constructed.actual_native===false&&constructed.native_activation===false,
       "construction scope is hosted source derivation only");
  const proof={};
  for(const [role,pin]of Object.entries(I.proofs))proof[role]=JSON.parse(await read(pin));
  need(equal(proof.direct_derivation.routes,constructed.direct_routes)&&
       equal(proof.ancestor_derivation.routes,constructed.complete_ancestor_routes),
       "all submitted direct and ancestor literal groups equal complete construction");
  function bytesEqual(a,b){return a.length===b.length&&a.every((v,i)=>v===b[i]);}
  function splice(raw,at,old,next,label){
    need(Number.isInteger(at)&&at>=0&&at+old.length<=raw.length&&
         bytesEqual(raw.slice(at,at+old.length),old),"independent exact byte slice "+label);
    const out=new Uint8Array(raw.length-old.length+next.length);
    out.set(raw.slice(0,at),0);out.set(next,at);out.set(raw.slice(at+old.length),at+next.length);
    return out;
  }
  for(const route of proof.direct_derivation.routes.concat(proof.ancestor_derivation.routes)){
    const before=H.utf8(await read(route.before)),after=H.utf8(await read(route.after));
    let current=before;
    for(const edit of route.ordered_literal_edits){
      need(edit.offset_in_current_before_bytes===edit.offset_in_current_after_bytes,
           "paired full byte offsets "+route.role+"/"+edit.role);
      current=splice(current,edit.offset_in_current_before_bytes,H.utf8(edit.before),H.utf8(edit.after),
                     route.role+"/"+edit.role+"/forward");
    }
    need(bytesEqual(current,after),"entire independent forward byte endpoint "+route.role);
    for(const edit of [...route.ordered_literal_edits].reverse())
      current=splice(current,edit.offset_in_current_after_bytes,H.utf8(edit.after),H.utf8(edit.before),
                     route.role+"/"+edit.role+"/inverse");
    need(bytesEqual(current,before),"entire independent inverse byte endpoint "+route.role);
    routeChecks.push({role:route.role,before:route.before,after:route.after,
                      literal_groups:route.ordered_literal_edits.length,all_bytes_forward_inverse:true});
  }
  need(routeChecks.length===10&&routeChecks.reduce((n,r)=>n+r.literal_groups,0)===87,
       "all ten complete routes and87 complete literal groups independently replayed");
  const algorithmOrigin=JSON.parse(await read(I.json_replay_origin));
  const jsonReports=[];
  for(const [role,beforeKey,afterKey]of [["component_derivation","old_component","new_component"],
                                      ["fixture_derivation","old_fixture","new_fixture"]]){
    const d=proof[role];
    need(d.replay_algorithm===algorithmOrigin.replay_algorithm&&equal(d.before,F[beforeKey].pin)&&
         equal(d.after,F[afterKey].pin),"whole fixed original JSON replay algorithm and endpoints "+role);
    const actual=Function(d.replay_algorithm+";return canonicalJSONDerivation")()(F[beforeKey].raw,F[afterKey].raw);
    for(const key of ["operations","original_object_key_orders","full_forward_inverse_verified",
                     "forward_reconstructs_order_in_ops","inverse_restores_original_object_key_orders"])
      need(equal(actual[key],d[key]),"complete JSON forward/inverse field "+role+"/"+key);
    jsonReports.push({role,operations:actual.operations.length,all_bytes_forward_inverse:true});
  }
  need(jsonReports[0].operations===19&&jsonReports[1].operations===28,
       "all47 complete metadata operations and exact serializer endpoints");
  const gateRaw=await read(I.gate),gateInputRaw=await read(I.gate_input),GI=JSON.parse(gateInputRaw);
  function regions(raw){
    const list=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],out={};
    for(let i=0;i<list.length;i++){
      need(!Object.hasOwn(out,list[i][1]),"one whole source declaration "+list[i][1]);
      out[list[i][1]]=raw.slice(list[i].index,i+1<list.length?list[i+1].index:raw.length);
    }
    return out;
  }
  const gateRegions=regions(gateRaw),gd=proof.source_gate_derivation;
  need(gd.before===null&&equal(gd.after,I.gate)&&gd.segments.map(s=>s.text).join("")===gateRaw,
       "complete new gate source partition reconstructs every byte");
  let offset=0,retained=0;
  for(const segment of gd.segments){
    need(segment.byte_offset===offset&&equal(H.identity(segment.text),segment.identity),
         "complete gate segment identity and offset "+segment.role);
    offset+=segment.identity.bytes;
    if(segment.kind==="whole_retained_definition"){
      const origin=await read(segment.origin);
      need(regions(origin)[segment.origin_definition]===segment.text&&gateRegions[segment.role]===segment.text,
           "entire original retained custody/source definition "+segment.role);
      retained++;
    }else need(["authored_header","authored_SOURCE_definition"].includes(segment.kind),
               "explicit newly authored SOURCE region "+segment.role);
    segments.push({role:segment.role,kind:segment.kind,identity:segment.identity,
                   ...(segment.origin?{origin:segment.origin}:{})});
  }
  need(offset===I.gate.bytes&&retained===12&&gd.segments.length===24,
       "whole47768-byte gate, twelve original definitions and twelve explicit new source regions");
  const gid=proof.source_gate_input_derivation;
  need(gid.before===null&&equal(gid.after,I.gate_input)&&gid.complete_utf8===gateInputRaw&&
       equal(gid.complete_value,GI)&&equal(GI.program,I.gate),"entire noncircular gate input construction");
  for(const [role,pin]of Object.entries(GI.current))need(equal(pin,F["new_"+role].pin),"current whole gate pin "+role);
  for(const [role,pin]of Object.entries(GI.original))need(equal(pin,F["old_"+role].pin),"original whole gate pin "+role);
  for(const pin of Object.values(GI.retained))await read(pin);
  const header=(name)=>{const match=gateRaw.match(new RegExp("^"+name+" = (.*)$","m"));
    need(!!match,"one complete gate constant "+name);return JSON.parse(match[1]);};
  need(header("PREFIX")===I.prefix&&GI.source_report.relative_path===header("REPORT_RELATIVE")&&
       GI.source_report.output_relative_path===header("OUTPUT_RELATIVE")&&GI.source_report.schema===header("SOURCE_SCHEMA"),
       "current same-job input/output source paths and schema are exact");
  const gp=gateRaw.match(/GUARD_PLAN = \(\n([\s\S]*?)\n\)\n/),rp=gateRaw.match(/REPORT_PLAN = \(\n([\s\S]*?)\n\)\n/);
  need(!!gp&&!!rp,"complete explicit guard and report control plans");
  const guardPlan=gp[1].trim().split("\n").map(line=>{
    const m=line.trim().match(/^\("([^"]+)", "([^"]+)", (True|False)\),$/);
    need(!!m,"closed guard control row");return [m[1],m[2],m[3]==="True"];});
  const reportPlan=rp[1].trim().split("\n").map(line=>JSON.parse(line.trim().replace(/,$/,"")));
  need(equal(guardPlan,GI.controls.guard)&&equal(reportPlan,GI.controls.report)&&
       guardPlan.length===18&&reportPlan.length===12&&GI.controls.total===30&&
       GI.controls.positive===4&&GI.controls.rejection===26&&guardPlan.filter(x=>x[2]).length===3,
       "all30 fixed SOURCE controls and exact4/26 expected outcomes");
  need(gateRegions.original_guard_controls.includes("body=[copy.deepcopy(node)]")&&
       gateRegions.original_guard_controls.includes("exec(compiled[role], environment)")&&
       gateRegions.original_guard_controls.includes('type(error) is ValueError')&&
       gateRegions.original_guard_controls.includes("str(error) ==")&&
       gateRegions.selected_guard.includes("ast.get_source_segment")&&
       gateRegions.selected_guard.includes("node.value.args[1].value == GUARD_MESSAGE"),
       "production SOURCE gate executes the full unique original need-call AST with intended error identity");
  need(gateRegions.current_report_controls.includes("copy.deepcopy(value)")&&
       gateRegions.current_report_controls.includes("call(selected)")&&
       gateRegions.current_report_controls.includes('type(error) is ValueError')&&
       gateRegions.current_report_controls.includes("len(mutations) + 1 == len(REPORT_PLAN) == 12"),
       "all eleven actual dictionary mutations exercise the current complete-report validator");
  need(gateRegions.main.includes('root == Path.cwd()')&&gateRegions.main.includes('sys.flags.isolated')&&
       gateRegions.main.includes('sys.flags.no_site')&&gateRegions.main.includes('sys.flags.dont_write_bytecode')&&
       gateRegions.main.includes('output.resolve() == output and not output.exists()')&&
       gateRegions.main.includes('root not in output.parents and root not in source_path.parents')&&
       gateRegions.main.includes('compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)'),
       "same-job canonical cwd, outside-checkout fresh output and all246 isolated compilations");
  need(gateRegions.validate_supplemental_sources.includes('whole(path, source[role]["complete_utf8_identity"], MAX_REPORT_BYTES)')&&
       gateRegions.main.includes("validate_supplemental_sources(source, source_path)")&&
       gateRegions.main.includes('write(output / "source-gate-report.json", report)')&&
       gateRegions.main.includes('raise primary'),
       "whole original supplemental reports and complete stopped gate report retained before failure propagation");
  need(equal(GI.contract.complete_old_admit,constructed.complete_semantic_change.complete_old_admit)&&
       equal(GI.contract.complete_new_admit,constructed.complete_semantic_change.complete_new_admit)&&
       equal(GI.contract.old_guard,constructed.complete_semantic_change.old_private_guard)&&
       equal(GI.contract.new_guard,constructed.complete_semantic_change.new_private_guard),
       "input binds both entire original/repaired admit functions and630-byte compound guards");
  const oldSourceRaw=await read(I.historical_SOURCE),oldSource=JSON.parse(oldSourceRaw);
  const oldFixture=JSON.parse(F.old_fixture.raw),newFixture=JSON.parse(F.new_fixture.raw);
  need(oldSource.schema===GI.source_report.schema&&oldSource.status==="PASS_SOURCE_IMPORT_CONTROLS_ONLY"&&
       oldSource.actual_CPython===true&&oldSource.actual_native===false&&oldSource.primary_present===false,
       "original actual453938-byte SOURCE report is whole read only for schema compatibility");
  need(equal(oldSource.complete_fixture_identity,ids(F.old_fixture.pin))&&
       equal(oldSource.complete_runtime_loading_component,F.old_component.pin)&&
       oldSource.complete_unique_input_paths===619&&oldSource.complete_compiled_inputs.length===242&&
       oldSource.declared_pin_occurrences===844&&oldSource.complete_imported_helper_modules.length===18,
       "original complete619/242/844 report and18 helper import boundary");
  const oldRegistry=Object.fromEntries(oldFixture.files.map(p=>[p.path,ids(p)]));
  need(equal(oldSource.complete_source_inputs,oldRegistry),"all historical complete source identities map exactly to original619 registry");
  const roles=[["original_mean_driver",oldFixture.programs.original_mean_driver]].concat(
    Object.entries(oldFixture.programs).filter(([role])=>!["runtime_candidate","initializer","source_controls","original_mean_driver"].includes(role)));
  need(equal(oldSource.complete_imported_helper_modules,roles.map(([role,source])=>({
    role,source,name:"hepta_public_union_source_"+role}))),"original real helper import ordering equals retained source program");
  need(oldSource.source_rejection_control_count===15&&oldSource.complete_negative_controls.length===15&&
       oldSource.original_full_package_import_controls===5&&oldSource.actual_class_source_checks===44&&
       oldSource.scalar_behavior_source_controls===75&&oldSource.terminal_owner_provenance_source_controls===14&&
       oldSource.complete_cleanup_errors.length===0&&oldSource.complete_retention_errors.length===0,
       "all original15/5/44/75/14 source report interfaces retained without numerical promotion");
  const interfaceRaw=await read(I.source_collector_origin);
  need(interfaceRaw.includes('target / "source-controls-report.json"')&&
       F.source_controls.raw.includes('output / "source-controls-report.json"'),
       "real original public SOURCE producer and consumer agree on precise report filename");
  const closure=proof.closure;
  const closureMap=new Map(closure.all_runtime_source_dependencies.map(p=>[p.path,p]));
  need(closureMap.size===629&&closure.entries.length===630&&closure.counts.existing===622&&
       closure.counts.new_targets===8&&closure.counts.whole_trees===176&&equal(closure.source_gate_input,I.gate_input),
       "complete629-source plus input630-path closure with622 exact originals and8 new paths");
  for(const pin of newFixture.files)need(equal(closureMap.get(pin.path),pin),"new SOURCE registry path in complete gate closure "+pin.path);
  for(const family of [GI.current,GI.original,GI.retained,{program:GI.program}])
    for(const pin of Object.values(family))need(equal(closureMap.get(pin.path),pin),"every gate dependency in exact closure "+pin.path);
  need(G&&typeof G.readPath==="function","fixed immutable Git tree verifier is supplied");
  for(const row of closure.entries){
    const current=await G.readPath(closure.baseline.tree,row.pin.path);
    need(equal(current,row.tree_entry),"independent complete tree path "+row.pin.path);
    need(row.tree_entry?row.tree_entry.type==="blob"&&row.tree_entry.sha===row.pin.blob_sha:
         row.pin.path.startsWith(I.prefix),"exact retained blob or explicit new namespace path "+row.pin.path);
  }
  need(closure.native_activation===false&&GI.scope.native_activation===false&&
       closure.actual_CPython_gate_executed===false&&gd.actual_CPython_controls_executed===false,
       "new gate actual30 CPython controls and every native qualification remain pending");
  const census=[...files.values()].map(({pin})=>pin).sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
  return {schema:"heptatorch.f64-public-probe-relocations.complete-replay-review.v1",
    status:"PASS_WHOLE_SOURCE_CONSTRUCTION_AND_FIXED_TREE_REPLAY_ONLY",
    construction_predicates:constructed.predicate_count,additional_reviewer_predicates:checks.length,
    total_hosted_predicates:constructed.predicate_count+checks.length,reviewer_checks:checks,
    complete_inputs:census,complete_input_count:census.length,complete_input_bytes:census.reduce((n,p)=>n+p.bytes,0),
    independent_byte_routes:routeChecks,complete_JSON_routes:jsonReports,complete_gate_regions:segments,
    source_gate_input:I.gate_input,source_gate:I.gate,fixture:F.new_fixture.pin,
    source_gate_planned_controls:{total:30,positive:4,rejection:26,guard:18,current_report:12,
      actual_CPython_executed:false},
    original_actual_SOURCE_compatibility:{source:I.historical_SOURCE,all_original_raw_bytes_preserved:true,
      original_raw_not_reserialized:true,only_safe_metadata_fields_inspected:true,
      historical_success_does_not_satisfy_new_source_gate:true},
    fixed_tree_closure:{baseline:closure.baseline,paths:630,existing:622,new_targets:8,whole_tree_identities:176},
    native_activation:false,actual_CPython:false,actual_native:false,actual_Torch:false,
    numerical_qualification_claimed:false,full_PyTorch_qualification:false};
}