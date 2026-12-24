/* Exact existing53-module workflow successor; paths and fixed identities only. */
async function renderInputsDTypeFixtureWorkflow(IO, templatePin, W, inputPin, preflightPin, oldInputPin, oldPreflightPin) {
  const old = await IO.read(templatePin);
  const P = "continuation/public_backward_inputs_v1/dtype-fixture-repair-v1/";
  const CP = "continuation/public_backward_inputs_v1/dtype-fixture-repair-v1/cold-workflow-v1/";
  const OP = "continuation/public_backward_inputs_v1/cold-workflow-v1/";
  const WF = ".github/workflows/hia-backward-inputs-two-cold.yml";
  let result = old;
  const start = result.indexOf("    paths:\n"), end = result.indexOf("  workflow_dispatch:", start);
  if (start < 0 || end < start) throw Error("complete original trigger boundary");
  const triggers = [WF, P + "apply_repair.py", P + "input.json", ...["cold-input.json", "emit_outputs.py", "qualify_two_cold.py", "run_two_cold.py", "source_phase.py", "verify_python.py", "workflow-input.json"].map(n => CP + n)].sort();
  result = result.slice(0,start) + "    paths:\n" + triggers.map(p => "      - '" + p + "'\n").join("") + result.slice(end);
  const marker = "          sparse-checkout: |\n", s = result.indexOf(marker) + marker.length;
  const e = result.indexOf("      - name: Check out fixed versioned", s);
  if (s < marker.length || e < s) throw Error("complete original current checkout boundary");
  const checkout = [...W.files.map(p => p.path), inputPin.path, WF].sort();
  if (new Set(checkout).size !== checkout.length || checkout.length !== 168) throw Error("complete166 plus input and workflow");
  result = result.slice(0,s) + checkout.map(p => "            /" + p + "\n").join("") + result.slice(e);
  result = result.split(OP).join(CP);
  for (const [before, after, count] of [[oldInputPin.sha256,inputPin.sha256,3],[oldPreflightPin.sha256,preflightPin.sha256,1]]) {
    if (result.split(before).length - 1 !== count) throw Error("all exact fixed workflow SHA sites");
    result = result.split(before).join(after);
  }
  return result;
}
