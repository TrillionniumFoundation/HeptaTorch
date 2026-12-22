"use strict";
function deriveStrictEntryParameterPrepares(I, B, H) {
  const checks = [];
  function need(ok, name) {
    if (!ok) throw Error(name);
    checks.push({name, status:"PASS"});
  }
  function whole(pin) {
    const raw = B[pin.blob_sha];
    need(typeof raw === "string", "whole input " + pin.path);
    const observed = H.identity(raw);
    need(["blob_sha","bytes","sha256"].every(k => observed[k] === pin[k]),
         "complete identity " + pin.path);
    return raw;
  }
  need(I.schema === "heptatorch.nested.entry-parameters.prepare-input.v1",
       "fixed input schema");
  need(I.prepares.length === 4 && new Set(I.prepares.map(p => p.path)).size === 4,
       "four distinct existing prepare paths");
  const inserted = whole(I.insertion);
  const anchor = "                structural.check_function(name, body)\n";
  need(inserted.startsWith("                _function_header = B.HEADER.match(body)\n")
       && inserted.endsWith('                       + scope + "." + name)\n'),
       "exact complete authored insertion envelope");
  const rows = I.prepares.map(before => {
    const raw = whole(before);
    need(raw.split(anchor).length === 2, "one original structural loop " + before.path);
    need(!raw.includes(inserted), "entry check is new " + before.path);
    const offset = raw.indexOf(anchor) + anchor.length;
    need(H.utf8(raw.slice(0,offset)).length === offset,
         "ASCII exact insertion offset " + before.path);
    const afterRaw = raw.slice(0,offset) + inserted + raw.slice(offset);
    const after = {path:before.path, ...H.identity(afterRaw)};
    need(afterRaw.slice(offset,offset+inserted.length) === inserted,
         "complete exact insertion " + before.path);
    const inverse = afterRaw.slice(0,offset) + afterRaw.slice(offset+inserted.length);
    need(inverse === raw, "entire prepare inverse " + before.path);
    need(afterRaw.replace(inserted,"") === raw,
         "all original bytes remain in order " + before.path);
    need(afterRaw.split(anchor).length === 2,
         "original structural guard retained " + before.path);
    need(raw.includes('typed = module(_typed_successor_pin, "nested_fixed_population_typed_calls")')
         && afterRaw.includes('typed = module(_typed_successor_pin, "nested_fixed_population_typed_calls")'),
         "original strict typed successor loader retained " + before.path);
    return {before,after,literal_edits:[{offset_before_bytes:offset,
        before:"",after:inserted}],complete_before_utf8:raw,
        complete_after_utf8:afterRaw,complete_inverse_utf8:inverse,
        only_change:"Add exact complete fn-header/selected-entry parameter equality after the original structure check.",
        original_guards_and_counts_unchanged:true};
  });
  return {schema:"heptatorch.nested.entry-parameters.complete-prepare-return.v1",
    status:"PASS_COMPLETE_FOUR_PREPARE_FORWARD_INVERSE",
    source_only:true,actual_CPython:false,actual_HIA_compiler:false,
    actual_native:false,actual_Torch:false,
    checked:checks.length,complete_checks:checks,
    production_role_count:4,rows,
    qualification:"Original compiler defect is checked before cold compilation; execution remains pending.",
    scope:"No HIA, fixture, workflow, source graph, typed limits or numerical population changes."};
}
