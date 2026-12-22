"use strict";
function deriveOriginalRetainedRecovery(I, B, H) {
  const checks = [];
  function need(ok, label, evidence) {
    if (!ok) throw new Error("retained54 original recovery derivation: " + label);
    checks.push({ordinal: checks.length, label, evidence: evidence === undefined ? null : evidence});
  }
  function whole(pin) {
    const raw = B[pin.blob_sha];
    need(typeof raw === "string", "complete declared source is supplied", pin);
    const actual = H.identity(raw);
    need(["blob_sha", "bytes", "sha256"].every(k => actual[k] === pin[k]),
         "whole source three identities", pin);
    return raw;
  }
  function topDefinition(raw, name) {
    const nodes = Array.from(raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:].*$/gm));
    const index = nodes.findIndex(n => n[1] === name);
    need(index >= 0, "actual whole top-level definition", name);
    const end = index + 1 < nodes.length ? nodes[index + 1].index : raw.indexOf("\nif __name__", nodes[index].index);
    need(end > nodes[index].index, "complete definition end", name);
    return raw.slice(nodes[index].index, end).trim();
  }
  function derive(row, label) {
    const original = whole(row.before), published = whole(row.after);
    let current = original;
    const steps = [];
    for (const [ordinal, edit] of row.edits.entries()) {
      need(Number.isInteger(edit.offset) && edit.offset >= 0 && edit.before.length > 0
           && current.indexOf(edit.before) === edit.offset && current.lastIndexOf(edit.before) === edit.offset,
           label + " unique complete forward span", {ordinal, label: edit.label, offset: edit.offset});
      current = current.slice(0, edit.offset) + edit.after + current.slice(edit.offset + edit.before.length);
      steps.push({ordinal, label: edit.label, offset: edit.offset, before: edit.before, after: edit.after});
    }
    need(current === published, label + " complete authored after bytes");
    const actual = H.identity(current);
    need(["blob_sha", "bytes", "sha256"].every(k => actual[k] === row.after[k]), label + " whole after identity");
    let inverse = current;
    for (const edit of row.edits.slice().reverse()) {
      need(inverse.slice(edit.offset, edit.offset + edit.after.length) === edit.after,
           label + " exact inverse span", edit.label);
      inverse = inverse.slice(0, edit.offset) + edit.before + inverse.slice(edit.offset + edit.after.length);
    }
    need(inverse === original, label + " complete inverse original equality");
    return {before: row.before, after: row.after, offset_unit: row.offset_unit,
      complete_edits: steps, complete_before: original, complete_after: published, complete_inverse: inverse};
  }
  need(I.schema === "heptatorch.retained54.original-recovery-source-derivation-input.v1", "fixed derivation schema");
  const reader = derive(I.reader, "reader"), workflow = derive(I.workflow, "workflow");
  const inputRaw = whole(I.runtime_input), input = JSON.parse(inputRaw);
  for (const pin of I.runtime_sources) whole(pin);
  need(input.schema === "heptatorch.retained54.original-immutable-recovery-input.v1", "actual runtime input schema");
  need(JSON.stringify(I.runtime_sources) === JSON.stringify([input.program, ...Object.values(input.basis)]),
       "complete runtime role population and exact order");
  need(JSON.stringify(input.program) === JSON.stringify(I.reader.after), "runtime owns exact derived reader");
  const originalReader = whole(input.basis.successful_original_reader);
  for (const name of input.unchanged_transport_helpers) {
    need(topDefinition(reader.complete_before, name) === topDefinition(reader.complete_after, name),
         "whole donor helper unchanged", name);
  }
  for (const name of input.unchanged_successful_download_helpers) {
    need(topDefinition(originalReader, name) === topDefinition(reader.complete_after, name),
         "whole successful original-ZIP helper unchanged", name);
  }
  need(input.unchanged_transport_helpers.length === 19 &&
       input.unchanged_successful_download_helpers.length === 12, "exact preserved helper populations");
  const fixedBasis = JSON.parse(whole(input.basis.original_experiment_basis));
  need(JSON.stringify(fixedBasis.selected_members) === JSON.stringify(input.selected_members),
       "all original selectors agree with fixed experiment basis");
  need(JSON.stringify(fixedBasis.artifact) === JSON.stringify(input.artifact), "one exact original artifact");
  need(input.artifact.id === 17602205856 && input.artifact.bytes === 2886010796 &&
       input.artifact.sha256 === "c1a5c01c5fbfdd53970d4250894fe3f194c85fc33ad2809422335ed049b34662",
       "fixed original whole ZIP identity");
  const plan = JSON.parse(whole(input.basis.original_plan)), fixture = JSON.parse(whole(input.basis.original_fixture));
  need(JSON.stringify(plan.cases.map(x => x.name)) === JSON.stringify(input.expected_case_names) &&
       plan.cases.length === 27, "all original27 names, no inferred numerical oracle");
  for (const [key, value] of [["driver", input.basis.original_driver], ["suite", input.basis.original_diagnostic]]) {
    need(JSON.stringify(fixture.programs[key]) === JSON.stringify(value), "actual fixture source role", key);
  }
  need(JSON.stringify(fixture.plan) === JSON.stringify(input.basis.original_plan), "actual fixture complete original plan");
  need(input.selected_members.length === 28 && new Set(input.selected_members.map(x => x.role)).size === 28 &&
       new Set(input.selected_members.map(x => x.relative)).size === 28, "all28 exact distinct selectors");
  need(!input.selected_members.some(x => /suite-progress|process\.json|reference-intent/.test(x.relative)),
       "no assumed progress or different-worker files");
  const program = reader.complete_after, yaml = workflow.complete_after;
  const pinsLine = yaml.split("\n").find(x => x.startsWith("          pins = "));
  need(!!pinsLine, "actual workflow whole-source tuple");
  const workflowPins = JSON.parse(pinsLine.slice("          pins = ".length));
  need(JSON.stringify(workflowPins) === JSON.stringify([I.runtime_input, ...I.runtime_sources]),
       "all10 complete workflow source tuples");
  const runtimePaths = [I.workflow.after.path, ...workflowPins.map(x => x.path)].sort();
  const triggers = yaml.slice(yaml.indexOf("    paths:\n"), yaml.indexOf("permissions:\n")).split("\n")
    .filter(x => x.startsWith("      - ")).map(x => x.slice(8));
  const sparse = yaml.slice(yaml.indexOf("          sparse-checkout: |\n") + "          sparse-checkout: |\n".length,
                           yaml.indexOf("      - name: Select CPython")).trimEnd().split("\n").map(x => x.trim().slice(1));
  need(JSON.stringify(triggers) === JSON.stringify(runtimePaths), "all11 exact triggers without evidence globs");
  need(JSON.stringify(sparse) === JSON.stringify(runtimePaths), "all11 exact sparse materialized files");
  need((yaml.match(/^      - name:/gm) || []).length === 5, "five executable workflow stages");
  need((yaml.match(/GH_TOKEN: /g) || []).length === 1 &&
       yaml.indexOf("GH_TOKEN: ") > yaml.indexOf("id: transfer"), "token only in authorized download/blob step");
  need(yaml.includes("contents: write") && yaml.includes("actions: read") &&
       yaml.includes("persist-credentials: false") && yaml.includes("cancel-in-progress: false"),
       "same-repository immutable write and read-only Actions authentication boundary");
  need(yaml.split(input.program.path).length >= 6 && yaml.includes(input.program.sha256) &&
       yaml.includes(input.program.blob_sha), "actual reader fully bound in workflow");
  need((yaml.match(new RegExp(input.sha256 || I.runtime_input.sha256, "g")) || []).length === 3,
       "whole input SHA in preflight tuple and both actual CLI invocations");
  need(yaml.includes('immutable-manifest-index.json') && yaml.includes('complete-transfer-manifest.json') &&
       yaml.includes("steps.transfer.outputs.manifest_blob_sha"), "final immutable index triple identity and artifact locator");
  need(yaml.includes("if: always()") && yaml.includes('if [ "$transfer_exit" -ne 0 ]; then exit "$transfer_exit"; fi'),
       "original transport failure retained and remains nonzero");
  need(program.includes('publish_file(client, output, manifest, "complete-original-ZIP-inventory"') &&
       program.indexOf('"complete-original-ZIP-inventory"') < program.indexOf('"fixed selected budgets;'),
       "whole ZIP inventory published before selected-size refusal");
  need(program.includes('client = ImmutableBlobs(token, output, time.monotonic() + 16800)') &&
       program.includes('client.deadline = time.monotonic() + 14400') &&
       program.includes('time.monotonic() + 300 < client.deadline'), "bounded archive/body transfer and failure-manifest reserve");
  need(program.includes('new_Torch_execution=False') && program.includes('original_native_reexecuted=False') &&
       !program.includes("subprocess.") && !program.includes("os.system(") && !program.includes("import torch"),
       "this entry only reads and transports original artifacts");
  need(program.includes('"WHOLE_ORIGINAL_FILE_BLOBS_VERIFIED"') &&
       program.includes('bind_identity(file_identity(path), row["identity"]') &&
       program.includes('"complete_file_manifest"'), "every original file has streamed independent identity and immutable parts");
  need(program.includes('"large_comparison_JSON_reparsed"] = False') &&
       program.includes('observed_absent_from_complete_directory=True') &&
       program.includes('never_inferred_success=True'), "large originals remain raw and missing files remain explicitly absent");
  need(program.includes('fields = {"side", "ordinal", "name", "equal", "complete_native", "complete_Torch"}') &&
       program.includes('actual_equal = row["complete_native"] == row["complete_Torch"]') &&
       program.includes("numeric_or_address_normalization=False"), "all original shared projection fields without normalization");
  need(input.scope.qualification_granted === false && input.scope.new_native_execution === false &&
       input.scope.new_Torch_execution === false && I.actual_CPython_at_authoring === false,
       "source derivation grants no execution or numerical qualification");
  return {schema:"heptatorch.retained54.original-recovery-source-derivation.v1",
    status:"COMPLETE_SOURCE_FORWARD_INVERSE_AND_INTERFACE_CHECKS_ONLY", complete_checks:checks, count:checks.length,
    reader, workflow, complete_runtime_input: input, runtime_input: I.runtime_input,
    complete_runtime_sources:I.runtime_sources,
    scope:{actual_CPython:false,actual_archive_download:false,actual_immutable_transfer:false,
           original_native_reexecuted:false,new_Torch_execution:false,qualification_granted:false,ref_mutation:false}};
}
