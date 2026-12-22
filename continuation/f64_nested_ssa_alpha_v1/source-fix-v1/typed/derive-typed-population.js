function deriveFixedNestedTypedPopulation(I, B, H) {
  const checks = [];
  function need(ok, label) { if (!ok) throw new Error(label); checks.push(label); }
  function read(pin) {
    const raw = B[pin.blob_sha];
    need(typeof raw === "string", "whole input body " + pin.path);
    const got = H.identity(raw);
    need(["blob_sha","bytes","sha256"].every(k => got[k] === pin[k]), "whole input identity " + pin.path);
    return raw;
  }
  function exact(raw, before, after) {
    need(raw.split(before).length === 2, "one exact complete source edit");
    const position = raw.indexOf(before);
    const value = raw.slice(0, position) + after + raw.slice(position + before.length);
    const restored = value.slice(0, position) + before + value.slice(position + after.length);
    need(restored === raw, "complete source inverse");
    return { value, restored, edit: { before, after, occurrences: 1,
      offset_in_current_before_bytes: H.utf8(raw.slice(0, position)).length,
      offset_in_current_after_bytes: H.utf8(value.slice(0, position)).length } };
  }
  need(I.schema === "heptatorch.nested.fixed-typed-population-input.v1", "fixed input schema");
  const original = read(I.original_typed);
  const oldLine = '    need(len(done) == 4033, "all4005+18+10 complete scoped functions")\n';
  const typed = {}, outputs = [], inverses = [];
  for (const row of I.typed_populations) {
    need((row.core === 4007 && row.scoped === 4035) || (row.core === 4009 && row.scoped === 4037),
         "only the two exact fixed populations");
    const newLine = '    need(len(done) == ' + row.scoped + ', "all' + row.core + '+18+10 complete scoped functions")\n';
    const changed = exact(original, oldLine, newLine);
    need(!changed.value.includes(oldLine) && !original.includes(newLine), "unique population guard substitution");
    const pin = { path: row.path, ...H.identity(changed.value) };
    typed[row.core] = { pin, oldLine, newLine };
    outputs.push({ role: "typed_" + row.core, path: row.path, before: null, after: pin,
                   complete_UTF8: changed.value });
    inverses.push({ role: "typed_" + row.core, original: I.original_typed, after: pin,
      exact_edit: changed.edit, complete_before_UTF8: original,
      complete_after_UTF8: changed.value, complete_restored_UTF8: changed.restored });
  }
  const oldLoad = '        typed = module(S["typed_calls"], "nested_original_typed_calls")\n';
  for (const row of I.prepares) {
    const before = read(row.before), t = typed[row.core];
    need(t && !before.includes("_typed_successor_pin"), "fixed population and fresh local identifiers");
    const inserted = [
      "        _typed_original_pin = " + JSON.stringify(I.original_typed),
      "        _typed_successor_pin = " + JSON.stringify(t.pin),
      '        C.need(S["typed_calls"] == _typed_original_pin',
      '               and I["dependencies"]["candidate_typed_calls"] == _typed_successor_pin,',
      '               "exact original and explicit candidate typed-call module identities")',
      '        _typed_original_raw = bind(_typed_original_pin)',
      '        _typed_successor_raw = bind(_typed_successor_pin)',
      '        _typed_population_before = ' + JSON.stringify(t.oldLine) + '.encode("ascii")',
      '        _typed_population_after = ' + JSON.stringify(t.newLine) + '.encode("ascii")',
      '        C.need(_typed_original_raw.count(_typed_population_before) == 1',
      '               and _typed_successor_raw.count(_typed_population_after) == 1',
      '               and _typed_population_after not in _typed_original_raw',
      '               and _typed_population_before not in _typed_successor_raw,',
      '               "one exact complete typed-call population literal")',
      '        C.need(_typed_original_raw.replace(_typed_population_before, _typed_population_after, 1)',
      '                   == _typed_successor_raw',
      '               and _typed_successor_raw.replace(_typed_population_after, _typed_population_before, 1)',
      '                   == _typed_original_raw,',
      '               "whole typed-call checker forward and inverse preserve all original ABI and DAG predicates")',
      '        typed = module(_typed_successor_pin, "nested_fixed_population_typed_calls")',
      ""
    ].join("\n");
    const changed = exact(before, oldLoad, inserted);
    need(changed.value.includes("len(candidate_definitions) == " + row.core) &&
         changed.value.includes("len(structure_rows) == len(calls) == " + row.scoped),
         "original exact structural and typed population predicates retained");
    const pin = { path: row.before.path, ...H.identity(changed.value) };
    outputs.push({ role: row.role, path: pin.path, before: row.before, after: pin,
      complete_UTF8: changed.value, required_fixture_dependency: { key: "candidate_typed_calls", pin: t.pin } });
    inverses.push({ role: row.role, before: row.before, after: pin, exact_edit: changed.edit,
      complete_before_UTF8: before, complete_after_UTF8: changed.value,
      complete_restored_UTF8: changed.restored });
  }
  need(outputs.length === 6 && inverses.length === 6, "all two typed and four prepare outputs");
  return { schema: "heptatorch.nested.fixed-typed-population-complete-return.v1",
    outputs, inverses, checks, check_count: checks.length,
    original_call_ABI_type_DAG_SSA_predicates_preserved: true,
    original_current_SOURCE_typed_module_unchanged: true,
    HIA_units_fixtures_and_workflows_changed_by_this_derivation: false,
    actual_CPython: false, actual_native: false, actual_Torch: false };
}
