async function runEmptyPageColdReview(IO, H, derivationPin) {
  const findings = [], whole = new Map();
  let checks = 0;
  function need(ok, label) { checks++; if (!ok) throw Error(label); }
  function canonical(x) {
    if (Array.isArray(x)) return x.map(canonical);
    if (x && typeof x === "object") return Object.fromEntries(Object.keys(x).sort().map(k => [k, canonical(x[k])]));
    return x;
  }
  function same(a, b) { return JSON.stringify(canonical(a)) === JSON.stringify(canonical(b)); }
  function identity(pin) { return {blob_sha: pin.blob_sha, bytes: pin.bytes, sha256: pin.sha256}; }
  async function read(pin) {
    need(pin && Object.keys(pin).sort().join(",") === "blob_sha,bytes,path,sha256", "complete four-field Git pin");
    need(typeof pin.path === "string" && pin.path && !pin.path.startsWith("/") &&
         !pin.path.split("/").some(x => !x || x === "." || x === ".."), "relative immutable path");
    const key = pin.path + ":" + pin.blob_sha;
    if (!whole.has(key)) {
      const raw = await IO.read(pin);
      need(same(H.identity(raw), identity(pin)), "complete three-identity read: " + pin.path);
      whole.set(key, {pin, raw});
    }
    return whole.get(key).raw;
  }
  function body(raw, name) {
    const start = raw.indexOf("def " + name + "(");
    need(start >= 0 && (start === 0 || raw[start - 1] === "\n"), "complete top-level function: " + name);
    const ends = [raw.indexOf("\ndef ", start + 1), raw.indexOf('\nif __name__ == "__main__":', start + 1)].filter(x => x >= 0);
    return raw.slice(start, ends.length ? Math.min(...ends) + 1 : raw.length);
  }
  function literals(before, after, edits, label) {
    let current = before;
    for (const row of edits) {
      need(typeof row.before === "string" && row.before.length &&
           typeof row.after === "string" && row.after.length && row.before !== row.after &&
           Number.isInteger(row.count) && row.count > 0, label + " typed complete literal");
      need(current.split(row.before).length - 1 === row.count, label + " exact forward count");
      current = current.split(row.before).join(row.after);
    }
    need(current === after, label + " entire forward file");
    for (const row of [...edits].reverse()) {
      need(current.split(row.after).length - 1 === row.count, label + " exact inverse count");
      current = current.split(row.after).join(row.before);
    }
    need(current === before, label + " entire inverse file");
  }
  function fields(before, after, ledger, label) {
    const changed = [...new Set([...Object.keys(before), ...Object.keys(after)])].sort().filter(k =>
      !Object.hasOwn(before, k) || !Object.hasOwn(after, k) || !same(before[k], after[k]));
    need(same(changed, ledger.map(x => x.field)), label + " exact changed-field roster");
    const result = JSON.parse(JSON.stringify(before));
    for (const row of ledger) {
      need(row.before_present === Object.hasOwn(result, row.field) &&
           same(row.before, row.before_present ? result[row.field] : null), label + " complete JSON before value");
      if (row.after_present) result[row.field] = row.after;
      else delete result[row.field];
    }
    need(same(result, after), label + " complete JSON forward");
    for (const row of [...ledger].reverse()) {
      need(row.after_present === Object.hasOwn(result, row.field) &&
           same(row.after, row.after_present ? result[row.field] : null), label + " complete JSON after value");
      if (row.before_present) result[row.field] = row.before;
      else delete result[row.field];
    }
    need(same(result, before), label + " complete JSON inverse");
  }
  const D = JSON.parse(await read(derivationPin));
  need(D.schema === "heptatorch.empty-page-reclaim.production-cold-complete-derivation.v1", "exact derivation schema");
  need(D.status === "COMPLETE_FIXED_EXECUTION_DERIVATION_ONLY", "hosted-only derivation status");
  const programs = {};
  for (const route of D.program_routes) {
    const before = await read(route.before), after = await read(route.after);
    literals(before, after, route.complete_literal_edits, route.role);
    for (const item of route.unchanged_complete_functions) {
      const a = body(before, item.name), b = body(after, item.name);
      need(a === b && same(H.identity(a), identity(item)), route.role + " unchanged entire function " + item.name);
    }
    programs[route.role] = {route, before, after};
    findings.push({role: route.role, before: route.before, after: route.after,
      complete_forward_inverse: true, complete_literal_groups: route.complete_literal_edits.length,
      unchanged_complete_functions: route.unchanged_complete_functions});
  }
  need(same(Object.keys(programs).sort(), ["cold", "controller", "emitter", "preflight"]), "only four execution program derivations");
  const json = {};
  for (const route of D.json_routes) {
    const before = JSON.parse(await read(route.before)), after = JSON.parse(await read(route.after));
    fields(before, after, route.complete_field_ledger, route.role);
    json[route.role] = {route, before, after};
  }
  const W = json.workflow_input.after, oldW = json.workflow_input.before;
  const J = json.cold_input.after;
  need(W.schema === "heptatorch.empty-page-reclaim.cold-workflow-input.v1" &&
       J.schema === "heptatorch.empty-page-reclaim.cold-input.v1", "two separately fixed execution contracts");
  const PI = JSON.parse(await read(D.production_input));
  const sourceReady = JSON.parse(await read(D.production_source_ready));
  need(PI.schema === "heptatorch.empty-page-reclaim.production-input.v1", "exact production input schema");
  need(same(W.production_input, D.production_input) && same(W.production_program, PI.programs.apply) &&
       same(W.core_program, D.original_source_producer) && same(W.core_input, D.original_source_input),
       "old joint and new experimental source producers stay separate");
  need(sourceReady.files.some(x => same(x, W.production_program)) &&
       sourceReady.files.some(x => same(x, W.production_input)), "complete sealed production source payload is bound");
  const Praw = await read(W.production_program);
  need(Praw.includes('SOURCE_STATUS = "PASS_COMPLETE_EXPERIMENTAL_EMPTY_PAGE_RECLAIM_SOURCE_ONLY"') &&
       Praw.includes('READ_STATUS = "PASS_COMPLETE_STOPPED_EMPTY_PAGE_RECLAIM_SOURCE_ONLY"') &&
       Praw.includes("def bind_input(repository, input_path, input_sha256, custody, caller_file):") &&
       Praw.includes("def read_source_report(repository, I, input_pin, parent_source, output, custody):"),
       "whole production SOURCE API and status interface");
  need(same(J.source_input, W.production_input) && same(J.programs.apply, W.production_program) &&
       same(J.programs.cold, W.programs.cold) && same(J.programs.supervisor, W.programs.supervisor),
       "cold input uses new production and original supervisor");
  const expected = new Map();
  for (const pin of [...oldW.files, ...J.files, json.cold_input.route.after,
                     W.programs.runner, W.programs.emit, W.programs.syntax_preflight]) {
    need(!expected.has(pin.path) || same(expected.get(pin.path), pin), "no conflicting path in complete input union");
    expected.set(pin.path, pin);
  }
  const expectedFiles = [...expected.values()].sort((a,b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
  need(same(W.files, expectedFiles) && same(W.files, D.complete_dependency_roster), "exact complete current dependency union");
  need(W.file_count === 134 && W.python_count === 67 && W.full_file_bytes === 7300690,
       "complete execution population");
  need(W.files.length === W.file_count &&
       W.files.filter(x => x.path.endsWith(".py")).length === W.python_count &&
       W.files.reduce((sum, x) => sum + x.bytes, 0) === W.full_file_bytes, "all file/Python/byte totals derived");
  for (let i = 0; i < W.files.length; i += 4) {
    const batch = W.files.slice(i, i + 4);
    const results = await Promise.allSettled(batch.map(read));
    for (const result of results) {
      if (result.status !== "fulfilled") throw result.reason;
      need(typeof result.value === "string", "entire immutable runtime text body");
    }
  }
  for (const pin of [...PI.fixed_dependencies, PI.programs.apply, D.production_input, ...J.files]) {
    need(same(expected.get(pin.path), pin), "every production/cold dependency is in complete checkout");
  }
  need(same(oldW.retained_files, W.retained_files) && W.retained_files.length === 68 &&
       W.retained_commit === oldW.retained_commit && W.retained_tree === oldW.retained_tree,
       "all original68 carrier pins and retained commit/tree unchanged");
  need(same(oldW.recovery_programs, W.recovery_programs) &&
       same(oldW.recovery_program_files, W.recovery_program_files) &&
       same(oldW.recovery_input, W.recovery_input) &&
       same(oldW.core_program, W.core_program) && same(oldW.core_input, W.core_input),
       "original recovery and exact6fa SOURCE producer identities unchanged");
  need(same(oldW.budgets, W.budgets) &&
       same(W.deadlines_seconds, {recovery:2040,apply:600,production:600,production_read:600,cold:2040}),
       "unchanged old bounds and explicit bounded experimental SOURCE run/read");
  need(same(W.scope.original_joint_aggregate, PI.before_runtime) &&
       same(W.scope.experimental_aggregate, PI.after_runtime) &&
       same(W.scope.experimental_counts, {functions:4211,blocks:43237,instructions:198838}) &&
       W.scope.unchanged_joint_source_units === 51 && W.scope.unchanged_original_objects_each === 47 &&
       W.scope.physical_external_relocations_each === 22242 &&
       W.scope.tool_processes_each === 53 && W.scope.whole_products_each === 56,
       "separate source-unit and original-object domains with complete new counts");
  need(same(W.scope.explicit_behavior_changes, PI.known_behavior_changes) &&
       W.scope.statistics_and_reset_behavior_changed === true &&
       W.scope.compatibility_qualification === false && W.scope.native_numeric_qualification === false &&
       W.scope.native_HIA_application_execution === false && W.scope.Torch_execution === false &&
       W.scope.protocol_and_memory_test_additions === 0, "experimental changes and limited authority remain explicit");
  const C = JSON.parse(await read(PI.fixed.original_contract));
  need(same(PI.limits, C.limits) && same(D.execution.original_limits, C.limits) &&
       Object.keys(C.limits).length === 14 && C.build_counts.units_planned === 52, "all14 original build limits and52 units");
  need(Object.keys(PI.future_unchanged_original_objects).length === 47 &&
       Object.entries(PI.future_unchanged_original_objects).every(([name,pin]) => same(pin,C.products[name])),
       "47 exact original product expectations");
  const q = programs.cold.after, r = programs.controller.after, v = programs.preflight.after, e = programs.emitter.after;
  for (const token of [
    'parent == repair.parent / "repair" / "candidate"',
    'A.read_source_report(repository, I, input_pin, parent, repair, custody)',
    'report["after_source70"][A.RUNTIME], A.AFTER_RUNTIME',
    'source_external_calls_after"] == 22242',
    'len(unchanged_objects) == 47',
    'relocations == source_report["complete_structural_comparison"]["source_external_calls_after"] == 22242',
    'len(B["processes"]) == 53',
    'len(products) == 56',
    'report_pin = A.put_report(output / "REPORT.json", report)',
    'actual_native_application_executed=False',
    'compatibility_qualification=False'
  ]) need(q.includes(token), "new cold source/output/authority boundary: " + token);
  need(q.includes("A.need(left == right") &&
       q.includes("all_output_files(A, custody, output)") &&
       q.includes('report["actual_HIA_compilation"] = None'), "whole equality, all outputs and honest failure observation");
  for (const token of [
    'P.bind_input(root, root / W["production_input"]["path"]',
    'V.read_complete(root, retained, path, args.input_sha256, scope)',
    'read_source(A, custody, R, root, scope, W, I)',
    'read_production(P, custody, root, scope, W, PI, production_input_pin)',
    'read_cold(P, custody, R, root, scope, W, PI, exe)',
    '("--source", str(scope / "repair/candidate"))',
    'cold_failure_original(P, custody, R, scope)',
    'P.put_report(scope / "workflow-report.json", report)',
    'raw == A.encode(value)'
  ]) {
    if (token === '("--source", str(scope / "repair/candidate"))')
      need(r.includes('"--source", str(scope / "repair/candidate"), "--output", str(scope / "reclaim")'),
           "new production gets only the exact old joint SOURCE tree");
    else need(r.includes(token), "whole controller boundary: " + token);
  }
  const main = body(r,"main");
  need(main.indexOf('report["phases"]["recovery"]') < main.indexOf('report["phases"]["apply"]') &&
       main.indexOf('report["phases"]["apply"]') < main.indexOf('for phase, mode, directory in') &&
       main.indexOf('for phase, mode, directory in') < main.indexOf('report["phases"]["cold"]'),
       "recovery then unchanged joint SOURCE then new run/read then actual two cold");
  need(main.includes('(("production", "run", "production-process"),') &&
       main.includes('("production_read", "read", "production-read-process")') &&
       main.includes('for name in ("recovery", "apply", "production", "production_read", "cold"):') &&
       main.includes('R.stopped(A, custody, S, Path(intent["directory"])'), "fresh five phases and all stopped receipts");
  need(body(r,"read_production").includes('streams["production"] == streams["production-read"]') &&
       body(r,"read_production").includes('complete_reader_result_identity=P.identity(P.encode(complete))') &&
       body(r,"read_production").includes('complete_original_report_retained_at=complete["report"]["path"]'),
       "whole new report retained once and full results/stdout compared without duplicate report embedding");
  need(body(r,"cold_failure_original").includes('complete = R.read_json(A, custody, path)') &&
       body(r,"cold_failure_original").includes('set(error) == {"type", "message", "traceback"}') &&
       main.includes('original_cold_failure=report.get("complete_original_cold_failure")'),
       "original cold failure extracted only after whole report read, while outer primary remains");
  need(v.includes('sum(') && v.includes('value["full_file_bytes"]') &&
       v.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)') &&
       v.includes('recompiled_on_read=False') && v.includes('project_module_imports=0'),
       "preflight whole census/real compile/independent stopped read");
  need(same(W.console.roles.slice(0,32), oldW.console.roles) &&
       W.console.roles.length === 46 && W.console.exact_role_count === 46 &&
       new Set(W.console.roles.map(x=>x[0])).size === 46 &&
       new Set(W.console.roles.map(x=>x[1])).size === 46 &&
       W.console.one_shared_budget_bytes === 2097152 &&
       e.includes("type(roles) is list and len(roles) == 46"), "all46 roles, original32 order and one unchanged2MiB cap");
  need(same(W.console.roles,D.console.roles) && same(W.console.complete_payload_priority_roles,D.console.priority) &&
       D.console.priority.slice(0,5).join(",") === "workflow-summary,cold-report,cold-json,cold-stdout,cold-stderr",
       "whole failure originals receive priority while every role keeps an index");
  need(e.includes("assert used<=E.LIMIT") && e.includes('sys.stdout.buffer.write(complete)') &&
       e.includes('receipt["all_unemitted_original_files_retained_in_artifact"] = True'),
       "single whole-or-index console and original artifact retention");
  const workflowBefore = await read(D.workflow_route.before), workflow = await read(D.workflow_route.after);
  literals(workflowBefore,workflow,D.workflow_route.complete_literal_edits,"workflow");
  await read(D.workflow_route.preflight_step_source);
  const blocks = [...workflow.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
    .map(x=>x[1].trimEnd().split("\n").map(y=>y.slice(13)));
  need(blocks.length === 2 &&
       same(blocks[0],D.current_checkout_paths) &&
       same(blocks[1],D.retained_checkout_paths), "both exact ordered sparse checkout blocks");
  const expectedCurrent = [D.workflow_route.after.path,json.workflow_input.route.after.path,...W.files.map(x=>x.path)].sort();
  need(same(expectedCurrent,D.current_checkout_paths) && expectedCurrent.length === 136 &&
       new Set(expectedCurrent).size === 136 && blocks[1].length === 68, "136 complete current plus68 fixed carrier paths");
  const eventBlock=workflow.slice(workflow.indexOf("    paths:\n"),workflow.indexOf("  workflow_dispatch:"));
  const events=[...eventBlock.matchAll(/      - '([^']+)'\n/g)].map(x=>x[1]);
  need(same(events,D.event_paths) && events.length===9, "exact nine explicit push paths");
  need(workflow.includes("    timeout-minutes: 90\n") &&
       workflow.includes("        timeout-minutes: 80\n") &&
       [...workflow.matchAll(/        timeout-minutes: 5\n/g)].length === 2 &&
       workflow.includes("          compression-level: 0\n") && workflow.includes("          retention-days: 30\n"),
       "old job/execute/emission/retention bounds and explicit preflight bound");
  need(workflow.includes(D.workflow_route.complete_derived_preflight_step) &&
       D.workflow_route.complete_derived_preflight_step.includes(W.programs.syntax_preflight.sha256) &&
       D.workflow_route.complete_derived_preflight_step.includes(json.workflow_input.route.after.sha256) &&
       workflow.split(json.workflow_input.route.after.sha256).length-1 === 3,
       "standalone preflight checksum and three current W input SHA bindings");
  const stepIds=[...workflow.matchAll(/        id: ([^\n]+)\n/g)].map(x=>x[1]);
  need(same(stepIds,["current","retained","scope","compile","execution"]), "strict default-success phase ordering");
  need(workflow.includes("permissions:\n  contents: read\n") &&
       workflow.includes("if: \${{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}") &&
       workflow.includes("if: \${{ always() && steps.scope.outcome == 'success' }}") &&
       workflow.includes("persist-credentials: false"), "read-only execution permission and whole failure artifact paths");
  need(D.authority.actual_CPython === false && D.authority.actual_HIA_compilation === false &&
       D.authority.compatibility_qualification === false, "hosted review grants no actual compile or compatibility");
  return {
    schema:"heptatorch.empty-page-reclaim.production-cold-hosted-review.v1",
    status:"PASS_COMPLETE_FIXED_COLD_EXECUTION_DERIVATION_ONLY",
    derivation:derivationPin,checks,
    whole_inputs:[...whole.values()].map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha.localeCompare(b.blob_sha)),
    whole_input_count:whole.size,whole_input_bytes:[...whole.values()].reduce((n,x)=>n+x.pin.bytes,0),
    complete_program_routes:findings,
    complete_json_field_routes:D.json_routes.map(x=>({role:x.role,before:x.before,after:x.after,fields:x.complete_field_ledger.length,complete_forward_inverse:true})),
    workflow:D.workflow_route.after,
    complete_current_roster:{files:134,python:67,bytes:7300690},
    complete_checkout_rosters:{current:136,retained:68},
    explicit_execution:D.execution,console:D.console,
    original_joint_SOURCE_functions_preserved:true,separate_experimental_producer_and_report:true,
    whole_stop_and_53_process_56_product_equality_preserved:true,
    exact_original_objects_each:47,unchanged_joint_source_units:51,expected_physical_relocations_each:22242,
    explicit_behavior_changes:D.explicit_behavior_changes,
    actual_CPython:false,actual_physical_source70_read:false,actual_HIA_compilation:false,
    actual_HIA_execution:false,actual_Torch:false,compatibility_qualification:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false,
    limitations:["All candidate Python compilation and actual source/build execution remain pending.",
      "Fixed retained carrier identities match the original workflow; this review does not fetch those archive bytes again.",
      "No protocol or memory tests were added; ordinary public functional gates remain separate."]
  };
}
