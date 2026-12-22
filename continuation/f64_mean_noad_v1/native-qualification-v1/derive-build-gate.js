async function deriveF64MeanBuildGate(I, readWhole, H) {
  const checks = [];
  function need(ok, label, observed) {
    if (!ok) throw Error(label);
    checks.push({name: label, status: "PASS", observed});
  }
  function equalIdentity(raw, pin) {
    const actual = H.identity(raw);
    return ["blob_sha", "bytes", "sha256"].every(k => actual[k] === pin[k]);
  }
  function count(raw, part) { return raw.split(part).length - 1; }
  function functions(raw) {
    const rows = Array.from(raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm));
    return Object.fromEntries(rows.map((x, i) => [x[1], raw.slice(x.index,
      i + 1 < rows.length ? rows[i + 1].index : raw.length).replace(/\n+$/, "\n")]));
  }
  need(I.schema === "heptatorch.f64.mean-noad.build-gate-derivation-input.v1",
       "fixed derivation schema");
  const original = await readWhole(I.before);
  const build = await readWhole(I.actual_build);
  const program = await readWhole(I.derivation_program);
  need(equalIdentity(original, I.before), "complete original gate three identities");
  need(equalIdentity(build, I.actual_build), "complete actual build three identities");
  need(equalIdentity(program, I.derivation_program), "complete saved constructor three identities");
  need(H.utf8(original).length === original.length, "original exact ASCII byte offsets");
  need(I.edits.length === 11, "only eleven declared scope and population edits");
  let current = original;
  const edits = [];
  for (const edit of I.edits) {
    need(edit.expected_occurrences === 1 && edit.before.length > 0
      && count(current, edit.before) === 1, "unique complete before literal: " + edit.name);
    const offset = current.indexOf(edit.before);
    const prior = current;
    current = current.slice(0, offset) + edit.after + current.slice(offset + edit.before.length);
    need(current.slice(offset, offset + edit.after.length) === edit.after,
         "complete after literal: " + edit.name);
    need(current.slice(0, offset) + edit.before + current.slice(offset + edit.after.length) === prior,
         "complete local inverse: " + edit.name);
    edits.push({...edit, offset_in_current_before_bytes: offset,
      complete_before_identity: H.identity(prior), complete_after_identity: H.identity(current)});
  }
  need(equalIdentity(current, I.expected_after), "entire final gate three identities");
  let inverse = current;
  for (const edit of [...edits].reverse()) {
    const at = edit.offset_in_current_before_bytes;
    need(inverse.slice(at, at + edit.after.length) === edit.after,
         "exact reverse span: " + edit.name);
    inverse = inverse.slice(0, at) + edit.before + inverse.slice(at + edit.after.length);
  }
  need(inverse === original, "entire inverse equals entire original gate");
  const oldFunctions = functions(original), newFunctions = functions(current);
  need(JSON.stringify(Object.keys(oldFunctions)) === JSON.stringify(Object.keys(newFunctions)),
       "same complete original function roster");
  const unchanged = [];
  for (const name of Object.keys(oldFunctions)) {
    if (["need", "validate_build_directory", "main"].includes(name)) continue;
    need(oldFunctions[name] === newFunctions[name], "unchanged complete function: " + name);
    unchanged.push({name, identity: H.identity(oldFunctions[name])});
  }
  need(current.includes('choices=("build",)') && current.includes("budget=1800"),
       "original build-only phase and1800-second budget");
  need(current.includes('result["actual_cold_processes"]==130')
       && current.includes('len(result["private_probe_preparation_processes"])==2')
       && current.includes('built["functions"]==4011')
       && current.includes('built["units_planned"]==64')
       && current.includes('len(built["processes"])==65'),
       "two complete64-unit cold builds and original Owner preparation populations");
  need(build.includes('schema="heptatorch.f64.mean-noad.actual-build.v1"')
       && build.includes('status="PASS_F64_MEAN_NOAD_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"')
       && build.includes('report["functions"] == 4011'),
       "actual build schema status and function count join");
  need(build.includes('relocations == 31819 < 32768')
       && build.includes('== 31812 < 32768')
       && build.includes('budget["required_stack_bytes"] <= 8388608')
       && build.includes('image[:6] == b"\\x7fELF\\x02\\x01"'),
       "actual producer retains original strict ELF and stack predicates");
  need(current.includes('outer["candidate_application_executed"]=False')
       && current.includes('outer["native_fixture_qualification_granted"]=False')
       && current.includes('report["actual_native"]=False'),
       "build gate grants no actual Tensor or numeric qualification");
  return {
    schema: "heptatorch.f64.mean-noad.build-gate-complete-forward-inverse.v1",
    status: "PASS_SOURCE_DERIVATION_ONLY",
    complete_checks: checks.length, checks,
    before: {pin: I.before, complete_utf8: original},
    after: {pin: I.expected_after, complete_utf8: current},
    complete_inverse_utf8: inverse, literal_edits: edits,
    unchanged_complete_functions: unchanged,
    actual_build_interface_source: I.actual_build,
    phase: "build", timeout_seconds: 1800,
    actual_CPython: false, HIA_compiler_executed: false,
    actual_native: false, actual_Torch: false,
    native_numeric_qualification_granted: false,
    actual_paired_qualification_owner: "separate fixed driver.collect; not this build-only gate"
  };
}
