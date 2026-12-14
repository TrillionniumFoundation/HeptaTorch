return function projectV2(parent, derivation, revision, originalProject, H) {
  const need = (ok, message) => { if (!ok) throw Error(message); };
  const equal = (a, b, message) => need(H.canonical(a) === H.canonical(b), message);
  const functions = raw => {
    const order = [], bodies = {};
    for (const m of raw.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)) {
      need(!Object.hasOwn(bodies, m[1]), "duplicate complete function " + m[1]);
      order.push(m[1]); bodies[m[1]] = m[0];
    }
    return {order, bodies};
  };
  const original = originalProject(parent, derivation, H);
  equal(H.pin(original.candidate), revision.before, "exact original full source");
  need(revision.complete_unique_edits.length === 7, "exactly seven separator edits");
  let candidate = original.candidate;
  const names = new Set();
  for (const e of revision.complete_unique_edits) {
    need(!names.has(e.function), "unique separator function"); names.add(e.function);
    need(e.before === "\n" + e.after && e.after.startsWith("fn " + e.function + "("),
         "one leading LF and complete named function");
    need(candidate.split(e.before).length === 2, "unique whole source edit");
    candidate = candidate.replace(e.before, e.after);
  }
  equal(H.pin(candidate), revision.after, "exact corrected full source");
  need(H.utf8(original.candidate).length - H.utf8(candidate).length === 7,
       "exactly seven bytes removed");
  let recovered = candidate;
  for (const e of revision.complete_unique_edits.slice().reverse()) {
    need(recovered.split(e.after).length === 2, "unique whole source inverse");
    recovered = recovered.replace(e.after, e.before);
  }
  need(recovered === original.candidate, "whole original source recovered");
  const before = functions(original.candidate), after = functions(candidate);
  need(before.order.length === 1572 && after.order.length === 1572, "all complete functions");
  equal(before.order, after.order, "entire function order unchanged");
  for (const name of before.order) need(before.bodies[name] === after.bodies[name],
                                       "complete function body unchanged: " + name);
  return {
    candidate,
    report: {
      schema: "heptatorch.transpose-copy168.complete-source-revision.v2",
      status: "PASS_COMPLETE_SOURCE_RECONSTRUCTION_ONLY",
      parent: H.pin(parent), original: H.pin(original.candidate), candidate: H.pin(candidate),
      deleted_separator_LF_bytes: 7, unchanged_complete_functions: 1572,
      changed_complete_functions: 0, function_order_unchanged: true,
      original_source_recovered: true,
      original_derivation_report: original.report,
      formal_Python_SOURCE_executed: false, native_compiler_executed: false,
      HIA_executed: false, qualification_transferred: false
    }
  };
};
