async function reviewEmptyPageBackwardWorkflow(IO, H, D) {
  let checks = 0;
  const assertions = [];
  const bodies = new Map(), facts = new Map(), physical = new Map();
  function need(ok, label) { checks++; if (!ok) throw new Error(label); assertions.push(label); }
  function canonical(x) { return Array.isArray(x) ? x.map(canonical) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, canonical(x[k])])) : x; }
  function same(a, b) { return JSON.stringify(canonical(a)) === JSON.stringify(canonical(b)); }
  function ident(pin) { return Object.fromEntries(["blob_sha", "bytes", "sha256"].map(k => [k, pin[k]])); }
  function key(pin) { return pin.path + "\0" + pin.blob_sha; }
  async function readPhysical(pin) {
    const k = key(pin);
    if (bodies.has(k)) return bodies.get(k);
    need(typeof pin.path === "string" && Number.isSafeInteger(pin.bytes) && pin.bytes >= 0
      && /^[0-9a-f]{40}$/.test(pin.blob_sha) && /^[0-9a-f]{64}$/.test(pin.sha256), "typed complete immutable input: " + pin.path);
    const raw = await IO.read(pin);
    need(same(H.identity(raw), ident(pin)), "all three whole identities: " + pin.path);
    bodies.set(k, raw); facts.set(k, { ...pin, complete_whole_body: true });
    physical.set(k, pin);
    return raw;
  }
  const ixRaw = await readPhysical(D.wheel_original_complete_reassembly.index);
  const ix = JSON.parse(ixRaw);
  need(ix.schema === "heptatorch.complete-utf8-original-input-parts.v1"
    && same(ix.parts, D.wheel_original_complete_reassembly.parts)
    && same(ix.identity, D.wheel_original_complete_reassembly.identity)
    && ix.original_path === D.wheel_original_complete_reassembly.original_path, "complete original wheel physical index contract");
  let offset = 0; const pieces = [];
  for (let n = 0; n < ix.parts.length; n++) {
    const p = ix.parts[n], raw = await readPhysical(p.pin);
    need(p.ordinal === n && p.byte_offset === offset, "ordered contiguous original wheel part " + n);
    offset += p.pin.bytes; pieces.push(raw);
  }
  const wheel = pieces.join("");
  need(same(H.identity(wheel), ix.identity) && offset === ix.identity.bytes, "entire original wheel anchor reconstructed without external acquisition");
  const wheelPin = { path: ix.original_path, ...ix.identity };
  bodies.set(key(wheelPin), wheel);
  facts.set(key(wheelPin), { ...wheelPin, complete_whole_body: true, physical_parts_reassembled: true, physical_part_count: ix.parts.length });
  async function read(pin) {
    if (bodies.has(key(pin))) { need(same(H.identity(bodies.get(key(pin))), ident(pin)), "whole cached immutable identity: " + pin.path); return bodies.get(key(pin)); }
    return readPhysical(pin);
  }
  function funcs(raw) {
    const starts = [...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)], out = {};
    for (let n = 0; n < starts.length; n++) {
      const at = starts[n].index, terminal = raw.indexOf('\nif __name__ == "__main__":', at);
      const end = n + 1 < starts.length ? starts[n + 1].index : terminal >= 0 ? terminal + 1 : raw.length;
      need(!(starts[n][1] in out), "unique complete Python function " + starts[n][1]);
      out[starts[n][1]] = raw.slice(at, end);
    }
    return out;
  }
  function count(raw, part) { return raw.split(part).length - 1; }
  function literals(raw, ops, inverse = false) {
    for (const op of inverse ? [...ops].reverse() : ops) {
      const before = inverse ? op.after : op.before, after = inverse ? op.before : op.after;
      need(typeof before === "string" && before.length > 0 && typeof after === "string" && after.length > 0
        && before !== after && Number.isSafeInteger(op.count) && op.count > 0, "nonempty declared literal edit");
      need(count(raw, before) === op.count, "exact declared whole literal occurrence count");
      raw = raw.split(before).join(after);
    }
    return raw;
  }
  function patch(value, ops, inverse = false) {
    value = JSON.parse(JSON.stringify(value));
    for (const op of inverse ? [...ops].reverse() : ops) {
      let parent = value;
      for (const p of op.path.slice(0, -1)) { need(Object.prototype.hasOwnProperty.call(parent, p), "existing exact JSON parent"); parent = parent[p]; }
      const p = op.path[op.path.length - 1], bp = inverse ? op.after_present : op.before_present, ap = inverse ? op.before_present : op.after_present;
      need(Object.prototype.hasOwnProperty.call(parent, p) === bp, "exact JSON field presence");
      if (bp) need(same(parent[p], inverse ? op.after : op.before), "entire exact JSON field predecessor");
      if (ap) parent[p] = JSON.parse(JSON.stringify(inverse ? op.before : op.after)); else delete parent[p];
    }
    return value;
  }
  need(D.schema === "heptatorch.empty-page-reclaim.ordinary-backward.workflow-derivation.v1"
    && Object.values(D.authority).every(x => x === false), "static-only derivation authority");
  const routeRows = [];
  for (const route of D.routes) {
    const before = await read(route.before), after = await read(route.after);
    need(literals(before, route.literal_groups) === after, "complete literal forward bytes: " + route.after.path);
    need(literals(after, route.literal_groups, true) === before, "complete literal inverse bytes: " + route.after.path);
    routeRows.push({ before: route.before, after: route.after, groups: route.literal_groups.length, complete_forward_inverse: true });
  }
  const oldRaw = await read(D.workflow_input.before), newRaw = await read(D.workflow_input.after);
  const oldW = JSON.parse(oldRaw), W = JSON.parse(newRaw);
  need(JSON.stringify(patch(oldW, D.workflow_input.operations), null, 2) + "\n" === newRaw, "all workflow JSON fields complete forward exact bytes");
  need(JSON.stringify(patch(W, D.workflow_input.operations, true), null, 2) + "\n" === oldRaw, "all workflow JSON fields complete inverse exact bytes");
  need(W.schema === "heptatorch.empty-page-reclaim.backward-workflow-input.v1", "new explicit ordinary experimental caller schema");
  need(W.files.length === 195 && W.file_count === 195 && W.python_count === 113 && W.full_file_bytes === 10820324,
    "fixed 195 files /113 Python /10820324 bytes");
  need(new Set(W.files.map(p => p.path)).size === W.files.length
    && same(W.files.map(p => p.path), W.files.map(p => p.path).sort()), "entire unique sorted runtime population");
  const map = new Map(W.files.map(p => [p.path, p]));
  for (const pin of oldW.files) need(same(map.get(pin.path), pin), "original 181-file runtime remains fixed: " + pin.path);
  need(oldW.files.length === 181 && W.files.filter(p => !oldW.files.some(q => p.path === q.path)).length === 14, "exact additive fourteen-file runtime change");
  let bytes = 0, python = 0;
  for (const pin of W.files) { const raw = await read(pin); bytes += H.identity(raw).bytes; if (pin.path.endsWith(".py")) python++; }
  need(bytes === W.full_file_bytes && python === W.python_count && same(W.files, D.runtime.files), "entire actual immutable runtime bytes and census");
  for (const [name, pin] of Object.entries(D.unchanged_execution_inputs)) {
    need(same(map.get(pin.path), pin), "unchanged original operative input " + name);
    await read(pin);
  }
  for (const k of ["client_program", "client_input", "reference_program", "reference_input", "native_program", "native_input", "core_program", "core_input"]) {
    need(same(W[k], oldW[k]), "unchanged complete original stage binding " + k);
  }
  const Praw = await read(W.production_program), PI = JSON.parse(await read(W.production_input));
  const Qraw = await read(W.programs.cold), J = JSON.parse(await read(W.cold_input));
  need(same(J.source_input, W.production_input) && same(J.programs.apply, W.production_program)
    && same(J.programs.cold, W.programs.cold) && same(J.programs.supervisor, W.programs.supervisor), "explicit new cold/source program contract");
  for (const pin of J.files) need(same(map.get(pin.path), pin), "entire separate cold closure retained: " + pin.path);
  for (const pin of PI.fixed_dependencies) need(same(map.get(pin.path), pin), "entire new producer dependency closure: " + pin.path);
  need(PI.after_counts.functions === 4211 && PI.after_counts.blocks === 43237 && PI.after_counts.instructions === 198838
    && PI.after_external_source_call_sites === 22242
    && same(PI.after_runtime, W.scope.experimental_source_identity), "experimental source counts and full aggregate identity");
  need(J.cold_count === 2 && J.processes_each === 53 && J.products_each === 56
    && J.unchanged_object_count === 47 && J.external_source_call_sites === 22242
    && J.builder_seconds === 330 && J.numeric_qualification === false && J.compatibility_qualification === false,
    "unchanged new two-cold scope without numeric transfer");
  const oldController = await read(D.originals.controller), controller = await read(W.programs.runner);
  const oldF = funcs(oldController), F = funcs(controller), coldF = funcs(await read(D.originals.cold_controller));
  need(D.unchanged_complete_original_controller_functions.length === 10, "ten complete original controller functions");
  for (const row of D.unchanged_complete_original_controller_functions)
    need(oldF[row.name] === F[row.name] && same(H.identity(F[row.name]), row.identity), "complete original controller body retained: " + row.name);
  for (const row of D.unchanged_complete_cold_controller_functions)
    need(coldF[row.name] === F[row.name] && same(H.identity(F[row.name]), row.identity), "complete fixed experimental cold body retained: " + row.name);
  need(F.bootstrap.includes('_, checked = A.bind_input(')
    && F.bootstrap.includes('_, PI, production_input_pin = P.bind_input(')
    && F.bootstrap.includes('P, PI, production_input_pin)'), "separate original and experimental producer input APIs");
  need(F.main.includes('source = keep("joint-source",read_source(A,custody,R,root,scope,W,I))')
    && F.main.includes('for name,mode,directory in (("production","run","production-process"),')
    && F.main.includes('("production_read","read","production-read-process"))')
    && F.main.includes('"--source",str(scope / "repair/candidate"),"--output",str(scope / "reclaim")')
    && F.main.includes('production = keep("production",read_production(P,custody,root,scope,W,PI,production_input_pin))'),
    "unchanged old producer followed by explicit run/read of actual experimental physical tree");
  need(F.main.includes('read_cold(P,custody,R,root,scope,W,PI,exe)')
    && F.main.includes('and A.same(read_production(P,custody,root,scope,W,PI,production_input_pin),production)')
    && F.main.includes('and A.same(read_cold(P,custody,R,root,scope,W,PI,exe),cold)'),
    "both new image admissions and complete final stopped rederivations use explicit P/PI");
  need(F.main.includes('experimental_HIA_source_changed=True')
    && F.main.includes('experimental_source_identity=P.AFTER_RUNTIME')
    && F.main.includes('P.EXPECTED_BEHAVIOR_CHANGES')
    && F.main.includes('compatibility_qualification=False')
    && F.main.includes('report["ordinary_backward_qualification"]=False'),
    "explicit experimental scope and failure qualification withdrawal");
  const N = await read(W.native_program), Ref = await read(W.reference_program), cases = await read(D.unchanged_execution_inputs.cases);
  need(N.includes('counts == [0] * 8') && N.includes('geometry_holds() == {}'), "original exact Owner eight-table-zero and empty-geometry predicate retained");
  need(N.includes('owner_cleanup_source_controls') && cases.length === 13332, "complete unchanged original ordinary cases and failure diagnostic worker");
  need(W.case_count === 28 && W.backward_attempts_each_image === 46 && W.original_None_refusals_each_image === 2 && W.native_images === 2,
    "original finite ordinary population unchanged");
  need(same(W.phase_deadlines_seconds, oldW.phase_deadlines_seconds)
    && W.deadlines_seconds.recovery === 2040 && W.deadlines_seconds.apply === 600
    && W.deadlines_seconds.production === 600 && W.deadlines_seconds.production_read === 600
    && W.deadlines_seconds.cold === 2040, "all old phase budgets retained with two explicit bounded producer phases");
  const preflight = await read(W.programs.preflight), oldPreflight = await read(D.originals.preflight);
  const PF = funcs(preflight), OPF = funcs(oldPreflight);
  const keptPreflight = Object.keys(OPF).filter(name => OPF[name] === PF[name]);
  need(keptPreflight.length === 5, "five complete preflight helpers unchanged");
  need(preflight.includes('len(compiled) == W["python_count"]')
    && preflight.includes('total == W["full_file_bytes"]')
    && preflight.includes('compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)')
    && preflight.includes('len(raw) <= 2 << 20'), "actual all-file CPython compilation and fixed complete preflight bound");
  const emit = await read(W.programs.emit), oldEmit = await read(D.originals.emitter);
  const EF = funcs(emit), OEF = funcs(oldEmit);
  need(EF.identity === OEF.identity && EF.priority_controls === OEF.priority_controls, "complete old emitter identity and existing priority control unchanged");
  need(emit.includes('len(roles) == 187') && emit.includes('E.LIMIT == 2 * 1024 * 1024')
    && same(W.console.roles.slice(0, 178), oldW.console.roles)
    && W.console.roles.length === 187
    && same(W.console.priority_roles, oldW.console.priority_roles)
    && W.console.one_shared_budget_bytes === 2097152, "original178 role order plus9 under one unchanged2MiB priority emitter");
  need(new Set(W.console.roles.map(x => x[0])).size === 187 && new Set(W.console.roles.map(x => x[1])).size === 187, "all187 output role names and paths unique");
  const workflowRoute = D.routes.find(r => r.kind === "whole-workflow-literal");
  const wf = await read(workflowRoute.after);
  const sparse = [...wf.matchAll(/          sparse-checkout: \|\n((?:            [^\n]+\n)+)/g)].map(m => m[1].trimEnd().split("\n").map(x => x.slice(12)));
  need(sparse.length === 2 && same(sparse[0], D.workflow.current_paths)
    && sparse[0].length === 197 && new Set(sparse[0]).size === 197
    && same(sparse[1], W.retained_files.map(p => p.path)) && sparse[1].length === 68, "exact197 current and68 retained complete checkout entries");
  need(same(sparse[0], [...W.files.map(p => p.path), D.workflow_input.after.path, workflowRoute.after.path].sort()), "checkout includes every runtime path plus exact W and workflow");
  need(count(wf, D.workflow_input.after.sha256) === 3, "preflight controller emitter use the same complete W digest");
  const marker = " <<'PY'\n", start = wf.indexOf(marker), end = wf.indexOf("\n          PY\n", start);
  need(start > 0 && end > start, "one full inline stdlib preflight body");
  const inline = wf.slice(start + marker.length, end).split("\n").map(line => { need(line.startsWith("          "), "exact preflight block indentation"); return line.slice(10); }).join("\n") + "\n";
  need(inline === preflight, "entire inline preflight equals the independently pinned original-body successor");
  need(wf.includes("  empty-page-backward:\n") && wf.includes("    timeout-minutes: 360\n")
    && wf.includes("        timeout-minutes: 350\n") && wf.includes("        timeout-minutes: 2\n")
    && wf.includes("        timeout-minutes: 5\n"), "original job and stage timeout bounds preserved");
  need(wf.includes("if: \${{ always() && env.EMPTY_PAGE_BACKWARD_SCOPE != '' }}")
    && !wf.includes('cat "$EMPTY_PAGE_BACKWARD_SCOPE/preflight.stdout"')
    && wf.includes("          compression-level: 0\n") && wf.includes("          retention-days: 30\n"),
    "failure emission after preflight and single framed console with complete original artifacts");
  need(W.execution.job === "empty-page-backward" && W.execution.current_checkout === ".empty-page-backward-current"
    && W.execution.retained_checkout === ".empty-page-backward-retained"
    && W.execution.scope_basename === "heptatorch-empty-page-backward", "all exact new same-job path and role bindings");
  for (const [label, text] of [["controller", controller], ["preflight", preflight], ["emitter", emit]]) {
    need(!text.includes("\r") && text.endsWith("\n") && !text.includes("\0"), "complete plain source encoding: " + label);
  }
  const sortedFacts = [...facts.values()].sort((a,b) => a.path.localeCompare(b.path) || a.blob_sha.localeCompare(b.blob_sha));
  const sortedPhysical = [...physical.values()].sort((a,b) => a.path.localeCompare(b.path) || a.blob_sha.localeCompare(b.blob_sha));
  return {
    schema: "heptatorch.empty-page-reclaim.ordinary-backward.hosted-review.v1",
    status: "PASS_COMPLETE_HOSTED_WORKFLOW_DERIVATION_ONLY",
    authority: D.authority, checks, assertions,
    literal_routes: routeRows, workflow_json_operations: D.workflow_input.operations.length,
    whole_files: sortedFacts, whole_file_count: sortedFacts.length,
    whole_bytes: sortedFacts.reduce((s,p) => s+p.bytes,0),
    physical_files: sortedPhysical, physical_file_count: sortedPhysical.length,
    runtime: {files:195,python:113,bytes:10820324,old181_all_preserved:true},
    complete_original_controller_functions: D.unchanged_complete_original_controller_functions,
    complete_experimental_cold_functions: D.unchanged_complete_cold_controller_functions,
    original_native_reference_client_case_inputs: D.unchanged_execution_inputs,
    source_and_cold: D.new_source_and_cold, ordinary_population: D.ordinary_population,
    current_checkout:197, retained_checkout:68, output_roles:187, console_budget:2097152,
    actual_execution_pending:true, no_new_protocol_or_memory_tests:true,
    qualification_boundary:D.physical_qualification_boundary
  };
}
