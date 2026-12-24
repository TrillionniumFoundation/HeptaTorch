/* Exact whole-template rendering; no workflow dispatch or repository ref mutation. */
async function renderBackwardInputsNativeWorkflow(IO, templatePin, W, workflowInputPin, oldInputPin, oldPreflightPin) {
  const original = await IO.read(templatePin);
  const P = "continuation/public_backward_inputs_v1/native-dtype-fixture-repair-v1/";
  const WF = ".github/workflows/hia-public-backward-inputs-native.yml";
  let body = original;
  const edits = [
    ["continuation/public_backward_inputs_v1/cold-workflow-v1/", P],
    ["hia-backward-inputs-two-cold.yml", "hia-public-backward-inputs-native.yml"],
    ["backward-inputs-cold", "backward-inputs-native"],
    ["BACKWARD_INPUTS_COLD_SCOPE", "BACKWARD_INPUTS_NATIVE_SCOPE"],
    [oldInputPin.sha256, workflowInputPin.sha256],
    [oldPreflightPin.sha256, W.programs.syntax_preflight.sha256],
    ["name: HIA backward inputs complete SOURCE and two cold builds",
     "name: HIA public backward inputs and retained None complete native gates"],
    ["name: Complete backward inputs SOURCE and two fresh53-module builds",
     "name: Complete SOURCE two cold53 builds and both public backward families"],
    ["timeout-minutes: 110", "timeout-minutes: 360"],
    ["timeout-minutes: 100", "timeout-minutes: 350"],
    ["Recover original86, run600, read600, and supervise two54-process cold builds",
     "Complete SOURCE two cold53 builds fixed references and independent public phases"],
    ["run_two_cold.py", "run_native.py"],
    ["complete-backward-inputs-two-cold-", "complete-backward-inputs-native-"],
    ["inputs_cold_scope", "inputs_native_scope"],
    ["inputs_cold_code", "inputs_native_code"],
  ];
  for (const [before,after] of edits) {
    if (!body.includes(before)) throw Error("missing exact template literal: " + before);
    body = body.split(before).join(after);
  }
  const start = body.indexOf("    paths:\n");
  const end = body.indexOf("  workflow_dispatch:", start);
  if (start < 0 || end < start) throw Error("complete original trigger block");
  const triggers = [WF, W.core_program.path, W.core_input.path, W.native_program.path,
    W.native_input.path, ...["cold-input.json", "emit_outputs.py", "emit_complete_outputs.py",
      "qualify_two_cold.py", "run_native.py", "source_phase.py", "verify_python.py",
      "workflow-input.json"].map(name => P + name)].sort();
  if (new Set(triggers).size !== triggers.length) throw Error("unique trigger paths");
  body = body.slice(0,start) + "    paths:\n" + triggers.map(path => "      - '" + path + "'\n").join("") + body.slice(end);
  const marker = "          sparse-checkout: |\n";
  const a = body.indexOf(marker) + marker.length;
  const b = body.indexOf("      - name: Check out fixed versioned", a);
  if (a < marker.length || b < a) throw Error("complete current checkout block");
  const paths = [...W.files.map(pin => pin.path), workflowInputPin.path, WF].sort();
  if (paths.length !== W.file_count + 2 || new Set(paths).size !== paths.length)
    throw Error("exact complete current checkout");
  body = body.slice(0,a) + paths.map(path => "            /" + path + "\n").join("") + body.slice(b);
  return body;
}
