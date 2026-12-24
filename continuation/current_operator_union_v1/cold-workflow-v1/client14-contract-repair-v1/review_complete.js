async function runUnionColdClient14RepairReview(IO, H) {
  const DPin = {"path":"continuation/current_operator_union_v1/cold-workflow-v1/client14-contract-repair-v1/complete-derivation.json","blob_sha":"2762d81ed0db6b0c9539399af342652c21b6e969","bytes":127585,"sha256":"f110c202d700cb126427c4c37c62b22acb3f7c8ce7c530b1c4afc351b368fd74"};
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort()
      .map(key => [key, canonical(value[key])])) : value;
  const encode = value => JSON.stringify(canonical(value), null, 2) + "\n";
  const equal = (left, right) => encode(left) === encode(right);
  const checks = [], whole = new Map();
  function need(ok, name) { checks.push({name, passed: !!ok}); if (!ok) throw Error(name); }
  async function read(pin) {
    if (whole.has(pin.blob_sha)) {
      const row = whole.get(pin.blob_sha);
      need(equal(row.identity, {blob_sha:pin.blob_sha, bytes:pin.bytes, sha256:pin.sha256}),
           "same complete identity at repeated path " + pin.path);
      return row.raw;
    }
    const raw = await IO.read(pin), identity = H.identity(raw);
    need(equal(identity, {blob_sha:pin.blob_sha, bytes:pin.bytes, sha256:pin.sha256}),
         "whole exact immutable body " + pin.path);
    whole.set(pin.blob_sha, {pin, identity, raw});
    return raw;
  }
  function occurrences(raw, literal) {
    need(typeof literal === "string" && literal.length > 0, "nonempty complete edit literal");
    return raw.split(literal).length - 1;
  }
  function functions(raw) {
    const starts = [...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[^\n]*\n/gm)];
    const main = raw.indexOf('\nif __name__ == "__main__":');
    return Object.fromEntries(starts.map((row, index) => [row[1],
      raw.slice(row.index, index + 1 < starts.length ? starts[index+1].index :
        main >= row.index ? main : raw.length)]));
  }
  const D = JSON.parse(await read(DPin));
  need(D.schema === "heptatorch.operator-union.client14-cold-repair.derivation.v1", "fixed complete derivation schema");
  const files = {}, previous = {};
  for (const route of D.code_routes) {
    const before = await read(route.before), after = await read(route.after);
    let raw = before;
    for (const edit of route.literal_edits) {
      need(Number.isSafeInteger(edit.count) && edit.count > 0 &&
           occurrences(raw,edit.before) === edit.count, route.role + " exact forward multiplicity " + edit.label);
      raw = raw.split(edit.before).join(edit.after);
    }
    need(raw === after, route.role + " complete forward bytes");
    for (const edit of [...route.literal_edits].reverse()) {
      need(occurrences(raw,edit.after) === edit.count, route.role + " exact inverse multiplicity " + edit.label);
      raw = raw.split(edit.after).join(edit.before);
    }
    need(raw === before, route.role + " complete inverse bytes");
    files[route.role] = after; previous[route.role] = before;
  }
  const parsed = {}, previousJSON = {};
  for (const route of D.json_routes) {
    const beforeRaw = await read(route.before), afterRaw = await read(route.after);
    const before = JSON.parse(beforeRaw), after = JSON.parse(afterRaw);
    need(encode(before) === beforeRaw && encode(after) === afterRaw, route.role + " original and final full canonical JSON");
    let current = JSON.parse(beforeRaw);
    function apply(op,inverse) {
      let cursor = current;
      for(const key of op.path.slice(0,-1)) cursor = cursor[key];
      const key = op.path.at(-1);
      if(!inverse) {
        const exists = Object.hasOwn(cursor,key);
        need(exists === (op.before_present !== false) &&
             (!exists || equal(cursor[key],op.before)), route.role + " exact prior field " + op.path.join("/"));
        cursor[key] = JSON.parse(JSON.stringify(op.after));
      } else {
        need(Object.hasOwn(cursor,key) && equal(cursor[key],op.after), route.role + " exact inverse field " + op.path.join("/"));
        if(op.before_present === false) delete cursor[key];
        else cursor[key] = JSON.parse(JSON.stringify(op.before));
      }
    }
    route.field_operations.forEach(op=>apply(op,false));
    need(encode(current) === afterRaw, route.role + " complete field ledger forward");
    [...route.field_operations].reverse().forEach(op=>apply(op,true));
    need(encode(current) === beforeRaw, route.role + " complete field ledger inverse");
    parsed[route.role] = after; previousJSON[route.role] = before;
  }
  for (const row of D.complete_unchanged_functions) {
    const old = functions(previous[row.role]), fresh = functions(files[row.role]);
    need(old[row.name] === row.complete_body && fresh[row.name] === row.complete_body &&
         equal(H.identity(row.complete_body),row.identity),
         row.role + " complete original function unchanged " + row.name);
  }
  need(D.complete_unchanged_functions.length === 18, "nine original cold and nine original controller functions unchanged");
  const Q = functions(files.cold), OQ = functions(previous.cold), R = functions(files.runner),
        E = functions(files.emitter), EM = D.complete_emitter_function_derivation;
  need(Object.keys(OQ).filter(name=>OQ[name] !== Q[name]).join() === "source_state",
       "only original cold source_state body changed");
  need(Q.source_state.includes('original_client = scope / "recovered/hardsigmoid-client14"') &&
       Q.source_state.includes('A.whole_tree(custody, original_client, C["after_client14"])') &&
       Q.source_state.includes('joint_I["expected_client14"]') &&
       Q.source_state.includes('A.whole_tree(custody, client, metadata["after_client14"])'),
       "both whole physical client domains bind their own fixed contract");
  need(Q.client14_source_controls.includes('len(mutations) == 12') &&
       Q.client14_source_controls.includes('len(controls) == 14') &&
       Q.client14_source_controls.includes('legacy is False') &&
       Q.client14_contract.includes('type(row["bytes"]) is int'),
       "fourteen SOURCE observations include strict identity types and historical wrong-domain refusal");
  need(R.read_failed_cold.includes('partial["fact"]') &&
       R.read_failed_cold.includes('R.stopped(A, custody, S, directory, intent["argv"], 2040, saved, {1}, True)') &&
       R.read_failed_cold.includes('A.same(stdout, dict(status=value["status"], report=partial["fact"]') &&
       R.read_failed_cold.includes('set(error) == {"type", "message", "traceback"}') &&
       R.main.includes('complete_original_cold_failure=report.get("complete_original_cold_failure")'),
       "original whole failure report, stdout, stopped exit and complete exception fields bound before summary");
  const originalEmitter = await read(EM.original_file);
  need(functions(originalEmitter).emit_complete_or_index === EM.original_function &&
       E.emit_priority === EM.candidate_function &&
       equal(H.identity(EM.original_function),EM.original_identity) &&
       equal(H.identity(EM.candidate_function),EM.candidate_identity), "two complete emitter functions exact");
  let reconstructed = EM.original_function
    .replace("def emit_complete_or_index(directory,roles,output):","def emit_priority(E, directory, roles, output, priority):")
    .replace("    entries=[]\n","    assert type(priority) is tuple and len(set(priority)) == len(priority)\n    assert all(role in {name for name, _ in roles} for role in priority)\n    priority_order = {role: index for index, role in enumerate(priority)}\n    entries=[]\n")
    .replace(/\bread_complete\(/g,"E.read_complete(").replace(/\bpacket\(/g,"E.packet(").replace(/\bLIMIT\b/g,"E.LIMIT")
    .replace('    # Reserve every complete index first; smaller complete reports get payload priority.\n    candidates=sorted((row for row in entries if row["complete"] is not None),\n                      key=lambda row:(len(row["complete"])-len(row["index"]),row["role"]))\n',
      '    # Reserve every full index, then select complete diagnostic originals before size-ranked peers.\n    candidates=sorted((row for row in entries if row["complete"] is not None),\n                      key=lambda row:(0 if row["role"] in priority_order else 1,\n                          priority_order.get(row["role"], 0),\n                          len(row["complete"])-len(row["index"]), row["role"]))\n');
  need(reconstructed === EM.candidate_function, "whole original framing/read/index/budget function changes only explicit priority routing");
  need(E.priority_source_controls.includes('legacy["entries"][0]["mode"] == "index-only"') &&
       E.priority_source_controls.includes('current["entries"][0]["mode"] == "complete"') &&
       E.priority_source_controls.includes('whole == data[role]') &&
       E.priority_source_controls.includes('len(controls) == 6'),
       "six actual CPython emitter controls retain complete decode, all indexes and bounded output");
  const W = parsed.workflow_input, OW = previousJSON.workflow_input, J = parsed.cold_input;
  const core = JSON.parse(await read(D.unchanged_core_input));
  const sourceW = JSON.parse(await read(D.unchanged_source_workflow_input));
  function census(value, count, python, bytes, label) {
    const names = value.files.map(p=>p.path);
    need(names.length === new Set(names).size && equal(names,[...names].sort()),
         label + " unique Python-compatible ordered paths");
    need(names.length === value.file_count && names.length === count &&
         names.filter(p=>p.endsWith(".py")).length === value.python_count &&
         value.python_count === python && value.files.reduce((n,p)=>n+p.bytes,0) === value.full_file_bytes &&
         value.full_file_bytes === bytes, label + " whole population and every byte");
    return Object.fromEntries(value.files.map(p=>[p.path,p]));
  }
  const WM = census(W,267,139,15388200,"final workflow");
  const JM = census(J,263,136,15245117,"final cold input");
  for (const pin of W.files) await read(pin);
  for (const [name,pin] of Object.entries(JM)) need(equal(WM[name],pin),"same exact cold dependency in W " + name);
  for (const pin of sourceW.files) need(equal(WM[pin.path],pin),"all original SOURCE dependency unchanged " + pin.path);
  for (const pin of core.files) need(equal(WM[pin.path],pin),"all original union core dependency unchanged " + pin.path);
  for (const [name,pin] of Object.entries(W.programs)) need(equal(WM[pin.path],pin),"whole program mapping " + name);
  for (const [name,pin] of Object.entries(J.programs)) need(equal(JM[pin.path],pin),"whole cold program mapping " + name);
  need(equal(W.cold_input,D.json_routes.find(r=>r.role==="cold_input").after) &&
       equal(WM[W.cold_input.path],W.cold_input), "whole new cold input identity propagated twice");
  need(equal(W.console.roles,OW.console.roles) && W.console.roles.length === 50 &&
       equal(W.console.roles,D.console.final_roles), "all original fifty output roles and order unchanged");
  need(equal(W.console.complete_payload_priority_roles,["cold-qualification-summary","cold-report",
       "cold-process-json","cold-process-stdout"]) && W.console.one_shared_budget_bytes === 2097152,
       "one original 2MiB budget with four explicit complete-file priorities");
  need(equal(W.deadlines_seconds,OW.deadlines_seconds) && equal(W.budgets,OW.budgets) &&
       equal(W.retained_files,OW.retained_files) && equal(W.execution,OW.execution) &&
       J.builder_seconds === 330 && J.tool_seconds === 120 && J.processes_each === 53 &&
       J.products_each === 56 && J.cold_count === 2 && J.unchanged_object_count === 48 &&
       J.external_source_call_sites === 22179 && J.complete_report_bytes === 64*1048576 &&
       J.process_receipt_bytes === 4*1048576, "all original phase/tool/whole report/receipt/product/source limits");
  const preflight = await read(D.unchanged_preflight);
  need(equal(W.programs.syntax_preflight,D.unchanged_preflight) &&
       preflight.includes('total == value["full_file_bytes"]') &&
       preflight.includes('compiled == value["python_count"]') &&
       preflight.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),
       "unchanged actual preflight recomputes every new body and dynamic full-byte census");
  const wfRoute = D.code_routes.find(row=>row.role==="workflow");
  need(wfRoute.literal_edits.length === 1 && wfRoute.literal_edits[0].count === 3 &&
       wfRoute.literal_edits[0].after === D.json_routes.find(row=>row.role==="workflow_input").after.sha256,
       "whole YAML differs only in three external full W SHA256 literals");
  const blocks = [...files.workflow.matchAll(/sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)]
       .map(match=>match[1].trim().split("\n").map(line=>line.trim().slice(1)));
  const current = [...new Set([...W.files.map(p=>p.path),
    D.json_routes.find(row=>row.role==="workflow_input").after.path,wfRoute.after.path])].sort();
  need(blocks.length === 2 && equal(blocks[0],current) &&
       equal(blocks[1],W.retained_files.map(p=>p.path)) &&
       current.length === 269 && blocks[1].length === 68,
       "all269 current and68 original retained checkout paths exact");
  const evidence = JSON.parse(await read(D.actual_evidence));
  const actualInputs = await Promise.all(evidence.original_complete_sources.map(read));
  const actual = JSON.parse(actualInputs[3]), summary = JSON.parse(actualInputs[0]),
        process = JSON.parse(actualInputs[1]), stdout = JSON.parse(actualInputs[4]);
  const C = JSON.parse(await read(evidence.exact_source_contract));
  const MI = JSON.parse(await read(evidence.exact_metadata_input));
  const JI = JSON.parse(await read(evidence.exact_joint_input));
  const metadata = await read(evidence.exact_metadata_producer);
  const prefix = actual.build_client14+"/";
  const facts = Object.fromEntries(Object.entries(actual.complete_output_file_custody)
       .filter(([name])=>name.startsWith(prefix)).map(([name,row])=>[name.slice(prefix.length),row]));
  const actual14 = Object.fromEntries(Object.entries(facts).map(([name,row])=>[name,row.identity]));
  need(equal(facts,evidence.complete_actual_derived14_facts) && Object.keys(actual14).length === 14 &&
       equal(actual14,JI.expected_client14), "all fourteen actual physical module facts match exact derived contract");
  const differences = Object.keys(actual14).filter(name=>!equal(C.after_client14[name],
       {bytes:actual14[name].bytes,sha256:actual14[name].sha256})).sort();
  need(equal(differences,["heptatorch/__init__.py","heptatorch/_functional_binary.py","heptatorch/_tensor.py"]),
       "complete actual evidence proves precise three-module original-versus-derived mismatch");
  need(metadata.includes('actual_client = whole_tree(custody, client14, JI["expected_client14"])') &&
       metadata.includes('after_client14={name: identity(body) for name, body in actual_client.items()}') &&
       equal(MI.fixed.joint_input,evidence.exact_joint_input), "complete original metadata producer and fixed joint input are authoritative");
  need(summary.complete_same_job_SOURCE === true && summary.complete_same_job_two_cold === false &&
       summary.actual_HIA_compilation === false && process.started === true &&
       process.exit_code === 1 && process.elapsed_seconds === evidence.actual_run.cold_child_elapsed_seconds &&
       stdout.actual_HIA_compilation === false && stdout.report.bytes === 500722 &&
       evidence.failure_scope.original_inner_report_was_INDEX_ONLY === true &&
       evidence.failure_scope.original_inner_traceback_not_obtained === true,
       "original actual failure stage and unavailable inner traceback stated without reconstruction");
  const separate53 = await read(D.separate53_program_unchanged);
  const source53 = functions(separate53).source_state;
  need(source53.includes('candidate, client = repair / "candidate", scope / "recovered/hardsigmoid-client14"') &&
       source53.includes('A.whole_tree(custody, client, C["after_client14"])') &&
       !source53.includes('metadata["after_client14"]') &&
       !D.code_routes.some(row=>row.after.path===D.separate53_program_unchanged.path),
       "separate53 original recovered-client admission is different and unmodified");
  return {schema:"heptatorch.operator-union.client14-repair.hosted-review.v1",
    status:"PASS_COMPLETE_LITERAL_AND_INTERFACE_REVIEW_ONLY",derivation:DPin,
    checks:[...checks].sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0),check_count:checks.length,whole_read_count:whole.size,
    whole_read_bytes:[...whole.values()].reduce((n,row)=>n+row.identity.bytes,0),
    whole_read_inputs:[...whole.values()].map(row=>row.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),
    complete_old_new_programs_and_JSON_replayed:true,unchanged_complete_function_count:18,
    actual_original_module_difference: differences, source_control_populations:{client14:14,emitter:6},
    expected_runtime:{files:267,Python:139,bytes:15388200},
    expected_cold:{files:263,Python:136,bytes:15245117},
    expected_checkout:{current:269,retained:68},original50_roles_and_all_limits_preserved:true,
    actual_CPython_controls_executed:false,actual_new_HIA_compilation:false,
    actual_native_numeric_qualification:false,full_PyTorch_qualification:false,
    original_closed_log_or_artifact_re_requested:false};
}
