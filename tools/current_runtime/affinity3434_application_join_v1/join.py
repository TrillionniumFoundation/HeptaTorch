#!/usr/bin/env python3
"""Read-only continuity join of three bounded applications of one affinity3434 pair.
No compiler, native image, HIA VM, Torch, or old qualifier is run here.
Missing reports mean MISSING/UNKNOWN; they do not prove zero attempts.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
NAMESPACE = "tools/current_runtime/affinity3434_application_join_v1"
SOURCE = {"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
GATE_NAMESPACE = "tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1"
GATE_CONTRACT = {"bytes": 47589, "sha256": "5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11"}
GATE_PUBLICATION = "7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"
NORMAL = ("source", "toolchain", "linker32", "linker16", "cold")
PHASES = {
    "source": ("admission/result.json", "PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY"),
    "toolchain": ("toolchain/build.json", "PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"),
    "linker32": ("linker32/build.json", "PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"),
    "linker16": ("linker16/build.json", "PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"),
    "cold": ("cold/result.json", "PASS_EXACT_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"),
    "custody": ("custody/result.json", "PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"),
}
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
                "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
                "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")
PROFILES = {
    "native22": {
        "namespace": "tests/rankn_f32_dag22_affinity_native3434_v1",
        "contract": {
            "bytes": 31553,
            "sha256": "cc4d3ba997a5527d072e771a20a964ea8733573a0e047a60712929c5e5ba01b5"
        },
        "contract_schema": "heptatorch.rankn-f32-dag22-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.rankn-f32-dag22-affinity3434.application.v1",
        "qualification_schema": "heptatorch.rankn-f32-dag22-affinity3434.qualification.v1",
        "binding_schema": "heptatorch.rankn-f32-dag22-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_DECLARED22_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_DECLARED22_CURRENT3434_ONLY",
        "bounded_flag": "bounded_declared22_finite_matmul_qualified",
        "expected_counts": {
            "declared_case_count": 22,
            "actual_native_processes": 44,
            "actual_Torch_trajectories": 22,
            "complete_original_tensor_comparisons": 898,
            "actual_public_frames": 4230,
            "actual_protocol_refusals": 570,
            "paired_complete_Owner_bytes_comparisons": 2685,
            "actual_complete_Owner_observations": 5370
        }
    },
    "retained": {
        "namespace": "tests/rankn_explicit_retain_affinity_native3434_v1",
        "contract": {
            "bytes": 22119,
            "sha256": "35329e1048ab308b3a9344c0a59cf91491788c83a7c9e42761f9354e65980f52"
        },
        "contract_schema": "heptatorch.rankn-explicit-retain-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.rankn-explicit-retain-affinity3434.application.v1",
        "qualification_schema": "heptatorch.rankn-explicit-retain-affinity3434.qualification.v1",
        "binding_schema": "heptatorch.rankn-explicit-retain-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_EXPLICIT_RETAIN_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_EXPLICIT_RETAIN_CURRENT3434_ONLY",
        "bounded_flag": "bounded_explicit_retained_matmul_qualified",
        "expected_counts": {
            "declared_case_count": 1,
            "actual_native_processes": 2,
            "actual_Torch_trajectories": 1,
            "complete_original_tensor_comparisons": 314,
            "actual_public_frames": 700,
            "actual_protocol_refusals": 56,
            "paired_complete_Owner_bytes_comparisons": 406,
            "actual_complete_Owner_observations": 812
        }
    },
    "normal99": {
        "namespace": "tests/legacy_f32_leaf202_catstack99_native3434_v1",
        "contract": {
            "bytes": 16264,
            "sha256": "e2e15555ae0b674f902e4995c244c3a8b3d8bb01c3c010eebd55e38f9b5a0f50"
        },
        "contract_schema": "heptatorch.legacy202-catstack99-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.legacy202-catstack99.application.v1",
        "qualification_schema": "heptatorch.legacy202-catstack99.qualification.v1",
        "binding_schema": "heptatorch.legacy202-catstack99-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_NORMAL99_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_NORMAL99_CURRENT3434_ONLY",
        "bounded_flag": "bounded_normal99_catstack_qualified",
        "expected_counts": {
            "declared_case_count": 1,
            "actual_native_processes": 2,
            "actual_Torch_trajectories": 1,
            "complete_original_tensor_comparisons": 64,
            "actual_public_frames": 200,
            "actual_protocol_refusals": 0,
            "paired_complete_Owner_bytes_comparisons": 100,
            "actual_complete_Owner_observations": 200
        }
    }
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def parse(raw):
    def nonfinite(value):
        raise ValueError("nonfinite JSON: " + value)
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=nonfinite)


def physical(info):
    return {name: getattr(info, name) for name in PHYSICAL_FIELDS}


def write_new(path, raw):
    with Path(path).open("xb") as stream:
        stream.write(raw)
    need(Path(path).read_bytes() == raw, "whole new output readback")

class Inputs:
    """Complete stable bytes, exact file identity and unchanged physical entity."""
    def __init__(self, output):
        self.output = output
        self.rows = {}
        self.observations = {}
        self.missing = set()
        (output / "received").mkdir()

    def read(self, path, keep_bytes=True):
        path = Path(path)
        need(path.is_absolute() and path == path.resolve(strict=True), "canonical complete input path")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink >= 1 and not path.is_symlink(),
             "ordinary complete input file")
        digest, size, chunks = hashlib.sha256(), 0, []
        with path.open("rb") as stream:
            need(physical(os.fstat(stream.fileno())) == physical(before), "same opened whole input")
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                digest.update(block)
                size += len(block)
                if keep_bytes:
                    chunks.append(block)
            after = os.fstat(stream.fileno())
        need(physical(before) == physical(after) == physical(path.lstat()) and size == before.st_size,
             "stable entire input before/during/after read")
        fact = {"identity": {"bytes": size, "sha256": digest.hexdigest()}, "physical": physical(before)}
        need(self.rows.setdefault(str(path), fact) == fact, "repeated entire input and physical entity unchanged")
        return b"".join(chunks) if keep_bytes else None, fact

    def document(self, label, path, expected=None):
        record = {"path": str(path), "state": "MISSING", "attempt_state": "UNKNOWN",
                  "identity": None, "physical": None, "snapshot": None, "error": None}
        value = None
        try:
            raw, fact = self.read(path)
            record.update(fact)
            destination = self.output / "received" / (label + ".json")
            write_new(destination, raw)
            record["snapshot"] = "received/" + label + ".json"
            if expected is not None:
                need(fact["identity"] == expected, "fixed whole input pin: " + label)
            value = parse(raw)
            need(type(value) is dict, "complete top-level JSON object: " + label)
            record["state"] = "READ"
        except FileNotFoundError as error:
            self.missing.add(str(path))
            record["error"] = {"type": type(error).__name__, "message": str(error)}
        except Exception as error:
            record["state"] = "READ_ERROR"
            record["error"] = {"type": type(error).__name__, "message": str(error)}
        self.observations[label] = record
        return value if record["state"] == "READ" else None, record

    def hashed(self, label, path):
        record = {"path": str(path), "state": "MISSING", "identity": None, "physical": None, "error": None}
        try:
            _, fact = self.read(path, False)
            record.update(fact)
            record["state"] = "READ"
        except FileNotFoundError as error:
            self.missing.add(str(path))
            record["error"] = {"type": type(error).__name__, "message": str(error)}
        except Exception as error:
            record["state"] = "READ_ERROR"
            record["error"] = {"type": type(error).__name__, "message": str(error)}
        self.observations[label] = record
        return record

    def unchanged(self):
        for path, before in list(self.rows.items()):
            _, after = self.read(Path(path), False)
            need(after == before, "all complete original inputs unchanged after join")
        for path in self.missing:
            need(not Path(path).exists() and not Path(path).is_symlink(),
                 "missing input did not appear during the join")
        return dict(sorted(self.rows.items()))


def same_custody(mapping, path, fact, label):
    need(type(mapping) is dict and str(path) in mapping, "original custody entry present: " + label)
    need(mapping[str(path)] == {"identity": fact["identity"], "physical": fact["physical"]},
         "whole recorded bytes and actual physical entity: " + label)


def collect_gate(inputs, producer, root):
    contract, contract_fact = inputs.document("gate-contract", producer / GATE_NAMESPACE / "contract.json", GATE_CONTRACT)
    registry, registry_fact = inputs.document("gate-run", root / "run.json")
    phases = list(NORMAL)
    if type(registry) is dict and type(registry.get("phases")) is list:
        if any(type(row) is dict and row.get("phase") == "custody" for row in registry["phases"]):
            phases.append("custody")
    reports, phase_facts = {}, {}
    for phase in phases:
        reports[phase], phase_facts[phase] = inputs.document("gate-phase-" + phase, root / PHASES[phase][0])
    images = {}
    for side in ("a", "b"):
        directory = root / "cold" / side / "native"
        images[side] = {
            "source": inputs.hashed("gate-" + side + "-source", directory / "runtime.hepta"),
            "native": inputs.hashed("gate-" + side + "-native", directory / "heptatorch")}
    return {"contract": contract, "contract_fact": contract_fact, "registry": registry,
            "registry_fact": registry_fact, "reports": reports, "phase_facts": phase_facts,
            "images": images, "valid": False, "status": "FAIL_SHARED_GATE_CONTINUITY", "error": None}

def validate_gate(gate):
    contract, registry = gate["contract"], gate["registry"]
    need(type(contract) is dict and type(registry) is dict, "complete fixed gate contract and run report available")
    need(contract["candidate"] == SOURCE and contract["functions"] == 3434
         and contract["units"] == 62 and contract["cold_builds"] == 2
         and contract["expected_application_compiler_linker_children"] == 126,
         "one fixed original62 by two cold build")
    need(registry["schema"] == "heptatorch.current3434_affinity.actual-native-build-run.v1"
         and registry["source"] == SOURCE
         and registry["status"] == "PASS_COMPLETE_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"
         and registry["failed_phases"] == [] and registry["earlier_failure_conclusions_changed"] is False,
         "actual complete shared build succeeded without erasing failures")
    need(all(registry[key] is False for key in
             ("application_executed", "Torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "build-only result has no application qualification")
    names = [row["phase"] for row in registry["phases"]]
    need(names in (list(NORMAL), list(NORMAL) + ["custody"]), "five original phases and optional original custody only")
    need(set(gate["reports"]) == set(names), "all complete actual producer reports consumed")
    for row in registry["phases"]:
        phase = row["phase"]
        report, fact = gate["reports"][phase], gate["phase_facts"][phase]
        need(type(report) is dict and fact["state"] == "READ", "complete original phase report: " + phase)
        need(row["status"] == "PASS" and row["report_path"] == PHASES[phase][0]
             and row["producer_status"] == report["status"] == PHASES[phase][1]
             and row["complete_producer_report"] == fact["identity"]
             and row["all_fixed_inputs_unchanged"] is True and row["timeout_seconds"] == 1800,
             "entire actual phase bytes/status and original outer budget")
    cold = gate["reports"]["cold"]
    need(cold["source"] == SOURCE and cold["functions"] == 3434 and cold["units_per_cold"] == 62
         and cold["independently_produced_objects"] == 124 and cold["application_compiler_linker_children"] == 126,
         "complete original actual cold population")
    for side, files in gate["images"].items():
        need(files["source"]["state"] == files["native"]["state"] == "READ"
             and files["source"]["identity"] == SOURCE and files["native"]["identity"] == cold["native"]
             and 0 < files["native"]["identity"]["bytes"] <= contract["limits"]["image_bytes"],
             "all source/image bytes and unchanged original image budget: " + side)
    gate["valid"] = True
    gate["status"] = "PASS_SHARED_GATE_AND_WHOLE_IMAGE_CONTINUITY"

def collect_profile(inputs, role, spec, producer, root):
    paths = {
        "producer_contract": producer / spec["namespace"] / "contract.json",
        "staged_contract": root / "staged-repository" / spec["namespace"] / "contract.json",
        "application": root / "application" / "report.json",
        "qualification": root / "application" / "qualification" / "report.json",
        "binding": root / "application" / "cold-binding" / "binding.json",
    }
    values, facts = {}, {}
    for name, path in paths.items():
        expected = spec["contract"] if name.endswith("contract") else None
        values[name], facts[name] = inputs.document(role + "-" + name, path, expected)
    app, qualification = values["application"], values["qualification"]
    observed = {
        "application_status": app.get("status") if type(app) is dict else None,
        "qualification_status": qualification.get("status") if type(qualification) is dict else None,
        "native_launch_attempted": app.get("native_launch_attempted") if type(app) is dict else None,
        "reference_launch_attempted": app.get("reference_launch_attempted") if type(app) is dict else None,
        "native_executed": app.get("native_executed") if type(app) is dict else None,
        "Torch_executed": app.get("Torch_executed") if type(app) is dict else None,
    }
    return {"role": role, "root": str(root), "paths": {key: str(path) for key, path in paths.items()},
            "values": values, "inputs": facts, "observed": observed,
            "status": "MISSING_OR_UNVERIFIED_APPLICATION", "bounded_qualified": False,
            "actual_counts": None, "shared_images": None, "error": None,
            "complete_qualification_report": qualification,
            "missing_report_does_not_establish_no_attempt": True}


def validate_profile(row, spec, gate):
    need(gate["valid"] is True, "shared complete original build/image continuity is required")
    value, facts = row["values"], row["inputs"]
    need(all(record["state"] == "READ" for record in facts.values()), "all actual contracts and app/q/binding reports available")
    contract, staged = value["producer_contract"], value["staged_contract"]
    app, qualification, binding = value["application"], value["qualification"], value["binding"]
    need(contract == staged and contract["schema"] == spec["contract_schema"]
         and contract["source"] == SOURCE and contract["source_functions"] == 3434
         and contract["actual_success_status"] == spec["actual_status"]
         and contract["bounded_qualification_status"] == spec["bounded_status"],
         "same complete pinned producer and actual staged contract")
    need(app["schema"] == spec["application_schema"] and qualification["schema"] == spec["qualification_schema"]
         and app["status"] == qualification["status"] == spec["actual_status"]
         and app["qualification"] == qualification["qualification"] == spec["bounded_status"]
         and app[spec["bounded_flag"]] is True and qualification[spec["bounded_flag"]] is True,
         "each independently qualified bounded profile actually succeeded")
    need(app["native_executed"] is True and app["Torch_executed"] is True
         and app["native_launch_attempted"] is True and app["reference_launch_attempted"] is True
         and qualification["actual_native_executed"] is True and qualification["actual_Torch_executed"] is True,
         "actual application and reference execution, never a source plan")
    need(app["runtime_qualified"] is False and qualification["runtime_qualified"] is False
         and app["full_pytorch_rewrite_complete"] is False and qualification["full_pytorch_rewrite_complete"] is False,
         "bounded qualification does not claim unrestricted runtime or whole PyTorch rewrite")
    need(app["actual_qualification"] == qualification, "all complete original qualification values, not selected status only")
    need(binding["schema"] == spec["binding_schema"]
         and binding["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
         and binding["source"] == SOURCE and binding["native_application_qualified"] is False
         and binding["qualification"] == "HOLD",
         "exact completed original build/source binding remains distinct from application qualification")
    need(qualification["binding_identity"] == facts["binding"]["identity"],
         "whole actual binding file hash in qualification")
    need(binding["complete_original_registry"] == gate["registry"], "entire same shared original run registry")
    expected_phases = {phase: {"identity": gate["phase_facts"][phase]["identity"], "complete_report": report}
                       for phase, report in gate["reports"].items()}
    need(binding["complete_phase_reports"] == expected_phases
         and binding["complete_source_admission"] == gate["reports"]["source"]
         and binding["complete_cold_admission"] == gate["reports"]["cold"],
         "all complete original phase reports and whole admission values agree")
    stage_path = Path(row["paths"]["staged_contract"])
    same_custody(app["source_custody"], stage_path, facts["staged_contract"], row["role"] + ":app staged contract")
    same_custody(qualification["complete_input_reads"], stage_path, facts["staged_contract"], row["role"] + ":q staged contract")
    same_custody(binding["application_source_custody"], stage_path, facts["staged_contract"], row["role"] + ":binding staged contract")
    same_custody(app["source_custody"], Path(row["paths"]["binding"]), facts["binding"], row["role"] + ":app binding")
    same_custody(app["source_custody"], Path(row["paths"]["qualification"]), facts["qualification"], row["role"] + ":app qualification")
    need(set(binding["images"]) == {"a", "b"} and qualification["actual_images"] == binding["images"],
         "same two complete admitted image records in actual qualification")
    images = {}
    for side, actual in gate["images"].items():
        bound = binding["images"][side]
        need(bound["source_path"] == actual["source"]["path"] and bound["source"] == SOURCE
             and bound["runtime_path"] == actual["native"]["path"]
             and bound["native"] == actual["native"]["identity"],
             "exact same source/image paths and complete byte identities")
        for kind, path_key in (("source", "source_path"), ("native", "runtime_path")):
            path = Path(bound[path_key])
            same_custody(binding["application_source_custody"], path, actual[kind], row["role"] + ":" + side + ":" + kind)
            same_custody(qualification["complete_input_reads"], path, actual[kind], row["role"] + ":q:" + side + ":" + kind)
        images[side] = actual
    comparison = qualification["complete_comparison"]
    need(type(comparison) is dict and comparison["original14_fields_preserved"] == list(TENSOR_FIELDS),
         "original entire14-field comparator retained; its numerical work is not rerun here")
    counts = {}
    for key, expected in spec["expected_counts"].items():
        actual = comparison[key]
        need(type(actual) is int and actual == expected, "actual completed qualifier count: " + row["role"] + ":" + key)
        counts[key] = actual
    need(len(comparison["complete_cases"]) == counts["declared_case_count"]
         and len(comparison["complete_paired_Owner_identities"]) == counts["paired_complete_Owner_bytes_comparisons"]
         and counts["actual_complete_Owner_observations"] == 2 * counts["paired_complete_Owner_bytes_comparisons"],
         "complete qualifier count-bearing records have their exact reported population")
    row.update(status="PASS_COMPLETE_BOUNDED_PROFILE_CONTINUITY", bounded_qualified=True,
               actual_counts=counts, shared_images=images)

def validate_manifest(inputs, producer):
    need(HERE == producer / NAMESPACE, "join executes from the fixed producer namespace")
    manifest, fact = inputs.document("join-manifest", HERE / "manifest.json")
    need(type(manifest) is dict and manifest["schema"] == "heptatorch.affinity3434.application-join.manifest.v1"
         and manifest["source"] == SOURCE and manifest["gate_contract"] == GATE_CONTRACT
         and manifest["gate_publication"] == GATE_PUBLICATION,
         "whole read-only join source manifest")
    need(manifest["profile_contracts"] == {role: spec["contract"] for role, spec in PROFILES.items()},
         "all three immutable profile contracts")
    need(set(manifest["files"]) == {"join.py", "README.md"}, "closed two-file join source payload")
    for name, expected in manifest["files"].items():
        observed = inputs.hashed("join-source-" + name.replace(".", "-"), HERE / name)
        need(observed["state"] == "READ" and observed["identity"] == expected, "whole join source byte pin")
    return fact


def perform(producer, gate_root, roots, output):
    inputs = Inputs(output)
    result = {
        "schema": "heptatorch.affinity3434.three-application-join.v1",
        "status": "FAIL_OR_INCOMPLETE_THREE_PROFILE_JOIN",
        "source": SOURCE, "gate_publication": GATE_PUBLICATION,
        "qualification": "HOLD", "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
        "native_executed_by_join": False, "Torch_executed_by_join": False,
        "compiler_executed_by_join": False, "old_qualifiers_reexecuted": False,
        "old14_field_comparisons_or_EOF_reexecuted": False,
        "qualification_basis": "whole independently produced original application and qualifier receipts",
        "profile_counts_taken_only_from_successful_complete_comparison": True,
        "profiles": {}, "errors": [], "manifest": None, "gate": None,
        "actual_verified_subset_counts": None, "actual_all_three_counts": None,
        "actual_count_contributors": [], "all_three_bounded_qualified": False,
    }
    trusted = False
    try:
        result["manifest"] = validate_manifest(inputs, producer)
        trusted = True
    except Exception as error:
        result["errors"].append({"stage": "join-source", "type": type(error).__name__, "message": str(error)})
    gate = collect_gate(inputs, producer, gate_root)
    result["gate"] = gate
    try:
        validate_gate(gate)
    except Exception as error:
        gate["error"] = {"type": type(error).__name__, "message": str(error)}
    for role, spec in PROFILES.items():
        row = collect_profile(inputs, role, spec, producer, roots[role])
        result["profiles"][role] = row
        try:
            need(trusted, "join source manifest must pass before qualification")
            validate_profile(row, spec, gate)
        except Exception as error:
            row["status"] = ("MISSING_OR_UNVERIFIED_APPLICATION"
                             if any(f["state"] == "MISSING" for f in row["inputs"].values())
                             else "FAIL_COMPLETE_PROFILE_CONTINUITY")
            row["error"] = {"type": type(error).__name__, "message": str(error)}
        row.pop("values")
    try:
        result["complete_input_custody"] = inputs.unchanged()
        result["complete_inputs_unchanged"] = True
    except Exception as error:
        result["complete_inputs_unchanged"] = False
        result["errors"].append({"stage": "final-input-custody", "type": type(error).__name__, "message": str(error)})
        for row in result["profiles"].values():
            row.update(status="FAIL_FINAL_INPUT_CUSTODY", bounded_qualified=False, actual_counts=None)
    result["complete_input_observations"] = inputs.observations
    accepted = [role for role, row in result["profiles"].items() if row["bounded_qualified"] is True]
    result["actual_count_contributors"] = accepted
    if accepted:
        keys = tuple(PROFILES[accepted[0]]["expected_counts"])
        result["actual_verified_subset_counts"] = {
            key: sum(result["profiles"][role]["actual_counts"][key] for role in accepted) for key in keys}
    if len(accepted) == 3 and gate["valid"] is True and not result["errors"]:
        result.update(status="PASS_THREE_BOUNDED_CURRENT3434_APPLICATIONS_SAME_COLD_PAIR",
                      qualification="PASS_BOUNDED_ORIGINAL22_RETAINED349_NORMAL99_CURRENT3434_ONLY",
                      all_three_bounded_qualified=True,
                      actual_all_three_counts=result["actual_verified_subset_counts"])
    return result

def compact_summary(result, report_identity):
    profiles = {}
    for role in PROFILES:
        row = result.get("profiles", {}).get(role)
        if row is None:
            profiles[role] = {"join_status": "NOT_OBSERVED", "attempt_state": "UNKNOWN",
                              "actual_counts": None, "reports": None}
            continue
        reports = {name: {"state": row["inputs"][name]["state"],
                          "identity": row["inputs"][name]["identity"],
                          "path": row["inputs"][name]["path"]}
                   for name in ("application", "qualification", "binding")}
        profiles[role] = {
            "join_status": row["status"], "bounded_qualified": row["bounded_qualified"],
            "observed": row["observed"], "actual_counts": row["actual_counts"],
            "reports": reports, "error": row["error"],
        }
    gate = result.get("gate")
    images = None
    if type(gate) is dict:
        images = {side: {kind: {"state": fact["state"], "path": fact["path"],
                                "identity": fact["identity"], "physical": fact["physical"]}
                         for kind, fact in records.items()}
                  for side, records in gate["images"].items()}
    return {
        "schema": "heptatorch.affinity3434.three-application-join.summary.v1",
        "status": result["status"], "qualification": result["qualification"],
        "source": SOURCE, "gate_publication": GATE_PUBLICATION,
        "complete_report": report_identity,
        "gate_status": gate["status"] if type(gate) is dict else "NOT_OBSERVED",
        "gate_run_identity": gate["registry_fact"]["identity"] if type(gate) is dict else None,
        "same_actual_images": images,
        "image_continuity_verified": bool(type(gate) is dict and gate["valid"] is True
                                         and result.get("complete_inputs_unchanged") is True),
        "profiles": profiles, "actual_count_contributors": result.get("actual_count_contributors", []),
        "actual_verified_subset_counts": result.get("actual_verified_subset_counts"),
        "actual_all_three_counts": result.get("actual_all_three_counts"),
        "all_three_bounded_qualified": result.get("all_three_bounded_qualified", False),
        "native_executed_by_join": False, "Torch_executed_by_join": False,
        "original_qualifiers_reexecuted": False, "runtime_qualified": False,
        "full_pytorch_rewrite_complete": False, "missing_is_unknown_not_unattempted": True,
        "errors": result.get("errors", []),
    }


def canonical_directory(path):
    path = path.absolute()
    need(path == path.resolve(strict=False) and not path.is_symlink(), "canonical input/output directory")
    if path.exists():
        need(path.is_dir(), "directory role is an actual directory")
    return path


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "original isolated CPython3.12 -I -S -B invocation")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root", "gate-root", "native22-root", "retained-root", "normal99-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    producer = canonical_directory(args.producer_root)
    gate_root = canonical_directory(args.gate_root)
    roots = {role: canonical_directory(getattr(args, role + "_root")) for role in PROFILES}
    output = canonical_directory(args.output)
    input_roots = [producer, gate_root, *roots.values()]
    need(all(left != right and not left.is_relative_to(right) and not right.is_relative_to(left)
             for i, left in enumerate(input_roots) for right in input_roots[i + 1:]),
         "producer, gate and three actual application roots are distinct and nonoverlapping")
    need(gate_root.is_dir() and output == gate_root / "application-join"
         and not output.exists() and not output.is_symlink(),
         "only the fresh application-join directory inside the existing gate evidence namespace")
    need(all(not output.is_relative_to(root) and not root.is_relative_to(output)
             for root in (producer, *roots.values())),
         "join output is outside the producer and all three original application roots")
    output.mkdir(parents=False, exist_ok=False)
    try:
        result = perform(producer, gate_root, roots, output)
    except Exception as error:
        result = {
            "schema": "heptatorch.affinity3434.three-application-join.v1",
            "status": "FAIL_READONLY_JOIN_EXCEPTION", "qualification": "HOLD",
            "source": SOURCE, "profiles": {}, "gate": None, "actual_count_contributors": [],
            "actual_verified_subset_counts": None, "actual_all_three_counts": None,
            "all_three_bounded_qualified": False, "runtime_qualified": False,
            "full_pytorch_rewrite_complete": False, "native_executed_by_join": False,
            "Torch_executed_by_join": False, "old_qualifiers_reexecuted": False,
            "errors": [{"stage": "join", "type": type(error).__name__, "message": str(error),
                        "traceback": traceback.format_exc()}],
        }
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    write_new(output / "report.json", raw)
    summary = compact_summary(result, identity(raw))
    small = (json.dumps(summary, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    write_new(output / "summary.json", small)
    print(small.decode("ascii"), end="", flush=True)
    return 0 if result["all_three_bounded_qualified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
