/* Exact workflow rendering from the whole unchanged Union cold template. */
async function renderBackwardInputsColdWorkflow(IO, templatePin, W, workflowPin, preflightPin, corePin, coreInputPin, oldInputPin, oldPreflightPin) {
  const old = await IO.read(templatePin);
  const P = "continuation/public_backward_inputs_v1/cold-workflow-v1/";
  const WF = ".github/workflows/hia-backward-inputs-two-cold.yml";
  let text = old;
  const triggerStart = text.indexOf("    paths:\n"), triggerEnd = text.indexOf("  workflow_dispatch:", triggerStart);
  if (triggerStart < 0 || triggerEnd < triggerStart) throw Error("whole trigger boundary");
  const triggers = [WF, corePin.path, coreInputPin.path, ...["cold-input.json","emit_outputs.py","qualify_two_cold.py","run_two_cold.py","source_phase.py","verify_python.py","workflow-input.json"].map(x => P + x)].sort();
  text = text.slice(0, triggerStart) + "    paths:\n" + triggers.map(x => "      - '" + x + "'\n").join("") + text.slice(triggerEnd);
  const marker = "          sparse-checkout: |\n";
  const cStart = text.indexOf(marker) + marker.length, cEnd = text.indexOf("      - name: Check out fixed versioned", cStart);
  if (cStart < marker.length || cEnd < cStart) throw Error("whole current checkout boundary");
  const checkout = [...W.files.map(p => p.path), workflowPin.path, WF].sort();
  if (new Set(checkout).size !== checkout.length) throw Error("unique complete current checkout");
  text = text.slice(0, cStart) + checkout.map(p => "            /" + p + "\n").join("") + text.slice(cEnd);
  return text.replaceAll("continuation/current_operator_union_v1/cold-workflow-v1/", P)
    .replaceAll("hia-current-operator-union-two-cold.yml", "hia-backward-inputs-two-cold.yml")
    .replaceAll("operator-union-cold", "backward-inputs-cold")
    .replaceAll("CURRENT_OPERATOR_UNION_COLD_SCOPE", "BACKWARD_INPUTS_COLD_SCOPE")
    .replaceAll(oldInputPin.sha256, workflowPin.sha256)
    .replaceAll(oldPreflightPin.sha256, preflightPin.sha256)
    .replace("name: HIA complete operator union SOURCE and two cold builds", "name: HIA backward inputs complete SOURCE and two cold builds")
    .replace("name: Complete final Union SOURCE and two fresh cold53 builds", "name: Complete backward inputs SOURCE and two fresh53-module builds")
    .replace("Recover original86, run600, read600, and supervise two cold53 builds", "Recover original86, run600, read600, and supervise two54-process cold builds")
    .replaceAll("complete-operator-union-two-cold-", "complete-backward-inputs-two-cold-")
    .replaceAll("union_scope", "inputs_cold_scope").replaceAll("union_code", "inputs_cold_code");
}
