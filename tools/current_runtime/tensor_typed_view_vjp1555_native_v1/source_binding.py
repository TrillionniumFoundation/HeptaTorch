#!/usr/bin/env python3
"""Bind one actual complete producer SOURCE to an unchanged native package."""
from pathlib import Path
import hashlib

import admission_io as io
import authority
import bootstrap
import source_request

need = io.need
OUTPUT_NAMES = frozenset(("configuration.json", "source-controls.json", "source-manifest.json",
                         "source-input-ledger.json", "source-proof.json"))

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def expected_inputs(context, attached, ledger):
    root, contract = context["root"], context["contract"]
    fixed = io.parse(local(root, contract, "candidate-binding.json", context["inputs"]))
    frozen_inventory = io.parse(local(root, contract, "evidence/candidate-cold-inventory.json",
                                      context["inputs"]))
    build = io.parse(local(root, contract, "evidence/candidate-cold-build.json", context["inputs"]))
    pins = {path: dict(path=path, **row) for path, row in frozen_inventory.items()}
    def add(row):
        path = row["path"]
        if path in pins:
            need(all(key not in pins[path] or pins[path][key] == value for key, value in row.items()),
                 ("same independent input on all overlaps", path))
            pins[path].update(row)
        else:
            pins[path] = dict(row)
    for row in fixed["cold_files"].values():
        add(row)
    for name, row in context["installed"].items():
        add(dict(path=str(root/name), **row))
    for row in (contract["python"], attached["configuration_pin"],
                attached["payload_pin"], attached["intent_pin"]):
        add(row)
    objects = []
    for row in build["units"]:
        path = str(Path(fixed["cold_directory"])/(row["name"]+".o"))
        need(path in ledger and type(ledger[path]["mode"]) is int,
             "original actual SOURCE object mode exists; it is not a historical declared mode")
        add(dict(path=path, bytes=row["object_bytes"], sha256=row["object_sha256"],
                 mode=ledger[path]["mode"]))
        objects.append(path)
    need(len(frozen_inventory) == 276 and len(set(objects)) == 30,
         "independent complete cold and object populations")
    need(set(pins) == set(ledger) == set(contract["planned_source_input_paths"])
         and len(pins) == contract["planned_exact_SOURCE_input_count"],
         "exact SOURCE input union, never a self-derived or minimum-count set")
    return pins, objects

def admit(context, expected_authority_sha256):
    root, contract, inputs = context["root"], context["contract"], context["inputs"]
    authority_path = io.absolute(contract["paths"]["producer_SOURCE_authority"])
    authority_raw, observed = bootstrap.read(authority_path, maximum=2 << 20)
    need(observed["mode"] == 0o600 and observed["sha256"] == expected_authority_sha256,
         "one independently fixed whole original SOURCE authority")
    authority_pin = dict(path=str(authority_path), **observed)
    need(inputs.add(authority_pin, body=True) == authority_raw, "same complete authority through stable reader")
    original = io.parse(authority_raw)
    request = original["request"]
    need(type(request["args"]) is list and len(request["args"]) == 9
         and request["args"][:4] == ["-I", "-S", "-B", "-c"]
         and request["args"][5:8] == ["--configuration", contract["paths"]["configuration"],
                                      "--expected-configuration-sha256"],
         "fixed original SOURCE request shape and input path")
    configuration_raw, observed_configuration = bootstrap.read(
        contract["paths"]["configuration"], maximum=1 << 20)
    need(observed_configuration["mode"] == 0o600
         and observed_configuration["sha256"] == request["args"][8],
         "the complete config fixed by the actual original SOURCE argv")
    attached = source_request.attach(root, contract, inputs, configuration_raw, context["contract_raw"])
    stdout, H = authority.admit(authority_raw, attached["request"])
    report = io.parse(stdout)
    need(stdout == io.encode(report, compact=True),
         "the complete original stdout is exactly its single compact result record")
    need(report["schema"] == "heptatorch.typed-vjp1555.fixed24-producer-source-result.v1"
         and report["status"] == "PASS_COMPLETE_SOURCE_AND_ACTUAL_OWN1555_IDENTITY_ONLY"
         and report["source_contract"] == io.identity(context["contract_raw"])
         and report["request_canonical_sha256"] == attached["request_canonical_sha256"]
         and report["installed_files"] == len(context["installed"])
         and report["core_files"] == 25 and report["retained_original_files"] == 14
         and report["reference_adapter_whole_inverses"] == 3
         and report["authority_function_whole_inverse"] == 1
         and report["source_identity_refusals"] == 14 and report["planned_native_cases"] == 24
         and report["own_objects"] == 30 and report["own_tool_processes"] == 31
         and report["candidate_functions"] == 1555 and report["all_inputs_unchanged"] is True,
         "all actual producer SOURCE obligations")
    need(report["actual_fixed24_Oracle"] is None and report["actual_native"] is None,
         "SOURCE did not invent subsequent execution results")
    for key in ("Tensor_executed", "Torch_executed", "compiler_executed",
                "original_reference_reexecuted", "old_qualification_transferred"):
        need(report[key] is False, ("complete original SOURCE scope", key))
    output = Path(contract["paths"]["source_output"])
    outputs = report["outputs"]
    need(set(outputs) == OUTPUT_NAMES, "all five linked complete SOURCE bodies")
    bodies = {}
    package_files = {}
    for name, row in outputs.items():
        io.pin(row)
        need(set(row) == {"path", "bytes", "sha256", "git_blob_sha1", "mode"}
             and row["path"] == str(output/name) and row["mode"] == 0o600,
             "exact original SOURCE physical artifact pin")
        bodies[name] = inputs.add(row, body=True)
        package_files[name] = {key: row[key] for key in
                               ("bytes", "sha256", "git_blob_sha1", "mode")}
    raw_report = io.encode(report)
    report_pin = dict(path=str(output/"report.json"), mode=0o600, **io.identity(raw_report))
    need(inputs.add(report_pin, body=True) == raw_report,
         "whole physical report equals the original emitted result")
    package_files["report.json"] = {key: report_pin[key] for key in
                                    ("bytes", "sha256", "git_blob_sha1", "mode")}
    io.manifest(output, package_files, inputs)
    need(bodies["configuration.json"] == configuration_raw, "complete physical configuration identity")
    ledger_body = io.parse(bodies["source-input-ledger.json"])
    ledger = ledger_body["inputs"]
    need(ledger_body["schema"] == "heptatorch.typed-vjp1555.producer-complete-source-input-ledger.v1"
         and ledger_body["complete_inputs"] == report["input_count"] == len(ledger)
         and ledger_body["whole_input_bytes"] == sum(row["bytes"] for row in ledger.values())
         and ledger_body["all_inputs_read_completely_and_rechecked"] is True,
         "the whole original SOURCE input ledger")
    pins, object_paths = expected_inputs(context, attached, ledger)
    fields = {"path", "bytes", "sha256", "git_blob_sha1", "mode", "device", "inode",
              "nlink", "uid", "gid", "mtime_ns", "ctime_ns"}
    for path, old in ledger.items():
        need(set(old) == fields and old["path"] == path and old["nlink"] == 1
             and all(old[key] == value for key, value in pins[path].items()),
             ("each original SOURCE row equals independent full pin", path))
        current = inputs.add(dict(io.physical(old), git_blob_sha1=old["git_blob_sha1"]))
        need(current == old, ("whole current SOURCE input and exact original physical identity", path))
    local_manifest = io.parse(bodies["source-manifest.json"])
    local_paths = {str(root/name) for name in context["installed"]}
    need(local_manifest["schema"] == "heptatorch.typed-vjp1555.producer-installed-source-manifest.v1"
         and local_manifest["complete_files"] == len(local_paths)
         and local_manifest["files"] == {path: ledger[path] for path in sorted(local_paths)},
         "all unchanged installed source rows, including this contract")
    controls = io.parse(bodies["source-controls.json"])
    labels = {"inventory-missing", "inventory-extra", "inventory-path-replaced", "inventory-mode",
        "inventory-SHA", "cold-object-reuse", "cold-missing-tool", "cold-tool-stderr",
        "cold-function-count", "cold-ELF-SHA", "cold-stack-accounting", "authority-request-drift",
        "authority-nonzero-exit", "authority-incomplete-raw-stream"}
    need(controls["rejection_count"] == len(controls["rejections"]) == len(labels)
         and {row["label"] for row in controls["rejections"]} == labels
         and all(row["error_type"] == "ValueError" for row in controls["rejections"])
         and controls["planned_protocol"] == report["planned_protocol"],
         "all distinct complete SOURCE refusals and unchanged declared protocol")
    proof = io.parse(bodies["source-proof.json"])
    need(proof["source_refusals"] == 14 and proof["complete_original_core"] == 25
         and proof["exact_source_intent"] == attached["intent_pin"]
         and proof["exact_configuration"] == attached["configuration_pin"]
         and proof["exact_payload"] == attached["payload_pin"]
         and proof["complete_objects"] == [ledger[path] for path in object_paths]
         and proof["own_binary"] == report["own_binary"] and proof["all_inputs_unchanged"] is True,
         "the whole proof cross-binds its actual input population and own objects")
    return dict(original_H=H, authority=authority_pin, report=report_pin,
        whole_SOURCE_files=6, complete_installed_files=len(local_paths),
        complete_original_SOURCE_inputs=len(ledger), whole_original_objects=30,
        complete_source_request=attached["request"],
        request_canonical_sha256=attached["request_canonical_sha256"],
        all_original_SOURCE_inputs_physically_reread=True)
