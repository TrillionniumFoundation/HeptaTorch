#!/usr/bin/env python3
"""SOURCE-only admission for the complete own1555 fixed24 producer package."""
from pathlib import Path
import sys
import os

import admission_io as io
import candidate_admission
import source_controls
import source_request

need = io.need

def run(context, configuration_raw):
    root = context["root"]
    contract = context["contract"]
    inputs = context["inputs"]
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "original isolated Python3.12 with complete assertion semantics")
    attached = source_request.attach(root, contract, inputs, configuration_raw, context["contract_raw"])
    controls = source_controls.run(root, contract, inputs)
    candidate = candidate_admission.admit(root, contract, inputs)
    need(candidate["old_native_credit_transferred"] is False
         and len(candidate["objects"]) == 30
         and candidate["candidate_SOURCE"]["whole_source_inputs"] == 216
         and candidate["candidate_cold"]["complete_cold_inputs"] == 276,
         "actual own1555 SOURCE and build are admitted without executing the image")
    need("torch" not in sys.modules, "SOURCE does not import Torch")
    complete = inputs.recheck()
    need(set(complete) == set(contract["planned_source_input_paths"])
         and len(complete) == contract["planned_exact_SOURCE_input_count"],
         "the exact independently frozen whole source input union")
    local_paths = {str(root/name) for name in context["installed"]}
    need(local_paths <= set(complete), "all complete installed sources in final input ledger")
    local_records = {path: complete[path] for path in sorted(local_paths)}
    output = io.absolute(contract["paths"]["source_output"])
    need(not output.exists() and not output.is_symlink(), "one fresh SOURCE result directory")
    output.mkdir(mode=0o700)
    os.chmod(output, 0o700, follow_symlinks=False)
    files = {}
    def save(name, raw):
        record = io.put(output/name, raw)
        files[name] = dict(io.physical(record), git_blob_sha1=record["git_blob_sha1"])
    save("configuration.json", configuration_raw)
    save("source-controls.json", io.encode(controls))
    save("source-manifest.json", io.encode(dict(
        schema="heptatorch.typed-vjp1555.producer-installed-source-manifest.v1",
        files=local_records, complete_files=len(local_records))))
    save("source-input-ledger.json", io.encode(dict(
        schema="heptatorch.typed-vjp1555.producer-complete-source-input-ledger.v1",
        inputs=complete, complete_inputs=len(complete),
        whole_input_bytes=sum(row["bytes"] for row in complete.values()),
        all_inputs_read_completely_and_rechecked=True)))
    proof = dict(schema="heptatorch.typed-vjp1555.producer-source-proof.v1",
        candidate_SOURCE=candidate["candidate_SOURCE"], candidate_cold=candidate["candidate_cold"],
        candidate_source=io.physical(candidate["source"]), own_binary=io.physical(candidate["binary"]),
        complete_objects=candidate["objects"], complete_local_files=len(local_records),
        exact_configuration=attached["configuration_pin"], exact_payload=attached["payload_pin"],
        exact_source_intent=attached["intent_pin"],
        request_canonical_sha256=attached["request_canonical_sha256"],
        source_refusals=controls["rejection_count"], complete_original_core=25,
        retained_original_capture_observer_files=14,
        original_recipe_case_count=24, reference_observation_or_custody_invented=False,
        actual_fixed24_Oracle=None, actual_native=None, all_inputs_unchanged=True,
        Tensor_executed=False, Torch_executed=False, compiler_executed=False,
        original_reference_reexecuted=False, old_qualification_transferred=False)
    save("source-proof.json", io.encode(proof))
    need(inputs.recheck() == complete, "complete final inputs remain identical after SOURCE output writes")
    report = dict(schema="heptatorch.typed-vjp1555.fixed24-producer-source-result.v1",
        status="PASS_COMPLETE_SOURCE_AND_ACTUAL_OWN1555_IDENTITY_ONLY",
        source_contract=io.identity(context["contract_raw"]), installed_files=len(local_records),
        Python_modules=controls["python_modules"], core_files=25, retained_original_files=14,
        reference_adapter_whole_inverses=3, authority_function_whole_inverse=1,
        source_identity_refusals=14, planned_native_cases=24,
        planned_protocol=controls["planned_protocol"], input_count=len(complete),
        own_objects=30, own_tool_processes=31, candidate_functions=1555,
        own_binary=io.physical(candidate["binary"]),
        request_canonical_sha256=attached["request_canonical_sha256"],
        all_inputs_unchanged=True, outputs=files, actual_fixed24_Oracle=None, actual_native=None,
        Tensor_executed=False, Torch_executed=False, compiler_executed=False,
        original_reference_reexecuted=False, old_qualification_transferred=False)
    io.put(output/"report.json", io.encode(report))
    return report
