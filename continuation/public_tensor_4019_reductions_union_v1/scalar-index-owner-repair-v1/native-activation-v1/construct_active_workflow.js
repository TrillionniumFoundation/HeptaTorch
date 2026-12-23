function buildOwnerActiveNativeWorkflow(parent, I, H) {
  function need(v, message) { if (!v) throw Error(message); }
  function identityEqual(raw, p) { const got = H.identity(raw); return ["blob_sha", "bytes", "sha256"].every(k => got[k] === p[k]); }
  need(identityEqual(parent, I.parent_workflow), "complete immutable HELD workflow");
  const matches = [...parent.matchAll(/^      - name: ([^\n]+)/gm)];
  const rows = matches.map((m, i) => ({name:m[1], raw:parent.slice(m.index, i+1<matches.length ? matches[i+1].index : parent.length)}));
  need(rows.length === 65, "all original current workflow steps");
  const pairs = [];
  const oldOn = parent.slice(parent.indexOf("on:\n"), parent.indexOf("\npermissions:\n"));
  const on = "on:\n  push:\n    branches: [hia/continuation-20261215]\n    paths:\n      - " + I.workflow_path + "\n      - " + I.activation_input.path + "\n  workflow_dispatch:\n";
  pairs.push(["explicit narrowly scoped ACTIVE push and manual entry", oldOn, on]);
  pairs.push(["separate non-cancelling ACTIVE concurrency", "  group: hia-public4019-owner-repair-native-${{ github.ref }}", "  group: hia-public4019-owner-repair-native-active-${{ github.ref }}"]);
  let checkout = rows[5].raw;
  for (const path of I.workflow_inputs.concat([I.workflow_path])) {
    if (!checkout.includes("            /" + path + "\n")) checkout += "            /" + path + "\n";
  }
  pairs.push(["all full declared workflow sources in active checkout", rows[5].raw, checkout]);
  function bindings(raw, pairs) { for (const [before, after] of pairs) { need(raw.includes(before), "present exact binding " + before); raw = raw.split(before).join(after); } return raw; }
  pairs.push(["same whole two-checkout compiler with ACTIVE inventory", rows[9].raw, bindings(rows[9].raw, [[I.old_inventory.path,I.inventory.path],[I.old_inventory.sha256,I.inventory.sha256]])]);
  let admission = bindings(rows[10].raw, [
    ["Bind all six complete actual SOURCE parents while refusing this HELD activation", "Bind six whole actual SOURCE records and require fresh same-job gates"],
    [I.old_activation_program.path,I.activation_program.path],[I.old_activation_program.sha256,I.activation_program.sha256],
    [I.old_activation_input.path,I.activation_input.path],[I.old_activation_input.sha256,I.activation_input.sha256]]);
  pairs.push(["same strict six-parent activation with exact actual layout record", rows[10].raw, admission]);
  pairs.push(["archive complete ACTIVE inventory with unchanged PAX algorithm", rows[61].raw, bindings(rows[61].raw, [[I.old_inventory.path,I.inventory.path],[I.old_inventory.sha256,I.inventory.sha256]])]);
  let raw = parent; const edits = [];
  for (const [role,before,after] of pairs) {
    need(before !== after && before.length && after.length, "nonempty actual source edit");
    const at = raw.indexOf(before);
    need(at >= 0 && raw.indexOf(before,at+1)<0, "unique full before literal " + role);
    const offset = H.utf8(raw.slice(0,at)).length;
    edits.push({role,before,after,offset_in_current_before_bytes:offset,offset_in_current_after_bytes:offset});
    raw = raw.slice(0,at)+after+raw.slice(at+before.length);
  }
  let inverse = raw;
  for (const e of edits.slice().reverse()) {
    const at = inverse.indexOf(e.after);
    need(at >= 0 && inverse.indexOf(e.after,at+1)<0 && H.utf8(inverse.slice(0,at)).length === e.offset_in_current_after_bytes, "unique full inverse " + e.role);
    inverse = inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);
  }
  need(inverse === parent, "complete original HELD workflow restored");
  const changed = new Set([5,9,10,61]);
  const retained = rows.filter((r,i)=>!changed.has(i));
  need(retained.length === 61 && retained.every(r=>raw.includes(r.raw)), "all61 other whole steps");
  need(raw.slice(raw.indexOf("  transport_source:"),raw.indexOf("\n  native:")) === parent.slice(parent.indexOf("  transport_source:"),parent.indexOf("\n  native:")), "whole transport source gate");
  return {raw,edits,before:H.identity(parent),after:H.identity(raw),whole_forward_inverse:true,retained_steps:retained.map(r=>({name:r.name,...H.identity(r.raw)}))};
}
