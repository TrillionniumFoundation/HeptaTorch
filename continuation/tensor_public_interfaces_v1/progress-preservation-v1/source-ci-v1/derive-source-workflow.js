async function derivePublic11ProgressSourceCI(I, readWhole, H) {
  const checks = [];
  function need(ok, name) { if (!ok) throw new Error(name); checks.push(name); }
  function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
  function pin(raw, expected) {
    const got = H.identity(raw);
    return got.bytes === expected.bytes && got.sha256 === expected.sha256 && got.blob_sha === expected.blob_sha;
  }
  need(I.schema === "heptatorch.public11.progress-source-ci-derivation-input.v1", "fixed input schema");
  const original = await readWhole(I.donor);
  need(pin(original, I.donor), "complete donor three identities");
  need(H.utf8(original).length === original.length, "complete donor ASCII byte offsets");
  need(I.literal_edits.length === 53, "fixed 53 literal edits");
  let raw = original;
  for (const [ordinal, row] of I.literal_edits.entries()) {
    need(row.ordinal === ordinal && Number.isSafeInteger(row.offset_bytes) && row.offset_bytes >= 0,
      "forward " + ordinal + " exact ordinal and byte offset");
    need(row.before !== row.after && raw.slice(row.offset_bytes, row.offset_bytes + row.before.length) === row.before,
      "forward " + ordinal + " full original span");
    raw = raw.slice(0, row.offset_bytes) + row.after + raw.slice(row.offset_bytes + row.before.length);
  }
  need(pin(raw, I.output), "complete final workflow three identities");
  need(H.utf8(raw).length === raw.length, "complete final ASCII byte offsets");
  let inverse = raw;
  for (const row of [...I.literal_edits].reverse()) {
    need(inverse.slice(row.offset_bytes, row.offset_bytes + row.after.length) === row.after,
      "inverse " + row.ordinal + " full new span");
    inverse = inverse.slice(0, row.offset_bytes) + row.before + inverse.slice(row.offset_bytes + row.after.length);
  }
  need(inverse === original && pin(inverse, I.donor), "complete workflow inverse restores whole donor");
  for (const item of I.unchanged_functions) {
    need(original.split(item.body).length - 1 === item.occurrences &&
      raw.split(item.body).length - 1 === item.occurrences, "whole unchanged original " + item.name);
  }
  need(I.runtime_inputs.length === 11 && new Set(I.runtime_inputs.map(x => x.path)).size === 11,
    "eleven unique actual input paths");
  const complete = {};
  for (const expected of I.runtime_inputs) {
    const body = await readWhole(expected);
    need(pin(body, expected), "whole actual input " + expected.path);
    complete[expected.path] = body;
  }
  const control = JSON.parse(complete[I.runtime_inputs[0].path]);
  need(control.schema === "heptatorch.public11.progress-source-controls-input.v1", "original control input schema");
  need(same(control.program, I.runtime_inputs[1]), "unchanged actual control program pin");
  need(same(Object.values(control.inputs), I.runtime_inputs.slice(2)), "entire original nine-source role closure");
  need(same(control.expected_check_names, I.expected_checks) && I.expected_checks.length === 13,
    "unchanged complete thirteen ordered controls");
  const source = complete[control.program.path];
  need(source.includes('def main():') && source.includes('parser.add_argument("--repository", type=Path, required=True)') &&
    source.includes('parser.add_argument("--input", type=Path, required=True)') &&
    source.includes('parser.add_argument("--output", type=Path, required=True)'), "actual complete program CLI");
  need(I.runtime_inputs.filter(x => x.path.endsWith(".py")).length === 7, "seven actual Python sources");
  const embedded = raw.match(/          pins=json\.loads\(([^\n]+)\)/);
  need(embedded !== null && same(JSON.parse(JSON.parse(embedded[1])), I.runtime_inputs), "complete YAML embedded pins equal fixed inputs");
  const trigger = raw.slice(raw.indexOf("    paths:\n"), raw.indexOf("permissions:"));
  const paths = trigger.split("\n").filter(x => x.startsWith("      - ")).map(x => x.slice(8));
  need(same(paths, I.exact_paths) && paths.length === 12 && new Set(paths).size === 12,
    "twelve exact push paths without evidence glob");
  const sparse = raw.slice(raw.indexOf("          sparse-checkout: |\n"), raw.indexOf("      - name: Select CPython"));
  need(same(sparse.split("\n").filter(x => x.startsWith("            /")).map(x => x.slice(13)), I.exact_paths),
    "exact same-head checkout covers every fixed input and workflow");
  need(raw.includes("ref: \${{ github.sha }}") && raw.includes("persist-credentials: false") &&
    raw.includes("contents: read") && !raw.includes("workflow_dispatch:"), "read-only single push trigger");
  need(raw.split("      - name:").length - 1 === 6 && raw.includes("timeout-minutes: 15"),
    "six SOURCE-only steps with original fifteen-minute bound");
  need(raw.includes("python3.12 -I -S -B " + control.program.path) &&
    raw.includes('--input "$GITHUB_WORKSPACE/' + I.runtime_inputs[0].path + '"') &&
    raw.includes('--output "$PUBLIC11_SOURCE_SCOPE/progress-controls"'),
    "exact unchanged control CLI and fresh output directory");
  need(raw.includes('|| control_exit=$?') && raw.includes('exit "$control_exit"'),
    "original nonzero child exit remains nonzero");
  need(raw.indexOf("for name in names:") < raw.indexOf('report=json.loads(retained[role+"/source-report.json"]'),
    "all five original records emitted before validation");
  need(raw.includes('report["complete_checks"]==report["passed_checks"]==13') &&
    raw.includes('report["actual_original_supervisor_short_processes"]==2') &&
    raw.includes('report["input"]==preflight["complete_control_input"]'),
    "actual report population, two short processes and whole control input joins");
  need(raw.includes('PASS_PUBLIC11_PROGRESS_SOURCE_CONTROLS') &&
    raw.includes('explicit_non_tensor_call_recorders') &&
    raw.includes('report["actual_native"] is False and report["actual_Torch"] is False'),
    "SOURCE-only success and explicit non-numerical boundary");
  need(raw.includes("      - name: Preserve the original report, exact source inputs and complete process streams\n        if: always()"),
    "always preserve complete source and output files");
  const upload = raw.slice(raw.indexOf('          path: |\n', raw.indexOf("uses: actions/upload-artifact")),
    raw.indexOf("          if-no-files-found:"));
  need(I.exact_paths.every(path => upload.includes("            " + path + "\n")) &&
    upload.includes("/public11-progress-source-\${{ github.run_id }}-\${{ github.run_attempt }}/"),
    "whole original source closure and complete output scope in artifact");
  need(I.actual_CPython_executed === false && I.actual_native_executed === false &&
    I.actual_Torch_executed === false, "no actual execution inferred from construction");
  return {
    schema: "heptatorch.public11.progress-source-ci-complete-derivation.v1",
    status: "PASS_COMPLETE_SOURCE_WORKFLOW_CONSTRUCTION_ONLY",
    checks, check_count: checks.length, source_inputs: I.runtime_inputs,
    workflow: {path:I.output.path, before:I.donor, after:I.output,
      complete_before:original, complete_after:raw, complete_inverse:inverse, literal_edits:I.literal_edits},
    unchanged_functions:I.unchanged_functions,
    actual_CPython:false, actual_native:false, actual_Torch:false,
    execution_pending:true
  };
}
