function verifyLegacyTriggerPatch(input, patch, U) {
  const need = (ok, message) => { if (!ok) throw new Error(message); };
  const pinEq = (text, pin) => {
    const p = U.pin(text);
    need(p.bytes === pin.bytes && p.sha256 === pin.sha256
      && p.git_blob_sha1 === pin.git_blob_sha1, "whole input pin");
    return p;
  };
  const records = new Map();
  for (const record of input.records) {
    const s = record.original_sdk.structuredContent;
    need(s && s.encoding === "utf-8" && typeof s.content === "string", "full UTF-8 Git file");
    pinEq(s.content, record.pin);
    need(s.sha === record.pin.git_blob_sha1 && record.request.ref === input.ref,
      "original Git reply and fixed head");
    need(!records.has(record.path), "unique input path");
    records.set(record.path, s.content);
  }
  need(input.ref === "9b628ffb9c41ae378ee9f02dfd72a2310edc16c6"
    && records.size === 188, "exact reviewed input set");
  const json = path => JSON.parse(records.get(path));
  const exclusions = [
    "tools/current_runtime/typed_autograd217_version_layout_v1/**",
    "tools/current_runtime/transpose_copy168_bool2044_v1/**",
    "tests/transpose_copy168_bool2044_v1/**",
    "tools/current_runtime/typed_view_chain218_v1/**",
    "tests/successor2044_inherited_v1/**",
    "tests/successor2044_original35_v1/**",
    "tests/successor2044_cat4_v1/**",
    "tests/successor2044_owned_sgd_reference_v1/**"
  ];
  need(JSON.stringify(exclusions) === JSON.stringify(patch.exclusions), "only eight precise excluded trees");
  const roots = exclusions.map(p => p.slice(0, -2));
  const excluded = path => roots.some(root => path.startsWith(root));
  const pipeline = json("tools/current_runtime/rankn_source_pipeline_v1/manifest.json").repository_inputs;
  need(Object.keys(pipeline).length === 507, "full original 507-input pipeline");
  for (const [path, pin] of Object.entries(pipeline)) {
    need(!excluded(path), "no excluded path in original pipeline");
    if (path.endsWith(".py")) {
      need(records.has(path), "all original pipeline Python bodies fetched");
      const actual = U.pin(records.get(path));
      need(actual.sha256 === pin.sha256 && actual.bytes === pin.bytes, "pipeline whole Python");
    }
  }
  const pipelinePython = Object.keys(pipeline).filter(p => p.endsWith(".py"));
  need(pipelinePython.length === 49, "all49 pipeline Python sources");
  const legacy = json("tools/current_runtime/canonical972_extensions/source-contract.json");
  const oldPrefix = "/home/qq/heptatorch-cbbf7222-20261208/development/";
  const legacyPaths = Object.keys(legacy.inherited_input_inventory).map(path => {
    need(path.startsWith(oldPrefix), "original absolute source prefix");
    return path.slice(oldPrefix.length);
  });
  need(legacyPaths.length === 419, "complete inherited419 inventory");
  const legacyProjects = legacyPaths.filter(p => p.endsWith("/project.py"));
  need(legacyProjects.length === 45, "all45 inherited source projectors");
  for (const path of legacyProjects) {
    need(records.has(path), "full inherited projector body");
    need(U.pin(records.get(path)).sha256 === legacy.inherited_input_inventory[oldPrefix + path],
      "original fixed projector SHA");
  }
  const explicitPaths = new Set([...Object.keys(pipeline), ...legacyPaths,
    ...Object.keys(legacy.additional_inputs),
    ...Object.keys(json("tools/current_runtime/canonical1009_activations/source-contract.json").repository_inputs),
    ...Object.keys(json("tools/current_runtime/successor_admission/frozen-inputs.json")),
    ...records.keys()]);
  for (const p of explicitPaths) need(!excluded(p), "excluded subtree absent from full reviewed source input union");
  const pathBlocks = text => {
    const lines = text.slice(0, text.indexOf("  workflow_dispatch:")).split("\n");
    const result = []; let event = null;
    for (let i = 0; i < lines.length; i++) {
      const m = /^  (push|pull_request):$/.exec(lines[i]);
      if (m) event = m[1];
      if (lines[i] !== "    paths:") continue;
      const values = [];
      while (++i < lines.length && lines[i].startsWith("      - ")) {
        let s = lines[i].slice(8);
        if ((s.startsWith("'") && s.endsWith("'")) || (s.startsWith('"') && s.endsWith('"'))) s = s.slice(1, -1);
        values.push(s);
      }
      --i; result.push({event, values});
    }
    return result;
  };
  const glob = pattern => {
    let out = "^";
    for (let i = 0; i < pattern.length; i++) {
      const c = pattern[i];
      if (c === "*") {
        if (pattern[i + 1] === "*") {
          i++;
          if (pattern[i + 1] === "/") { i++; out += "(?:.*/)?"; }
          else out += ".*";
        } else out += "[^/]*";
      } else out += /[\\^$+?.()|{}[\]]/.test(c) ? "\\" + c : c;
    }
    return new RegExp(out + "$");
  };
  const matches = (patterns, path) => {
    let result = false;
    for (const p of patterns) {
      const negative = p.startsWith("!"), body = negative ? p.slice(1) : p;
      if (glob(body).test(path)) result = !negative;
    }
    return result;
  };
  const routes = [], changed = [];
  need(patch.changes.length === 3, "only three workflows changed");
  for (const row of patch.changes) {
    need(records.get(row.path) === row.before.text && row.mode === "100644", "exact original workflow");
    pinEq(row.before.text, row.before); pinEq(row.after.text, row.after);
    let forward = row.before.text;
    for (const c of row.changes) {
      need(c.before.length && forward.split(c.before).length - 1 === c.count, "whole forward site count");
      forward = forward.split(c.before).join(c.after);
    }
    need(forward === row.after.text, "complete forward body");
    let inverse = row.after.text;
    for (const c of row.changes.slice().reverse()) {
      need(c.after.length && inverse.split(c.after).length - 1 === c.count, "whole inverse site count");
      inverse = inverse.split(c.after).join(c.before);
    }
    need(inverse === row.before.text, "complete inverse body");
    const marker = "  workflow_dispatch:";
    need(row.before.text.indexOf(marker) >= 0
      && row.before.text.slice(row.before.text.indexOf(marker)) === row.after.text.slice(row.after.text.indexOf(marker)),
      "manual trigger and every permission/job/step/condition/resource/archive byte unchanged");
    const before = pathBlocks(row.before.text), after = pathBlocks(row.after.text);
    const expectedBlocks = row.path.endsWith("/native-extensions.yml") ? 2 : 1;
    need(before.length === expectedBlocks && after.length === expectedBlocks, "all original trigger events");
    for (let i = 0; i < before.length; i++) {
      need(before[i].event === after[i].event
        && JSON.stringify(after[i].values) === JSON.stringify([...before[i].values, ...exclusions.map(p => "!" + p)]),
        "only appended precise negatives; all positive/negative priority retained");
      need(matches(after[i].values, row.path), "self-trigger retained");
      for (const p of explicitPaths) {
        need(matches(before[i].values, p) === matches(after[i].values, p),
          "every reviewed old dependency has identical routing");
      }
      for (const root of roots) {
        for (const suffix of ["aggregate.hepta", "nested/member.py", "boundary12/replay.py", "README.md"]) {
          need(!matches(after[i].values, root + suffix), "only independent subtree excluded");
        }
      }
      if (row.path.endsWith("/native-extensions.yml")) {
        need(matches(after[i].values, "tools/current_runtime/native_integration/evidence/qualify/qualification.json"),
          "positive old qualification exception retained");
        need(matches(after[i].values, ".github/workflows/native-recovery.yml"), "old recovery workflow dependency");
      }
      routes.push({path:row.path,event:after[i].event,old_patterns:before[i].values.length,
        new_patterns:after[i].values.length,old_dependency_paths_rechecked:explicitPaths.size,
        self_trigger:true,eight_independent_subtrees_excluded:true});
    }
    const selections = [...row.before.text.matchAll(/--include workspace\/([^\s\\]+)/g)].map(m => m[1]);
    for (const p of selections) for (const root of roots) {
      const bare = root.slice(0,-1);
      need(p !== bare && !p.startsWith(root) && !bare.startsWith(p + "/"),
        "no excluded tree included by an old archive selection");
    }
    changed.push({path:row.path,before:U.pin(row.before.text),after:U.pin(row.after.text),
      whole_inverse:true,all_execution_bytes_unchanged:true,archive_selections_checked:selections.length});
  }
  const coldPath = ".github/workflows/caller2044-version-layout-cold.yml";
  need(patch.retained_cold.path === coldPath && patch.retained_cold.text === records.get(coldPath),
    "cold workflow intentionally unchanged");
  pinEq(patch.retained_cold.text, patch.retained_cold.pin);
  const wholeSelection = "--include workspace/tools/current_runtime/typed_autograd217_version_layout_v1";
  need(patch.retained_cold.text.includes(wholeSelection)
    && patch.retained_cold.text.includes("      - tools/current_runtime/typed_autograd217_version_layout_v1/**\n")
    && records.get("tools/archive_evidence.py").includes("with os.scandir(source) as entries:"),
    "real recursive archive read prevents a non-consumption proof");
  return {schema:"heptatorch.legacy-workflow-trigger.static-result.v1",
    status:"PASS_EIGHT_MINIMAL_PATH_EXCLUSIONS_COLD_RETAINED",
    original_head:input.ref,full_git_input_records:records.size,full_pipeline_inputs:507,
    full_pipeline_python:49,inherited_inventory:419,inherited_projectors:45,
    dependency_union_paths:explicitPaths.size,changed_workflows:changed,routes,
    unchanged_cold:{path:coldPath,pin:patch.retained_cold.pin,
      reason:"Its always archive recursively reads the entire version_layout directory, including boundary12."},
    manual_trigger_and_execution_bytes_unchanged:true,old_positive_and_negative_routes_retained:true,
    workflow_publication_or_dispatch_performed:false,H_or_product_execution_performed:false,
    yaml_or_python_execution_performed:false,
    scope:"Complete source-byte and route checks in V8. No claim of a new GitHub Actions or numerical result."};
}
return verifyLegacyTriggerPatch;
