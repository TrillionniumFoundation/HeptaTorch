async function reviewComparisonSuccessor(H, IO, I) {
  const checks = [], bodies = {};
  function need(value, detail) { if (!value) throw new Error(detail); checks.push({check: detail, result: "PASS"}); }
  const pins = I.whole_sources;
  const assembled = {};
  for (const entry of I.large_fixed_anchors) {
    const manifestRaw = await IO.read(entry.manifest), manifest = JSON.parse(manifestRaw);
    const wanted = entry.original;
    need(JSON.stringify(manifest.original) === JSON.stringify(wanted)
         && JSON.stringify(manifest.parts) === JSON.stringify(entry.parts)
         && manifest.parts_count === 6 && manifest.total_bytes === wanted.bytes,
         "complete original fixed wheel physical-parts manifest");
    const results = await Promise.allSettled(entry.parts.map(row => IO.read(row.pin)));
    const fragments = [];
    let at = 0;
    for (let i = 0; i < entry.parts.length; i++) {
      if (results[i].status !== "fulfilled") throw results[i].reason;
      const row = entry.parts[i], raw = results[i].value, actual = H.identity(raw);
      need(row.offset_bytes === at && actual.bytes === row.pin.bytes
           && actual.blob_sha === row.pin.blob_sha && actual.sha256 === row.pin.sha256,
           "entire ordered original wheel part " + (i + 1));
      fragments.push(raw); at += actual.bytes;
    }
    const raw = fragments.join(""), actual = H.identity(raw);
    need(at === wanted.bytes && actual.bytes === wanted.bytes
         && actual.blob_sha === wanted.blob_sha && actual.sha256 === wanted.sha256,
         "entire original wheel anchor reassembled unchanged");
    assembled[wanted.path] = raw;
  }
  need(Array.isArray(pins) && new Set(pins.map(p => p.path)).size === pins.length, "unique complete source paths");
  for (let start = 0; start < pins.length; start += 6) {
    const batch = pins.slice(start, start + 6);
    const results = await Promise.allSettled(batch.map(p => assembled[p.path] === undefined ? IO.read(p) : Promise.resolve(assembled[p.path])));
    for (let j = 0; j < batch.length; j++) {
      if (results[j].status !== "fulfilled") throw results[j].reason;
      const p = batch[j], raw = results[j].value, actual = H.identity(raw);
      for (const key of ["blob_sha", "bytes", "sha256"]) need(actual[key] === p[key], p.path + " complete " + key);
      bodies[p.path] = raw;
    }
  }
  const raw = name => bodies[I.roles[name].path];
  const value = name => JSON.parse(raw(name));
  const derive = value("derivation"), native = value("native_input"), ref = value("reference_input");
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const id = p => ({blob_sha: p.blob_sha, bytes: p.bytes, sha256: p.sha256});
  need(derive.schema === "heptatorch.i64-comparison-client.complete-native-function-derivation.v1", "complete derivation schema");
  need(derive.routes.length === 2, "both full original implementation ancestries");
  for (const route of derive.routes) {
    let current = bodies[route.before.path];
    need(same(H.identity(current), id(route.before)), route.role + " complete original bytes");
    for (const edit of route.complete_edits) {
      need(edit.offset_bytes === 0 && edit.count === 1 && edit.before === current && typeof edit.after === "string",
           route.role + " exact full original replacement");
      current = edit.after;
    }
    need(current === bodies[route.after.path] && same(H.identity(current), id(route.after)), route.role + " full forward identity");
    for (const edit of [...route.complete_edits].reverse()) {
      need(current === edit.after, route.role + " entire inverse source present");
      current = edit.before;
    }
    need(current === bodies[route.before.path], route.role + " whole inverse restores original");
    for (const row of route.function_boundaries) {
      for (const endpoint of ["before", "after"]) {
        const body = row[endpoint], whole = bodies[route[endpoint].path];
        need(Number.isSafeInteger(body.offset_bytes) && body.offset_bytes >= 0
             && whole.slice(body.offset_bytes, body.offset_bytes + body.body.length) === body.body
             && same(H.identity(body.body), body.identity), route.role + " " + row.original_name + " " + endpoint + " whole function");
      }
      need(row.complete_body_unchanged === (row.before.body === row.after.body),
           route.role + " " + row.original_name + " exact preservation classification");
    }
    for (const row of route.added_complete_functions) {
      need(bodies[route.after.path].slice(row.offset_bytes, row.offset_bytes + row.body.length) === row.body
           && same(H.identity(row.body), row.identity), route.role + " new " + row.name + " complete body");
    }
  }
  const R = raw("reference"), N = raw("native"), C = raw("cases");
  need(same(ref.programs.reference, I.roles.reference) && same(ref.cases, I.roles.cases), "reference own program and complete cases pins");
  need(same(native.programs.native_worker, I.roles.native) && same(native.programs.reference, I.roles.reference)
       && same(native.programs.cases, I.roles.cases) && same(native.reference_input, I.roles.reference_input),
       "native/reference/cases complete fixed current binding");
  const parent = raw("original_reference");
  const encoded = parent.match(/^FIXED = json\.loads\((.+)\)$/m);
  need(!!encoded, "complete original reference JSON literal");
  const fixed = JSON.parse(JSON.parse(encoded[1]));
  need(same(ref.dependencies, fixed), "all original private boundary dependencies retained exactly");
  need(ref.source_semantics_commit === "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
       && ref.actual_oracle_build_commit === "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
       && ref.target_source_version_equivalence_independently_reproved === false,
       "target source and observed official wheel commit remain distinct");
  need(ref.selection.selected_case_count === 84 && ref.selection.actual_reference_attempts === 504
       && ref.selection.complete_reference_children === 1 && ref.selection.child_deadline_seconds === 600,
       "single private600 comparison84/504 contract");
  for (const token of ['R.construct(A, torch, row)', 'R.snapshot(A, torch, left)', 'R.check_input(A, before_left, row["left"])',
                       'actual = getattr(torch, name)(left, right)', 'default=snapshot_bool(A, C, torch, actual)',
                       'C.check_result(A, row, item, action)', 'private.begin(env, output, Path(__file__).absolute())',
                       'private.finish(state)', 'P.read(env, child_output, process, returned, argv, 600)',
                       'private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)',
                       'modules["supervisor"].execute(argv, process, 600, cwd=root, mirror_stderr=False)',
                       'len(facts) == 1008', 'actual_Torch_reference=False', 'else None if any(value is None for value in observed) else False)']) {
    need(R.includes(token), "actual reference interface " + token);
  }
  for (const token of ['left=copy.deepcopy(original["left"]), right=copy.deepcopy(original["right"])',
                       'origin=dict(family=family, original=copy.deepcopy(original))',
                       'old_comparison[-7:] == thresholds', 'len(result) == 84',
                       'sum(len(row["actions"]) for row in result) == 504',
                       'return None', 'dtype', 'Bool_empty_layout', 'a == b if action == 1 else a != b if action == 2',
                       'a <= b if action == 4 else a > b if action == 5 else a >= b']) {
    need(C.includes(token), "complete unchanged cases/exact signed comparison " + token);
  }
  const retainedNeed = ['and node[40] == meta.incarnation and node[72] == dtype',
                        'len(plan) == 1512', 'name="bitwise_and", opcode=158, method="method"',
                        'self.session.from_bytes(struct.pack("<q", 7), [], dtype=self.package.int64)',
                        'and all(owner_before[key] == owner_after[key] for key in ("pointer", "length", "live"))',
                        'and all(record["owner_before"][key] == record["owner_after"][key]',
                        'all(row["status"] == 2 for row in errors)',
                        'decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""',
                        'report["whole_actual_client_admission"]',
                        'dict(legacy_binary=396, tensor_pairs=95, scalar=302, unary=361, comparison=469)',
                        'source["complete_after14"]', 'A.same(exercise, reports["comparison"])',
                        'all1512_public_comparisons_replayed=True', 'actual_population=counts',
                        'old_raw2566_qualification_granted=False'];
  for (const token of retainedNeed) need(N.includes(token), "complete current native/readback boundary " + token);
  need(N.includes('def run_comparison_native(A, custody, repository, binary, expected_binary_pin,\n                          client14, client_admission, reference_file, output):'),
       "exact nine-argument native API");
  need(N.includes('def read_comparison_report(A, custody, repository, output, expected_binary_pin,\n                           client14, client_admission, reference_file):'),
       "exact eight-argument stopped API");
  need(N.includes('def source_controls(A, reader):') && N.includes('reader.parse_application_request is parse_application_request')
       && N.includes('total=21, positive=8, negative=13') && N.includes('[(153, 1, action, handle, other)]'),
       "actual original encoder SOURCE21 same-module interface");
  need(native.file_count === native.files.length && native.python_files === native.files.filter(p=>p.path.endsWith(".py")).length
       && native.full_file_bytes === native.files.reduce((n,p)=>n+p.bytes,0), "complete runtime counts derive from exact files");
  need(new Set(native.files.map(p=>p.path)).size === native.files.length, "no runtime duplicate path");
  for (const pin of native.files) need(same(H.identity(bodies[pin.path]), id(pin)), "current runtime body " + pin.path);
  const declarations = [[R, ["bootstrap","case_plan","snapshot_bool","observe_case","child","run_one","verify_observation_files","family_report","complete_tree","source_controls","run","read_complete_reference","main"]],
                        [N, ["metadata_contract","input_metadata","bind_reference","client_source_admission","load_inputs","selected_routes","complete_plan","population","input_witness","parse_envelopes","parse_application_request","verify_transport","source_facts","run_comparison_native","artifact_manifest","input_from_owner","read_comparison_report","source_controls"]]];
  for (const [body, names] of declarations) {
    const actual = [...body.matchAll(/^def (\w+)\(/gm)].map(x=>x[1]);
    need(same(actual, names) && new Set(actual).size === actual.length, "complete ordered top-level declaration roster");
  }
  need(I.actual_CPython_execution_claimed === false && I.actual_Torch_execution_claimed === false
       && I.actual_HIA_execution_claimed === false, "hosted review cannot grant runtime qualification");
  return {schema:"heptatorch.i64-comparison-client.hosted-interface-review.v1",
          status:"PASS_COMPLETE_SOURCE_INTERFACE_REVIEW_ONLY",
          complete_whole_sources:pins, complete_whole_count:pins.length,
          complete_whole_bytes:pins.reduce((n,p)=>n+p.bytes,0),
          checks, check_count:checks.length, fixed_runtime_files:native.file_count,
          actual_CPython_executed:false, actual_Torch_executed:false, actual_HIA_executed:false,
          target_source_version_equivalence_proved:false, old_raw2566_qualification_granted:false,
          native_numeric_qualification:false, full_PyTorch_qualification:false};
}
