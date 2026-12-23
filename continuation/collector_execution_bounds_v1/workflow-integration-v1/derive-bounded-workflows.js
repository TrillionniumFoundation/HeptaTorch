async function deriveBoundedCollectorWorkflows(I, B, H) {
  const checks = [];
  function need(test, label, detail) {
    checks.push({name: label, passed: !!test, detail: detail === undefined ? null : detail});
    if (!test) throw new Error(label);
  }
  function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
  function count(raw, part) { return raw.split(part).length - 1; }
  function pin(raw, expected, label) {
    const p = H.identity(raw);
    need(p.blob_sha === expected.blob_sha && p.bytes === expected.bytes &&
         p.sha256 === expected.sha256, label, p);
    return p;
  }
  function splitSteps(raw) {
    const matches = [...raw.matchAll(/^      - name: [^\n]+\n/gm)];
    return matches.map((m, index) => ({
      index, name: m[0].slice("      - name: ".length).trim(),
      start: m.index,
      text: raw.slice(m.index, index + 1 < matches.length ? matches[index + 1].index : raw.length)
    }));
  }
  function apply(raw, before, after, label, edits) {
    need(before.length > 0 && count(raw, before) === 1, label + ": unique complete before");
    const at = raw.indexOf(before), byteOffset = H.utf8(raw.slice(0, at)).length;
    edits.push({label, offset_in_current_before_bytes: byteOffset,
      before, after, before_identity: H.identity(before), after_identity: H.identity(after)});
    return raw.slice(0, at) + after + raw.slice(at + before.length);
  }
  function inverse(raw, edits, label) {
    let result = raw;
    for (const e of [...edits].reverse()) {
      const bytes = H.utf8(result);
      const prefix = result.slice(0, e.offset_in_current_before_bytes);
      need(H.utf8(prefix).length === e.offset_in_current_before_bytes, label + ": ASCII inverse offset");
      need(prefix.length === e.offset_in_current_before_bytes, label + ": ASCII preceding source");
      need(result.slice(prefix.length, prefix.length + e.after.length) === e.after,
           label + ": exact inverse slice " + e.label);
      result = prefix + e.before + result.slice(prefix.length + e.after.length);
      need(bytes.length >= e.offset_in_current_before_bytes, label + ": inverse bound");
    }
    return result;
  }
  need(I.schema === "heptatorch.collector-bounds.workflow-derivation-input.v1", "fixed input schema");
  need(Number.isInteger(I.expected_workflow_count) && I.expected_workflow_count > 0 &&
       I.workflows.length === I.expected_workflow_count &&
       new Set(I.workflows.map(r => r.before.path)).size === I.expected_workflow_count,
       "complete declared unique existing workflows");
  need(I.budgets.collector_seconds === 3600 && I.budgets.cleanup_seconds === 30 &&
       I.budgets.seal_seconds === 60 && I.budgets.post_validation_seconds === 300 &&
       I.budgets.post_validation_kill_after_seconds === 30 && I.budgets.step_minutes === 75,
       "explicit fixed layered deadlines");
  need(3600 + 30 + 60 + 300 + 30 < 75 * 60, "bounded layers fit actual step budget");
  const outerRaw = await B(I.outer.program);
  const outerInputRaw = await B(I.outer.input);
  pin(outerRaw, I.outer.program, "outer program complete identity");
  pin(outerInputRaw, I.outer.input, "outer fixed input complete identity");
  const runtimeInput=JSON.parse(outerInputRaw);
  need(runtimeInput.schema==="heptatorch.collector.outer-supervision.fixed-input.v1"&&
    same(runtimeInput.wrapper,I.outer.program)&&
    same(runtimeInput.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),
    "complete actual outer runtime input and budgets");
  need(runtimeInput.claim_boundary.original_predicates_unchanged===true&&
    same(runtimeInput.claim_boundary.original_child_timeouts_seconds,[600,600,600]),
    "original child budgets and predicates remain explicit");
  for(const row of I.workflows){
    const matches=runtimeInput.collectors.filter(p=>p.driver.path===row.driver.path);
    need(matches.length===1&&same(matches[0].driver,row.driver)&&same(matches[0].fixture,row.fixture),
      row.key+": actual outer runtime binding joins unchanged driver and fixture");
    need(matches[0].fixture_argument===row.fixture_argument&&
      matches[0].fixture_path_argument===row.fixture_path_argument,
      row.key+": actual original fixture CLI protocol");
  }
  const output = [];
  for (const row of I.workflows) {
    const beforeRaw = await B(row.before);
    pin(beforeRaw, row.before, row.key + ": workflow complete identity");
    const driverRaw = await B(row.driver), fixtureRaw = await B(row.fixture);
    pin(driverRaw, row.driver, row.key + ": unchanged complete collector");
    pin(fixtureRaw, row.fixture, row.key + ": unchanged complete fixture");
    need(!/[^\x00-\x7f]/.test(beforeRaw), row.key + ": ASCII complete workflow byte offsets");
    const oldSteps = splitSteps(beforeRaw);
    need(Number.isInteger(row.original_step_count) && oldSteps.length === row.original_step_count &&
         row.actual_step_index === oldSteps.length - 4,
         row.key + ": original steps and exact actual boundary");
    const actual = oldSteps[row.actual_step_index].text;
    const idLine = "        id: " + row.actual_step_id + "\n";
    const postLine = "          python3.12 -I -S -B - <<'PY'\n";
    const collectorLine = "          python3.12 -I -S -B " + row.driver.path + " collect \\\n";
    const pipeTail = " \\\n            2>&1 | tee \"$" + row.scope + "/qualification.console\"\n";
    need(actual.includes("        working-directory: .frontend\n"), row.key + ": actual original cwd");
    need(count(actual, idLine) === 1 && count(actual, postLine) === 1 &&
         count(actual, collectorLine) === 1, row.key + ": exact original CLI boundaries");
    const cstart = actual.indexOf(collectorLine), pstart = actual.indexOf(postLine);
    need(cstart < pstart, row.key + ": collector precedes original post validation");
    const oldCommand = actual.slice(cstart, pstart);
    need(oldCommand.endsWith(pipeTail), row.key + ": original complete tee tail");
    const argvSource = oldCommand.slice(0, -pipeTail.length) + "\n";
    need(argvSource.includes('--output "$' + row.scope + '/qualification"\n'),
         row.key + ": original fresh qualification output");
    const end = actual.indexOf("          PY\n", pstart);
    need(end >= pstart && actual.slice(end + "          PY\n".length).trim() === "",
         row.key + ": complete sole original post-validation heredoc");
    const originalPostBody = actual.slice(pstart + postLine.length, end);
    const newCommand =
      "          python3.12 -I -S -B " + I.outer.program.path + " \\\n" +
      "            --repository \"$GITHUB_WORKSPACE/.frontend\" \\\n" +
      "            --input " + I.outer.input.path + " --input-sha256 " + I.outer.input.sha256 + " \\\n" +
      "            --output \"$" + row.scope + "/collector-supervision\" \\\n" +
      "            --cwd \"$GITHUB_WORKSPACE/.frontend\" \\\n" +
      "            -- " + argvSource.slice("          ".length);
    const postCommand =
      "          set +e\n" +
      "          timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B - \\\n" +
      "            >\"$" + row.scope + "/collector-supervision/post-validation.stdout\" \\\n" +
      "            2>\"$" + row.scope + "/collector-supervision/post-validation.stderr\" <<'PY'\n";
    const postTail =
      "          collector_post_exit=$?\n" +
      "          set -e\n" +
      "          collector_post_timeout=false\n" +
      "          collector_post_status=POST_VALIDATION_FAILED\n" +
      "          if [ \"$collector_post_exit\" -eq 0 ]; then\n" +
      "            collector_post_status=POST_VALIDATION_RETURNED_SUCCESS\n" +
      "          elif [ \"$collector_post_exit\" -eq 124 ]; then\n" +
      "            collector_post_timeout=true\n" +
      "            collector_post_status=POST_VALIDATION_TIMEOUT\n" +
      "          fi\n" +
      "          printf '{\"schema\":\"heptatorch.collector-bounds.post-validation.v1\",\"status\":\"%s\",\"exit_code\":%s,\"timeout_exit_124\":%s,\"deadline_seconds\":300,\"kill_after_seconds\":30,\"signal_137_is_not_classified_as_timeout\":true,\"original_validation_body_unchanged\":true}\\n' \\\n" +
      "            \"$collector_post_status\" \"$collector_post_exit\" \"$collector_post_timeout\" \\\n" +
      "            >\"$" + row.scope + "/collector-supervision/post-validation-status.json\"\n" +
      "          printf 'Original collector post-validation status: %s (exit %s)\\n' \"$collector_post_status\" \"$collector_post_exit\"\n" +
      "          exit \"$collector_post_exit\"\n";
    let newActual = actual.slice(0, cstart) + newCommand + postCommand +
      originalPostBody + "          PY\n" + postTail + actual.slice(end + "          PY\n".length);
    need(count(newActual, idLine) === 1, row.key + ": step id unchanged");
    newActual = newActual.replace(idLine, idLine + "        timeout-minutes: 75\n");
    const oldHashBlock =
      "          " + row.driver.sha256 + "  " + row.driver.path + "\n" +
      "          " + row.fixture.sha256 + "  " + row.fixture.path + "\n";
    need(count(newActual, oldHashBlock) === 1, row.key + ": original full fixed identities retained");
    const addedHashBlock =
      "          " + I.outer.program.sha256 + "  " + I.outer.program.path + "\n" +
      "          " + I.outer.input.sha256 + "  " + I.outer.input.path + "\n";
    newActual = newActual.replace(oldHashBlock, oldHashBlock + addedHashBlock);
    need(newActual.includes(originalPostBody), row.key + ": every original numeric assertion byte unchanged");
    need(newActual.includes("            -- " + argvSource.slice("          ".length)),
         row.key + ": all original collector argv preserved");
    need(!newActual.includes(" | tee "), row.key + ": collector terminal mirror removed");
    need(count(newActual, "        timeout-minutes: 75\n") === 1,
         row.key + ": independent actual step timeout");
    need(newActual.includes("          exit \"$collector_post_exit\"\n"),
         row.key + ": original post failure exit retained");
    const edits = [];
    const triggerAnchor = "      - " + row.before.path + "\n";
    let afterRaw = apply(beforeRaw, triggerAnchor, triggerAnchor +
       "      - " + I.outer.program.path + "\n" +
       "      - " + I.outer.input.path + "\n", row.key + ": two exact runtime input triggers", edits);
    afterRaw = apply(afterRaw, actual, newActual, row.key + ": bounded actual collector and unchanged assertions", edits);
    const newSteps = splitSteps(afterRaw);
    need(newSteps.length === row.original_step_count, row.key + ": exact original step population");
    for (let j = 0; j < oldSteps.length; ++j) {
      if (j !== row.actual_step_index)
        need(oldSteps[j].text === newSteps[j].text, row.key + ": complete original step " + j);
      else
        need(oldSteps[j].name === newSteps[j].name, row.key + ": actual step display unchanged");
    }
    const frontendCheckout = newSteps.find(s => s.text.includes("          path: .frontend\n"));
    need(!!frontendCheckout && frontendCheckout.text.includes("            /continuation/\n") &&
      frontendCheckout.text.includes("          ref: " + "$" + "{{ github.sha }}\n"),
      row.key + ": current checkout already includes both new runtime inputs");
    for (const j of [row.actual_step_index+1,row.actual_step_index+2,row.actual_step_index+3])
      need(newSteps[j].text.includes("        if: always()\n"),
           row.key + ": original always evidence step " + j);
    need(newSteps[row.actual_step_index+1].text.includes("interface_scope") &&
      newSteps[row.actual_step_index+1].text.includes('requested.append("runner-temp/"+interface_scope.relative_to(runner).as_posix())'),
      row.key + ": original full scope includes sibling supervision outputs");
    need(count(afterRaw, "    timeout-minutes: 360\n") === 1,
         row.key + ": original job maximum retained");
    const restored = inverse(afterRaw, edits, row.key);
    need(restored === beforeRaw, row.key + ": whole exact workflow inverse");
    const afterPin = {path: row.before.path, ...H.identity(afterRaw)};
    output.push({
      key: row.key, before: row.before, after: afterPin, edits,
      complete_before: beforeRaw, complete_after: afterRaw, complete_inverse: restored,
      original_driver: row.driver, original_fixture: row.fixture,
      original_collector_argv_source: argvSource,
      complete_original_post_validation: originalPostBody,
      exact_original_step_count: row.original_step_count, exact_preserved_steps: row.original_step_count - 1,
      original_collector_and_fixture_bytes_changed: false,
      actual_CPython: false, actual_native: false, actual_Torch: false
    });
  }
  return {
    schema: "heptatorch.collector-bounds.complete-workflow-derivation.v1",
    status: "PASS_FINITE_COMPLETE_WORKFLOW_FORWARD_INVERSE_SOURCE_ONLY",
    input_schema: I.schema, outer: I.outer, budgets: I.budgets,
    original_cancellation_cause_claimed: false,
    production_changed_workflows: I.expected_workflow_count, original_collectors_changed: 0,
    original_fixtures_changed: 0, outputs: output,
    checks, complete_checks: checks.length,
    actual_CPython: false, actual_native: false, actual_Torch: false
  };
}