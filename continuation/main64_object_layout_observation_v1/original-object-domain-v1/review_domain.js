async function reviewOriginalObjectDomain(IO, H, PACK) {
  const checks = [], inputs = PACK.inputs, raw = new Map();
  const check = (condition, label) => {
    if (!condition) throw new Error(label);
    checks.push(label);
  };
  const normalize = value => Array.isArray(value) ? value.map(normalize) :
    value && typeof value === "object" ?
      Object.fromEntries(Object.keys(value).sort().map(key => [key, normalize(value[key])])) : value;
  const same = (a, b) => JSON.stringify(normalize(a)) === JSON.stringify(normalize(b));
  const id2 = pin => ({bytes: pin.bytes, sha256: pin.sha256});
  const id3 = pin => ({blob_sha: pin.blob_sha, bytes: pin.bytes, sha256: pin.sha256});
  const results = await Promise.allSettled(inputs.map(pin => IO.read(pin)));
  const whole = [];
  for (let index = 0; index < inputs.length; ++index) {
    const pin = inputs[index], result = results[index];
    check(result.status === "fulfilled", "whole read completed: " + pin.path);
    check(same(H.identity(result.value), id3(pin)), "all three whole identities: " + pin.path);
    check(!raw.has(pin.path), "one fixed path: " + pin.path);
    raw.set(pin.path, result.value);
    whole.push(pin);
  }
  const get = role => raw.get(PACK.roles[role].path);
  const value = role => JSON.parse(get(role));
  const C = value("original_contract"), QI = value("old_cold_input");
  const VI = value("base_Conv_input"), MI = value("observing_materializer_input");
  const PI = value("pure_input"), PD = value("pure_derivation"), PR = value("pure_READY");
  const BM = value("base_manifest"), PM = value("pure_manifest");
  const I = value("input"), D = value("derivation"), F = value("future_adapter");
  const program = get("program"), oldQ = get("old_cold_program");
  const defs = Function(get("parser") + ";return completePythonDefinitions;")();
  const functions = defs(program).filter(fn => fn.indent === 0);
  const oldFunctions = defs(oldQ).filter(fn => fn.indent === 0);
  const named = (list, name) => {
    const matches = list.filter(fn => fn.name === name);
    check(matches.length === 1, "one complete function: " + name);
    return matches[0].body;
  };
  check(same(functions.map(fn => fn.name), [
    "require", "identity", "decode", "id2", "pin3", "relative", "source_roster",
    "original_roster", "derive_domain", "regular_tree", "read_fixed",
    "admit_original_object_domain"]), "complete helper declaration population");
  check(same(I.program, PACK.roles.program), "input binds whole actual helper");
  check(same(I.original_contract, PACK.roles.original_contract), "input binds fixed original C");
  check(same(I.source_input, PACK.roles.pure_input) &&
        same(I.source_derivation, PACK.roles.pure_derivation) &&
        same(I.source_ready, PACK.roles.pure_READY), "input has the sealed pure authority trio");
  check(same(PI.source82, PD.source82_after) && same(I.source82, PI.source82),
        "all82 pure descriptors agree across input and derivation");
  check(same(PR.input, I.source_input) && same(PR.derivation, I.source_derivation) &&
        same(PR.program, PI.program) && same(PD.program, PI.program),
        "READY and two complete authority files name the same producer");
  check(same(PI.source_runtime, PD.after_runtime) && same(PR.after_runtime, PD.after_runtime) &&
        same(PI.source_runtime, I.source82["tools/current_runtime/source/runtime.hepta"]),
        "complete aggregate descriptor agrees in all fixed authorities");
  check(same(C.limits, I.original14_limits) && same(C.limits, QI.limits) &&
        same(C.limits, PI.original14_limits) && same(C.limits, PD.original14_limits) &&
        same(C.limits, PR.original14_limits) && Object.keys(C.limits).length === 14,
        "all14 limits are identical across original, Q and pure authorities");
  check(same(C.compiler, QI.compiler) && same(C.linker, QI.linker),
        "complete original compiler and linker identities remain exact");
  check(same(I.manifest_runtime, PM.runtime), "input binds the whole current manifest runtime record");
  const unitPrefix = "tools/current_runtime/source/units/";
  const originalPaths = Object.keys(C.after_source70).filter(path => path.startsWith(unitPrefix)).sort();
  const originalNonunits = Object.keys(C.after_source70).filter(path => !path.startsWith(unitPrefix)).sort();
  const originalNames = originalPaths.map(path => path.slice(unitPrefix.length, -6));
  check(Object.keys(C.after_source70).length === 70 && originalPaths.length === 52 &&
        originalNonunits.length === 18, "complete original70 is52 units plus18 other paths");
  check(same(Object.keys(C.products).sort(),
        originalNames.map(name => name + ".o").concat(
          ["heptatorch", "link.request.bin", "manifest.json", "runtime.hepta"]).sort()),
        "original56 products are exactly52 corresponding objects and four complete products");
  check(same(C.build_counts, {complete_core_bodies_matched:4211, functions:4211, units_planned:52}),
        "complete original4211/52 scope stays distinct");
  for (const [kind, table] of [["source70", C.after_source70], ["products56", C.products]]) {
    for (const [path, pin] of Object.entries(table)) {
      check(same(Object.keys(pin).sort(), ["bytes", "sha256"]) &&
            Number.isSafeInteger(pin.bytes) && pin.bytes >= 0 && /^[0-9a-f]{64}$/.test(pin.sha256),
            "complete original identity: " + kind + "/" + path);
    }
  }
  function derive(source82, manifest, label) {
    const paths = Object.keys(source82), units = manifest.units;
    check(paths.length === 82 && units.length === 64, label + " complete82/64 populations");
    check(same(paths.filter(path => !path.startsWith(unitPrefix)).sort(), originalNonunits),
          label + " complete non-unit18 path set");
    const sourceUnits = paths.filter(path => path.startsWith(unitPrefix)).sort();
    check(same(sourceUnits, units.map(unit => "tools/current_runtime/source/" + unit.path).sort()),
          label + " manifest and entire64-source unit set agree");
    check(same(Object.keys(manifest).sort(), ["name", "runtime", "schema", "units"]) &&
          manifest.schema === "heptatorch.complete-runtime-source.v1",
          label + " exact complete source-manifest schema");
    check(manifest.runtime.sha256 === source82["tools/current_runtime/source/runtime.hepta"].sha256,
          label + " whole aggregate descriptor and manifest agree");
    check(new Set(units.map(unit => unit.name)).size === 64, label + " unique64 unit names");
    for (const path of paths) {
      const pin = source82[path];
      check(same(Object.keys(pin).sort(), ["blob_sha", "bytes", "sha256"]) &&
            Number.isSafeInteger(pin.bytes) && pin.bytes > 0 &&
            /^[0-9a-f]{40}$/.test(pin.blob_sha) && /^[0-9a-f]{64}$/.test(pin.sha256),
            label + " full three-identity SOURCE entry: " + path);
    }
    const byName = new Map(units.map(unit => [unit.name, unit]));
    const originalSame = new Set(), originalChanged = new Set();
    for (const path of originalPaths) {
      const name = path.slice(unitPrefix.length, -6), unit = byName.get(name);
      check(!!unit && unit.path === "units/" + name + ".hepta" &&
            "tools/current_runtime/source/" + unit.path === path,
            label + " original unit and gate cannot disappear: " + name);
      const old = C.after_source70[path], current = source82[path];
      check(!!C.products[name + ".o"], label + " full original object expectation: " + name);
      const equal = current.bytes === old.bytes && current.sha256 === old.sha256;
      (equal ? originalSame : originalChanged).add(name);
    }
    const sameRows = [], changedRows = [], newRows = [];
    for (const unit of units) {
      const path = "tools/current_runtime/source/" + unit.path, source = source82[path];
      check(unit.path === "units/" + unit.name + ".hepta" && unit.sha256 === source.sha256 &&
            same(Object.keys(unit).sort(), ["name", "path", "sha256"]),
            label + " full ordered manifest record: " + unit.name);
      const row = {name: unit.name, path, source};
      if (originalSame.has(unit.name) || originalChanged.has(unit.name)) {
        row.original_source = C.after_source70[path];
        row.original_object = C.products[unit.name + ".o"];
        (originalSame.has(unit.name) ? sameRows : changedRows).push(row);
      } else newRows.push(row);
    }
    check(sameRows.length + changedRows.length === 52 &&
          sameRows.length + changedRows.length + newRows.length === 64,
          label + " original52 and complete64 domains are exhaustive");
    check(originalSame.size === sameRows.length && originalChanged.size === changedRows.length,
          label + " independent original-enumeration and manifest-enumeration agree");
    return {counts: {
      original52: originalPaths.length, candidate64: units.length,
      unchanged: sameRows.length, changed_original: changedRows.length,
      added: newRows.length, without_original_equality: changedRows.length + newRows.length},
      same:sameRows, changed:changedRows, added:newRows, units:units.map(unit => unit.name)};
  }
  const base = derive(VI.source82, BM, "baseConv");
  const pure = derive(I.source82, PM, "pure");
  const observed = derive(MI.source82_after, BM, "observing-baseConv");
  check(same(base, observed), "observing builder delta changes no unit or original-object domain");
  const builderChanges = Object.keys(VI.source82).filter(path => !same(VI.source82[path], MI.source82_after[path]));
  check(same(builderChanges, ["tools/current_runtime/build.py"]), "observing source82 changes only the builder");
  const baseExpectations = Object.fromEntries(base.same.map(row => [
    row.name, {source_path:row.path, source:row.source, object:row.original_object}]));
  check(same(baseExpectations, QI.unchanged_original_objects),
        "all and only the existing Q25 original object gates are reproduced");
  check(base.counts.unchanged === 25 && base.counts.changed_original === 27 &&
        base.counts.added === 12 && base.counts.without_original_equality === 39,
        "fixed legacy Conv descriptor population is25/27/12/39");
  check(pure.counts.unchanged === 24 && pure.counts.changed_original === 28 &&
        pure.counts.added === 12 && pure.counts.without_original_equality === 40,
        "fixed sealed pure descriptor population is24/28/12/40");
  const removed = base.same.filter(a => !pure.same.some(b => b.name === a.name)).map(a => a.name);
  const added = pure.same.filter(a => !base.same.some(b => b.name === a.name)).map(a => a.name);
  check(same(removed, ["scan3920v1_20"]) && added.length === 0 &&
        pure.same.some(row => row.name === "scan3920v1_11"),
        "only unit20 leaves original equality in pure; unit11 remains exact");
  check(same(D.base_Conv.domain, base) && same(D.sealed_pure.domain, pure),
        "complete derived64-row domains match the sealed derivation");
  check(same(D.base_Conv.source82, VI.source82) && same(D.sealed_pure.source82, I.source82),
        "both entire82-source maps match the sealed derivation");
  check(same(D.original52_sources, Object.fromEntries(originalPaths.map(path => [path,C.after_source70[path]]))) &&
        same(D.original52_objects, Object.fromEntries(originalNames.map(name => [name+".o",C.products[name+".o"]]))),
        "derivation retains every original52 source and object identity");
  check(same(D.program, I.program) && same(D.input, PACK.roles.input) &&
        same(D.original_contract, I.original_contract), "derivation bindings are complete");
  check(same(D.exact_domain_delta, {removed_from_original_object_equality:removed,
        added_to_original_object_equality:added,unit11_still_original:true}),
        "entire original-object membership delta is explicit");
  const admission = named(functions, "admit_original_object_domain");
  const deriveBody = named(functions, "derive_domain");
  const sourceBody = named(functions, "source_roster");
  const originalBody = named(functions, "original_roster");
  const fixedBody = named(functions, "read_fixed");
  check(admission.startsWith(
    "def admit_original_object_domain(custody, repository, candidate, input_path, input_sha256):"),
    "actual callable has five positional arguments");
  for (const literal of [
    'raw = custody.read(path, pin3(pin))',
    'require(identity(raw) == pin3(pin)',
  ]) check(fixedBody.includes(literal), "fixed custody reads retain whole three identities: "+literal);
  for (const literal of [
    'for relative_path, expected in sorted(spec["source82"].items()):',
    'raw = custody.read(candidate / relative_path, pin3(expected))',
    'require(actual == expected,',
    'manifest = decode(manifest_raw)',
    'domain = derive_domain(contract, observed, manifest)',
    'custody.stable()',
    'authority["source_input"]["source82"] == spec["source82"]',
    'authority["source_derivation"]["source82_after"] == spec["source82"]',
    'authority["source_ready"]["input"] == spec["source_input"]',
    'authority["source_ready"]["derivation"] == spec["source_derivation"]',
    'Path(__file__).resolve() == repository / spec["program"]["path"]',
    '"original_parent_SOURCE_read_still_required": True',
    '"admission_must_be_saved_before_first_cold": True',
    '"cold_processes_required_per_build": 65',
    '"whole_products_required_per_build": 68',
    '"two_independent_cold_builds_required": True',
    '"qualification_transferred": False'
  ]) check(admission.includes(literal), "complete physical admission code retains: "+literal);
  check(admission.indexOf('contract_raw = read_fixed') < admission.indexOf(
        'for relative_path, expected in sorted(spec["source82"].items()):') &&
        admission.indexOf('domain = derive_domain') > admission.indexOf(
        'require(manifest_raw is not None and observed == spec["source82"],'),
        "original C is read first and domain derivation follows all82 whole physical reads");
  check((admission.match(/regular_tree\(candidate\)/g)||[]).length === 2,
        "whole source tree inventory is checked before and after reading");
  for (const literal of [
    'require(set(original) <= names,',
    'if id2(current) == prior["source"]:',
    '"object": prior["object"]',
    'changed_units = [row["name"] for row in rows if row["name"] not in unchanged]',
    '"unchanged_original_objects": len(unchanged)',
    '"changed_original_units": len(changed)',
    '"new_units": len(added)',
    '"without_original_object_equality": len(changed_units)'
  ]) check(deriveBody.includes(literal), "dynamic exhaustive object-domain rule: "+literal);
  check(!/\b(?:25|24|39)\b/.test(deriveBody) && !deriveBody.includes("== 40"),
        "future admission does not hardcode current or legacy unchanged counts");
  check(originalBody.includes('len(units) == 52') &&
        originalBody.includes('{name + ".o" for name in units}') &&
        sourceBody.includes('paths == {path for path in source82 if path.startswith(UNIT_PREFIX)}'),
        "original52-to-object bijection and current64 manifest membership are explicit");
  const qVerify = named(oldFunctions,"verify_cold"), qCompare = named(oldFunctions,"compare_builds");
  for (const literal of [
    'len(B["processes"]) == 65', 'len(products) == 68', 'len(B["limits"]) == 14',
    'C["compiler"]["sha256"]', 'C["linker"]["sha256"]',
    'if name not in changed_units:', 'original = C["products"][name + ".o"]',
    'A.identity(image)["bytes"] == original["bytes"]',
    'A.identity(image)["sha256"] == original["sha256"]',
    'not p.get("timed_out")', 'p["stdout_EOF"] is True', 'p["stderr_EOF"] is True',
    'relocations == source_report["external_call_sites"]'
  ]) check(qVerify.includes(literal), "original cold verifier boundary remains preserved: "+literal);
  check(qCompare.includes('for name in left["products"]:') &&
        qCompare.includes('custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b)'),
        "future gate retains all68 whole-product equality across the two cold builds");
  check(F.old_program_changed_in_this_component === false &&
        same(F.fixed_original_cold_program, PACK.roles.old_cold_program) &&
        same(F.fixed_original_cold_input, PACK.roles.old_cold_input) &&
        same(F.exact_fixed_tools,{compiler:C.compiler,linker:C.linker}) &&
        same(F.original14_limits,C.limits), "future adaptation contract keeps exact old Q and all tools/limits");
  check(F.domain_substitutions.length === 5 &&
        F.scopes.processes_per_cold === 65 && F.scopes.products_per_cold === 68 &&
        F.scopes.cold_groups === 2, "all five affected domain sites and unchanged65/68/two-cold contract are named");
  check(D.boundary.final_BN_or_seven_function_count === null &&
        D.boundary.current_physical_source82_read === false &&
        D.boundary.current_object_files_read === 0 && D.boundary.Python_executed === false,
        "descriptor review does not invent finalBN/seven counts or actual reads/execution");
  return {
    schema:"heptatorch.original-object-domain.static-review.v1",
    status:"PASS_COMPLETE_FIXED_DESCRIPTOR_DOMAIN_AND_HELPER_SOURCE_REVIEW",
    program:PACK.roles.program,input:PACK.roles.input,derivation:PACK.roles.derivation,
    checks:checks.length,whole_paths:whole.length,
    whole_bytes:whole.reduce((total,pin)=>total+pin.bytes,0),
    complete_whole_inputs:whole,predicates:checks,
    base_Conv_domain:base,pure_descriptor_domain:pure,
    exact_domain_delta:{removed_from_original_object_equality:removed,
      added_to_original_object_equality:added,unit11_still_original:true},
    complete_helper_functions:functions.map(fn=>({name:fn.name,...H.identity(fn.body)})),
    complete_unchanged_old_Q_functions:oldFunctions.map(fn=>({name:fn.name,...H.identity(fn.body)})),
    helper_API:"admit_original_object_domain(custody, repository, candidate, input_path, input_sha256)",
    future_adapter_contract:PACK.roles.future_adapter,
    original14_limits:C.limits,original_tools:{compiler:C.compiler,linker:C.linker},
    author_scope:{
      complete_descriptor_recalculation:true,complete_small_manifest_bodies_read:2,
      candidate_unit_source_bodies_read:0,candidate_aggregate_bodies_read:0,
      candidate_physical_source82_read:false,original_object_bodies_read:0,
      Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,
      final_BN_or_seven_function_count:null,new_object_sizes_inferred:false,
      native_image_size_inferred:false,old_Q_modified:false,qualification_transferred:false}
  };
}
return reviewOriginalObjectDomain;