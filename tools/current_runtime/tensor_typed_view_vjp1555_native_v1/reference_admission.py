#!/usr/bin/env python3
"""Fail-closed actual fixed24 reference admission for the separate own1555 image."""
from pathlib import Path
import copy
import hashlib

import admission_io as io
import authority
import reference_source
import reference_custody
import vjp_cases as cases

need = io.need

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def fixed_external(row, expected_path):
    io.pin(row)
    need(set(row) == {"path", "bytes", "sha256", "git_blob_sha1", "mode"}
         and row["path"] == expected_path and row["mode"] == 0o600 and row["bytes"] > 0,
         "one predeclared complete actual external evidence file")
    return row

def add_pin(target, row):
    path = row["path"]
    if path in target:
        need(all(key not in target[path] or target[path][key] == value for key, value in row.items()),
             ("same actual input on every source/runtime path overlap", path))
        target[path].update(row)
    else:
        target[path] = dict(row)

def source_inputs(c, source, outputs, inputs):
    expected = {path: dict(row) for path, row in source["source_sources"].items()}
    for row in c["custody"]["fixed_runtime_inputs"].values():
        add_pin(expected, row)
    add_pin(expected, dict(path=c["paths"]["activation"], mode=0o600,
                           **io.identity(source["activation_raw"])))
    for role in reference_source.SOURCE_ROLES:
        record = source["original_activation"][role]
        add_pin(expected, dict(io.physical(record), git_blob_sha1=record["git_blob_sha1"]))
    need(len(expected) == 53, "all53 original Oracle source/runtime/activation inputs")
    output = Path(c["paths"]["oracle_output"])
    raw = inputs.known(output/"source-input-manifest.json")
    manifest = io.parse(raw)
    need(type(manifest) is dict and set(manifest) == set(expected),
         "complete actual53 source snapshot population, with no missing or added path")
    names = set()
    for path, pin in expected.items():
        row = manifest[path]
        name = "source-inputs/"+pin["sha256"]+".bin"
        need(set(row) == {"bytes", "sha256", "mode", "snapshot"}
             and row["bytes"] == pin["bytes"] and row["sha256"] == pin["sha256"]
             and row["mode"] == pin["mode"] and row["snapshot"] == name,
             ("whole original Oracle source snapshot pin", path))
        need(name in outputs and outputs[name]["bytes"] == pin["bytes"]
             and outputs[name]["sha256"] == pin["sha256"] and outputs[name]["mode"] == 0o400,
             "every complete historical source snapshot has its original identity")
        current = inputs.add(pin, body=True)
        need(inputs.known(output/name) == current, "whole frozen original snapshot equals current fixed bytes")
        names.add(name)
    expected_names = {"report.json", "observations.jsonl", "oracle-provenance.json",
        "source-input-manifest.json", "source-admission.json", "process-progress.jsonl",
        "reference-capsule/reference-inputs.json", "reference-capsule/torch-import.stdout",
        "reference-capsule/torch-import.stderr", "reference-capsule/installed-before.json",
        "reference-capsule/installed-after.json", "reference-capsule/installed-before.maps",
        "reference-capsule/installed-after.maps"} | {
        "reference-capsule/reference-inputs/"+name for name in c["custody"]["fixed_runtime_inputs"]}
    need(len(expected_names) == 28 and set(outputs) == expected_names | names,
         "all original raw custody/source/observation outputs and only their full snapshots")
    io.manifest(output, {name: {key: row[key] for key in
        ("bytes", "sha256", "git_blob_sha1", "mode")} for name, row in outputs.items()}, inputs)
    return manifest

def admit(root, contract, inputs, binding_sha256):
    root = Path(root)
    spec = io.parse(local(root, contract, "reference-binding-spec.json", inputs))
    need(spec["schema"] == "heptatorch.typed-vjp1555.original-fixed24-reference-spec.v1"
         and spec["actual_reference"] is None and spec["actual_custody"] is None,
         "static reference specification does not invent future results")
    path = io.absolute(spec["external_paths"]["binding"])
    size = path.lstat().st_size
    need(0 < size <= 1 << 20, "one bounded complete actual reference binding")
    raw = inputs.add(dict(path=str(path), bytes=size, sha256=binding_sha256, mode=0o600), body=True)
    binding = io.parse(raw)
    need(set(binding) == {"schema", "status", "source_contract", "activation",
                         "Oracle_H", "root_reference_review", "Oracle_intent", "outputs"}
         and binding["schema"] == "heptatorch.typed-vjp1555.fixed24-reference-actual-binding.v1"
         and binding["status"] == "BOUND_COMPLETE_ACTUAL_FIXED24_REFERENCE_ROOT_REVIEWED"
         and binding["source_contract"] == spec["original_contract"],
         "only an independently reviewed complete actual reference binding is accepted")
    activation_pin = fixed_external(binding["activation"], spec["external_paths"]["activation"])
    source = reference_source.admit(root, contract, inputs, spec, activation_pin)
    c = source["contract"]
    actual_raw = {}
    for role in ("Oracle_H", "root_reference_review", "Oracle_intent"):
        actual_raw[role] = inputs.add(fixed_external(binding[role], spec["external_paths"][role]), body=True)
    intent = io.parse(actual_raw["Oracle_intent"])
    expected_request = copy.deepcopy(spec["Oracle_request_template"])
    marker = expected_request["args"].index("--expected-activation-sha256") + 1
    need(expected_request["args"][marker] is None, "only the predeclared activation hash slot")
    expected_request["args"][marker] = io.identity(source["activation_raw"])["sha256"]
    need(intent["request"] == expected_request and intent["Session_timeout_seconds"] == 120
         and intent["request_canonical_sha256"] == hashlib.sha256(io.canonical(expected_request)).hexdigest(),
         "the whole exact original1800 reference request, with one actual activation SHA")
    original = spec["original_Oracle_request"]
    need({key: value for key, value in expected_request.items() if key not in ("args", "idempotency_key")}
         == {key: value for key, value in original.items() if key not in ("args", "idempotency_key")},
         "original interpreter, environment, CPU, memory and deadline preserved")
    stdout, H = authority.admit(actual_raw["Oracle_H"], expected_request)
    output = Path(c["paths"]["oracle_output"])
    outputs = binding["outputs"]
    need(type(outputs) is dict and outputs, "all complete original reference physical files")
    for name, row in outputs.items():
        io.relative(name); io.pin(row)
        need(set(row) == {"path", "bytes", "sha256", "git_blob_sha1", "mode"}
             and row["path"] == str(output/name) and row["mode"] in (0o400, 0o600),
             "only the exact original reference output namespace and modes")
        inputs.add(row)
    for name in ("report.json", "observations.jsonl", "source-input-manifest.json",
                 "source-admission.json", "process-progress.jsonl"):
        need(name in outputs, ("every mandatory original reference output", name))
    report_raw = inputs.known(output/"report.json")
    observations_raw = inputs.known(output/"observations.jsonl")
    progress_raw = inputs.known(output/"process-progress.jsonl")
    report = io.parse(report_raw)
    need(stdout == progress_raw + io.encode(report, compact=True),
         "all original stdout bytes are exactly five progress records and the complete physical report")
    need(report["schema"] == "heptatorch.typed-vjp166.fixed24-reference-report.v2"
         and report["status"] == "PASS_REFERENCE_CAPTURE_FIXED24"
         and report["source_contract"] == spec["original_contract"] and report["cases"] == 24,
         "complete original fixed24 capture report for this static contract")
    for key in ("old_forward_credit", "original24_HIA_model_replayed", "native_executed",
                "compiler_executed", "HIA_executed", "mathematical_VJP_and_export_metadata_compared"):
        need(report[key] is False, ("the unchanged original measurement scope", key))
    need(report["actual_native"] is None and report["root_reference_review"] is None
         and report["raw_gradient_and_export_metadata_observed_separately"] is True
         and report["implementation_labels_never_filter_reference"] is True,
         "all original measurement boundaries and separately observed raw/export gradients")
    source_admission_raw = inputs.known(output/"source-admission.json")
    source_admission = io.parse(source_admission_raw)
    need(set(source_admission) == {"source_job_id", "activation", "physical"}
         and source_admission == report["source_admission"]
         and source_admission["source_job_id"] == source["summary"]["original_H"]["job_id"]
         and source_admission["activation"] == io.identity(source["activation_raw"])
         and set(source_admission["physical"]) == set(reference_source.SOURCE_ROLES),
         "whole original actual source admission body and its original job")
    for role in reference_source.SOURCE_ROLES:
        old = source_admission["physical"][role]
        pin = source["original_activation"][role]
        need(all(old[key] == pin[key] for key in ("path", "bytes", "sha256", "git_blob_sha1", "mode"))
             and old["nlink"] == 1, "historical source identities preserved without forging current inode equality")
    manifest = source_inputs(c, source, outputs, inputs)
    custody = reference_custody.admit(root, contract, inputs, c, outputs, manifest,
                                      expected_request, report)
    recipes_raw = local(root, contract, "frozen-recipes24.jsonl", inputs)
    need(recipes_raw == inputs.known(Path(c["paths"]["package"])/"recipes24.jsonl"),
         "the complete original24 recipe bytes shared with the measured package")
    rows, validation = cases.bind_rows(recipes_raw, observations_raw, report)
    need(len(rows) == 24 and validation["all12_math_and_export_consistent"]
         and validation["all_complete_input_images_unchanged"],
         "all original observations and actual supported mathematical/export results")
    return dict(recipes_raw=recipes_raw, rows=rows, reference_report=report,
        reference_observations_raw=observations_raw, reference_report_identity=io.identity(report_raw),
        reference_observations_identity=io.identity(observations_raw),
        reference_SOURCE=source["summary"], reference_H=dict(original_H=H,
            exact_binding=io.identity(raw), root_review=io.identity(actual_raw["root_reference_review"]),
            original_full_outputs=len(outputs), original_source_inputs=53,
            actual_Torch_successes=report["observed_successes"], actual_Torch_errors=report["observed_errors"]),
        reference_custody=custody, reference_validation=validation)
