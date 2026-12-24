function constructPublicProbeRepair(H, F) {
  const clone = value => JSON.parse(JSON.stringify(value));
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
  const equivalent = (a, b) => same(canonical(a), canonical(b));
  const checks = [];
  function need(ok, label) { if (!ok) throw Error("public probe repair construction: " + label); checks.push(label); }
  const ids = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
  const short = p => JSON.stringify({bytes:p.bytes, sha256:p.sha256});
  function line(raw, prefix) {
    const rows = raw.split("\n").filter(x => x.startsWith(prefix));
    need(rows.length === 1, "one complete binding line " + prefix);
    return rows[0];
  }
  function binding(raw, name) {
    const source = line(raw, name + " = json.loads(");
    let value = source.slice((name + " = json.loads(").length, -1);
    if (value.startsWith("r'''") && value.endsWith("'''")) return JSON.parse(value.slice(4,-3));
    if (value.startsWith('r"""') && value.endsWith('"""')) return JSON.parse(value.slice(4,-3));
    return JSON.parse(JSON.parse(value));
  }
  function regions(raw) {
    const declarations = [...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)], out = {};
    for (let i=0;i<declarations.length;i++) {
      need(!Object.hasOwn(out,declarations[i][1]),"unique full declaration "+declarations[i][1]);
      out[declarations[i][1]]=raw.slice(declarations[i].index,i+1<declarations.length?declarations[i+1].index:raw.length);
    }
    return out;
  }
  function byteIndex(raw, target) {
    let bytes=0, index=0;
    while (index<raw.length && bytes<target) {
      const c=raw.codePointAt(index); bytes += c<0x80?1:c<0x800?2:c<0x10000?3:4; index += c>0xffff?2:1;
    }
    need(bytes===target,"exact UTF8 boundary for whole literal replay");
    return index;
  }
  function replay(before, edits, after) {
    let raw=before;
    for (const edit of edits) {
      need(Number.isInteger(edit.offset_in_current_before_bytes) &&
           edit.offset_in_current_before_bytes===edit.offset_in_current_after_bytes,
           "same exact forward/inverse byte offset "+edit.role);
      const at=byteIndex(raw,edit.offset_in_current_before_bytes);
      need(raw.slice(at,at+edit.before.length)===edit.before,"whole forward literal anchor "+edit.role);
      raw=raw.slice(0,at)+edit.after+raw.slice(at+edit.before.length);
    }
    need(raw===after,"full forward endpoint");
    for (const edit of [...edits].reverse()) {
      const at=byteIndex(raw,edit.offset_in_current_after_bytes);
      need(raw.slice(at,at+edit.after.length)===edit.after,"whole inverse literal anchor "+edit.role);
      raw=raw.slice(0,at)+edit.before+raw.slice(at+edit.after.length);
    }
    need(raw===before,"full inverse endpoint");
  }
  function apply(before, pairs) {
    let raw=before; const edits=[];
    for (const [role,old,next] of pairs) {
      need(typeof old==="string" && old.length>0 && typeof next==="string" && next.length>0 &&
           old!==next && raw.split(old).length===2, "one complete literal occurrence "+role);
      const at=raw.indexOf(old), offset=H.utf8(raw.slice(0,at)).length;
      edits.push({role,before:old,after:next,offset_in_current_before_bytes:offset,offset_in_current_after_bytes:offset});
      raw=raw.slice(0,at)+next+raw.slice(at+old.length);
    }
    replay(before,edits,raw);
    return {raw,edits};
  }
  function route(role,before,after,pairs) {
    const value=apply(before.raw,pairs);
    need(value.raw===after.raw,"complete "+role+" candidate endpoint");
    return {role,before:before.pin,after:after.pin,ordered_literal_edits:value.edits,full_forward_inverse_verified:true};
  }
  for (const [role, file] of Object.entries(F)) {
    need(equivalent(H.identity(file.raw),ids(file.pin)),"all three complete immutable identities "+role);
  }
  const oldPrefix="continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/";
  const newPrefix="continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/";
  const oldConfig=binding(F.old_verifier.raw,"CONFIG"), newConfig=binding(F.new_verifier.raw,"CONFIG");
  const expectedConfig=clone(oldConfig); expectedConfig.public_prefix=newPrefix;
  const changedPrograms=[];
  for (const [role,path] of Object.entries(expectedConfig.expected_program_paths)) {
    if (path.startsWith(oldPrefix) && ["package_verifier","qualifier","runtime_candidate","stage_package"].includes(role)) {
      expectedConfig.expected_program_paths[role]=newPrefix+path.slice(oldPrefix.length); changedPrograms.push(role);
    }
  }
  need(changedPrograms.length===4 && same(expectedConfig,newConfig),"only public prefix and four expected program paths change in whole CONFIG");
  const tables={};
  for(const name of ["QUALIFIER_PAIRS","LOADER_PAIRS","STAGE_PAIRS","SOURCE_PAIRS","SAVE_PAIRS","BEHAVIOR_PAIRS","TERMINAL_PAIRS"]) {
    tables[name]={old:binding(F.old_verifier.raw,name),next:binding(F.new_verifier.raw,name)};
  }
  const oldLiteral='         and private["stack"] == probe_budget and private["actual_relocations"] == relocations == 31895\n';
  const newLiteral=oldLiteral.replace("31895","31896");
  const oldPrefixLine='PREFIX = "'+oldPrefix+'"\n', newPrefixLine='PREFIX = "'+newPrefix+'"\n';
  need(tables.QUALIFIER_PAIRS.old.length===13 && same(tables.QUALIFIER_PAIRS.next,
       tables.QUALIFIER_PAIRS.old.concat([
       ["exact-current-original-producer-probe-relocations",oldLiteral,newLiteral],
       ["independent-probe-repair-public-fixture",oldPrefixLine,newPrefixLine]])),
       "all thirteen qualifier literal groups retained then exact semantic and fixture additions");
  need(tables.STAGE_PAIRS.old.length===11 && same(tables.STAGE_PAIRS.next,tables.STAGE_PAIRS.old.concat([
       ["independent-probe-repair-source-fixture",oldPrefixLine,newPrefixLine]])),
       "all eleven stage literal groups retained then one fixture prefix addition");
  for(const name of ["LOADER_PAIRS","SOURCE_PAIRS","SAVE_PAIRS","BEHAVIOR_PAIRS","TERMINAL_PAIRS"])
    need(same(tables[name].old,tables[name].next),"whole original "+name+" table unchanged");
  const direct=[];
  direct.push(route("verifier",F.old_verifier,F.new_verifier,["CONFIG","QUALIFIER_PAIRS","STAGE_PAIRS"].map(name=>
    ["complete-"+name+"-binding",line(F.old_verifier.raw,name+" = json.loads("),line(F.new_verifier.raw,name+" = json.loads(")])));
  direct.push(route("qualifier",F.old_qualifier,F.new_qualifier,[
    ["complete-repaired-public-verifier-binding",line(F.old_qualifier.raw,"PUBLIC = "),line(F.new_qualifier.raw,"PUBLIC = ")],
    ["independent-current-fixture-prefix",oldPrefixLine,newPrefixLine],
    ["one-current-producer-relocation-constant",oldLiteral,newLiteral]]));
  direct.push(route("runtime",F.old_runtime,F.new_runtime,[
    ["complete-repaired-qualifier-identity",short(F.old_qualifier.pin),short(F.new_qualifier.pin)]]));
  direct.push(route("stage",F.old_stage,F.new_stage,[
    ["independent-current-source-fixture",oldPrefixLine,newPrefixLine]]));
  need(direct.reduce((n,r)=>n+r.ordered_literal_edits.length,0)===8,"four complete direct routes and eight literal groups");
  const vf0=regions(F.old_verifier.raw), vf1=regions(F.new_verifier.raw);
  need(same(Object.keys(vf0),Object.keys(vf1)) && Object.keys(vf0).every(k=>vf0[k]===vf1[k]),"every complete verifier function body preserved");
  const st0=regions(F.old_stage.raw),st1=regions(F.new_stage.raw);
  need(same(Object.keys(st0),Object.keys(st1))&&Object.keys(st0).every(k=>st0[k]===st1[k]),"every complete stage function body preserved");
  const q0=regions(F.old_qualifier.raw),q1=regions(F.new_qualifier.raw);
  need(same(Object.keys(q0),Object.keys(q1)) && Object.keys(q0).every(k=>k==="admit"||q0[k]===q1[k]),
       "four other complete qualifier definitions preserved");
  need(q0.admit.split(oldLiteral).length===2 && q0.admit.replace(oldLiteral,newLiteral)===q1.admit,
       "complete19873-byte admission changes only the one guard literal");
  const oldI=JSON.parse(F.old_fixture.raw),newI=JSON.parse(F.new_fixture.raw),ancestorI=JSON.parse(F.ancestor_fixture.raw);
  const oldC=JSON.parse(F.old_component.raw),newC=JSON.parse(F.new_component.raw);
  const ancestorRoutes=[], derived={};
  for(const variant of ["old","new"]) {
    const config=variant==="old"?oldConfig:newConfig,I=variant==="old"?oldI:newI,tableKey=variant==="old"?"old":"next";
    const publicValue={parents:config.parents,package_verifier:I.programs.package_verifier,
      initializer:I.programs.initializer,profile_schema:config.profile.schema};
    const qualifierPairs=[
      ["complete-owner-successor-native-bindings",line(F.ancestor_qualifier.raw,"FIXED = "),
        "FIXED = json.loads(r'''"+JSON.stringify(config.native_fixed)+"''')"],
      ["complete-thirteen-parent-public-bindings",line(F.ancestor_qualifier.raw,"PUBLIC = "),
        "PUBLIC = json.loads(r'''"+JSON.stringify(publicValue)+"''')"],
    ].concat(tables.QUALIFIER_PAIRS[tableKey]);
    const q=route(variant+"-complete-ancestor-qualifier",F.ancestor_qualifier,F[variant+"_qualifier"],qualifierPairs);
    const loaderPairs=[["exact-whole-owner-successor-qualifier",short(config.prior.qualifier),short(I.programs.qualifier)]]
      .concat(tables.LOADER_PAIRS[tableKey]);
    const loader=apply(F.ancestor_runtime.raw,loaderPairs);
    const saved=apply(loader.raw,tables.SAVE_PAIRS[tableKey]);
    need(saved.raw===F[variant+"_runtime"].raw,"complete "+variant+" loader and terminal receipt runtime endpoint");
    const runtimeRoute={role:variant+"-complete-ancestor-runtime",before:F.ancestor_runtime.pin,
       after:F[variant+"_runtime"].pin,ordered_literal_edits:loader.edits.concat(saved.edits),
       full_forward_inverse_verified:true,loader_group_count:loader.edits.length,
       terminal_receipt_group_count:saved.edits.length};
    replay(F.ancestor_runtime.raw,runtimeRoute.ordered_literal_edits,F[variant+"_runtime"].raw);
    const stage=route(variant+"-complete-ancestor-stage",F.ancestor_stage,F[variant+"_stage"],tables.STAGE_PAIRS[tableKey]);
    const contract=clone(ancestorI.source_control_contract);
    contract.loader_literal_edits=contract.loader_literal_edits.concat(loaderPairs.map(([,old,next])=>({old,new:next})));
    contract.whole_parent_route_roles=config.routes;
    contract.additional_actual_source_rejection_controls=config.source_rejections;
    contract.terminal_receipt_literal_edits=tables.SAVE_PAIRS[tableKey].map(([,old,next])=>({old,new:next}));
    contract.terminal_provenance_source=config.terminal_provenance_source;
    contract.terminal_owner_provenance_controls=14;
    need(equivalent(contract,I.source_control_contract),"entire "+variant+" SOURCE contract derives from unchanged canonical ancestor");
    derived[variant]={q_edits:q.ordered_literal_edits,loader_edits:loader.edits,save_edits:saved.edits,source_contract:contract};
    ancestorRoutes.push(q,runtimeRoute,stage);
  }
  const expectedComponent=clone(oldC);
  expectedComponent.candidate=F.new_runtime.pin;
  expectedComponent.qualifier=F.new_qualifier.pin;
  expectedComponent.package_verifier=F.new_verifier.pin;
  expectedComponent.loader_edits=derived.new.loader_edits;
  expectedComponent.source_control_loader_literal_edits=derived.new.source_contract.loader_literal_edits;
  expectedComponent.qualifier_derivation=derived.new.q_edits;
  function nativeBody(raw) {
    const start='    source = canonical(profile["source_directory"], True)\n', end='    proof = dict(';
    need(raw.split(start).length===2 && raw.split(end).length===2,"one complete native admission region");
    const a=raw.indexOf(start),b=raw.indexOf(end);need(b>a,"complete native region order");
    return raw.slice(a,b);
  }
  need(equivalent(H.identity(nativeBody(F.old_qualifier.raw)),oldC.complete_native_admission_body),
       "whole original complete native admission identity");
  expectedComponent.complete_native_admission_body=H.identity(nativeBody(F.new_qualifier.raw));
  expectedComponent.routes[expectedComponent.routes.length-1].finish=F.new_runtime.pin;
  need(equivalent(expectedComponent,newC) && JSON.stringify(expectedComponent,null,2)+"\n"===F.new_component.raw,
       "every complete current component field is preserved or dynamically rederived");
  need(same(derived.old.save_edits,derived.new.save_edits) &&
       equivalent(newC.terminal_receipt_edits,derived.new.save_edits),
       "complete original terminal receipt body and literal proof unchanged");
  const expectedFixture=clone(oldI);
  for(const [role,file] of [["qualifier","new_qualifier"],["runtime_candidate","new_runtime"],
                         ["package_verifier","new_verifier"],["stage_package","new_stage"]])
    expectedFixture.programs[role]=F[file].pin;
  expectedFixture.candidate=F.new_runtime.pin;
  expectedFixture.component=expectedFixture.runtime_loading_component=F.new_component.pin;
  expectedFixture.source_control_contract=derived.new.source_contract;
  expectedFixture.files=oldI.files.concat(["new_verifier","new_qualifier","new_runtime","new_stage","new_component"].map(k=>F[k].pin));
  need(equivalent(expectedFixture,newI) && JSON.stringify(expectedFixture,null,2)+"\n"===F.new_fixture.raw,
       "entire fixture derives only exact current pins, current loader proof and five appended files");
  need(oldI.files.length===619 && newI.files.length===624 && same(oldI.files,newI.files.slice(0,619)),
       "complete ordered619 original physical files retained as exact prefix");
  const registry=new Map();
  for(const pin of newI.files) {
    need(Object.keys(pin).length===4 && ["path","blob_sha","bytes","sha256"].every(k=>Object.hasOwn(pin,k)) &&
         !registry.has(pin.path),"unique exact complete registry pin "+pin.path);
    registry.set(pin.path,pin);
  }
  need([...registry].filter(([p])=>p.endsWith(".py")).length===246,"complete246 Python registry");
  let occurrences=0;
  function pins(value) {
    if(Array.isArray(value)){for(const x of value)pins(x);}
    else if(value&&typeof value==="object"){
      if(["path","blob_sha","bytes","sha256"].every(k=>Object.hasOwn(value,k))){
        occurrences++;need(equivalent(registry.get(value.path),value),"declared source occurrence closes over full registry "+value.path);
      }
      for(const x of Object.values(value))pins(x);
    }
  }
  pins(newI);need(occurrences===849,"all849 declared complete source pin occurrences");
  for(const [role,key] of [["source_controls","source_controls"],["scalar_controls","scalar_behavior_controls"],
                          ["terminal_provenance","owner_terminal_provenance"]])
    need(equivalent(newI.programs[key],F[role].pin) && equivalent(oldI.programs[key],F[role].pin),
         "whole original "+role+" program unchanged");
  need(equivalent(oldI.build_fixture,newI.build_fixture) &&
       equivalent(newI.build_fixture,F.build_fixture.pin) &&
       equivalent(oldI.common_build_fixture,newI.common_build_fixture),
       "complete original current common build and native source fixture unchanged");
  const fixed0=binding(F.old_qualifier.raw,"FIXED"),fixed1=binding(F.new_qualifier.raw,"FIXED");
  need(same(fixed0,fixed1)&&fixed1.probe.external_calls===31896,"whole original fixed native producer bindings already31896");
  function guard(raw){const a=raw.indexOf('    need(private["source"] == C.identity(joint)');
    const suffix='         "complete original Owner probe object/ELF/stack and separate new executable")\n';
    const b=raw.indexOf(suffix,a);need(a>=0&&b>a,"complete compound original guard");
    return raw.slice(a+4,b+suffix.length);}
  need(guard(F.old_qualifier.raw).replace("== 31895","== 31896")===guard(F.new_qualifier.raw) &&
       guard(F.new_qualifier.raw)===guard(F.core_qualifier.raw),
       "complete corrected public guard exactly equals unchanged current core predicate");
  need(F.producer.raw.includes("C.need(relocations == 31896 < 32768"),"original current producer requires31896 with strict original ELF limit");
  return {schema:"heptatorch.f64-public-probe-relocations.hosted-construction.v1",
    status:"PASS_COMPLETE_IMMUTABLE_SOURCE_DERIVATION_ONLY",
    predicate_count:checks.length,unique_predicate_labels:new Set(checks).size,checks,
    direct_routes:direct,complete_ancestor_routes:ancestorRoutes,
    source_contract:derived.new.source_contract,
    counts:{direct_routes:direct.length,direct_literal_groups:direct.reduce((n,r)=>n+r.ordered_literal_edits.length,0),
      ancestor_routes:ancestorRoutes.length,ancestor_literal_groups:ancestorRoutes.reduce((n,r)=>n+r.ordered_literal_edits.length,0),
      original_registry:619,current_registry:624,current_Python_registry:246,pin_occurrences:849,
      current_registry_declared_bytes:newI.files.reduce((n,p)=>n+p.bytes,0)},
    complete_semantic_change:{before:oldLiteral,after:newLiteral,occurrences:1,
      complete_old_admit:H.identity(q0.admit),complete_new_admit:H.identity(q1.admit),
      old_private_guard:H.identity(guard(F.old_qualifier.raw)),
      new_private_guard:H.identity(guard(F.new_qualifier.raw)),
      all_other_Owner_ELF_stack_image_predicates_byte_preserved:true},
    complete_preserved_definitions:{verifier:Object.entries(vf0).map(([name,raw])=>({name,...H.identity(raw)})),
      stage:Object.entries(st0).map(([name,raw])=>({name,...H.identity(raw)})),
      qualifier:Object.entries(q0).filter(([name])=>name!=="admit").map(([name,raw])=>({name,...H.identity(raw)}))},
    unchanged_common_build_fixture:F.build_fixture.pin,unchanged_common_producer:F.producer.pin,
    unchanged_core_qualifier:F.core_qualifier.pin,
    source_controls_reexecuted_by_hosted_JS:false,actual_CPython:false,actual_native:false,
    native_activation:false,numerical_qualification_claimed:false,full_PyTorch_qualification:false};
}