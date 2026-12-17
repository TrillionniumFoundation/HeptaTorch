"""Execute one complete bitwise dtype population on one exact legacy-session2487 image."""
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "tests/legacy_autograd_session_bitwise_v1"
SOURCE_SHA = "e21739dde3838aa173ba6358ee363765eb2ad3466c8643fb53ca2e2b576bd9c9"
DTYPES = ("int32", "i64")
REQUIRED = {kind + "-" + dtype + "-bitwise" for dtype in DTYPES
            for kind in ("reference", "native", "replay")}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole complete bitwise source unchanged during import")
    return value


def source_module():
    path = CORE / "sources.py"
    need(identity(path.read_bytes())["sha256"] == SOURCE_SHA,
         "exact complete bitwise source and typed CodeType reader")
    return load(path, "bitwise2469_population_complete_sources")


def source_check(inputs=None):
    return source_module().check(inputs)


def census():
    source = source_module()
    return source.live_code(SimpleNamespace(**globals()), Path(__file__).read_bytes(), str(Path(__file__)))


def family_required(dtype):
    need(dtype in DTYPES, "one exact full bitwise dtype family")
    return {kind + "-" + dtype + "-bitwise" for kind in ("reference", "native", "replay")}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output, dtype):
    need(dtype in DTYPES and baseline["functions"] == 2487, "complete selected bitwise2469 family")
    inputs.read(Path(__file__))
    proof = source_check(inputs)
    before = census()
    package = ROOT / "tests" / ("legacy_autograd_session_bitwise_i64_v1" if dtype == "i64" else "legacy_autograd_session_bitwise_v1")
    tag = "I64" if dtype == "i64" else "INT32"
    label = dtype + "-bitwise"
    reference = references / label
    target = native / label
    replay_output = output / (label + "-readback")
    build_path = application / "cold-a/build.json"
    required = family_required(dtype)
    planned = proof["populations"][dtype]
    expected_reference = "PASS_RANKN_" + tag + "_BITWISE_PINNED_TORCH_REFERENCE"
    ref = stage("reference-" + label, str((package / "collect_reference.py").relative_to(ROOT)),
        ["--python", prefix / "bin/python3.12", "--output", reference, "--lock", prefix / "strict-oracle.lock"],
        reference / "report.json", expected_reference,
        {"cases": 2559, "calls": 7677, "successes": 7485, "expected_broadcast_errors": 192,
         "default_stride_differences": 4956, "native_executed": False,
         "torch_version": "2.15.0+cpu", "torch_git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "cpu_capability": "AVX2"})
    expected_native = "PASS_RANKN_" + tag + "_BITWISE_NATIVE_TORCH_AND_LIFECYCLE"
    native_report = stage("native-" + label, "tests/legacy_autograd_session_bitwise_family_v1/entry.py",
        ["--dtype", dtype, "--entry", "native", "--binary", binary, "--build-report", build_path,
         "--reference", reference, "--output", target],
        target / "report.json", expected_native,
        {"cases": 2559, "calls": 7677, "full_matrix": True, "native_processes": 82,
         "frames": planned["frames"], "default_stride_differences": 4956,
         "native_executed": True, "torch_executed_separately": True, "model_execution_used": False,
         "lifecycle_cases": 12, "positive_local_reference_chains": 3, "late_failure_transactions": 8,
         "resource_refusals": 3, "resource_address_limit_bytes": 56 << 20},
        image_path="identity.build.native_sha256")
    native_entry = inputs.json(target / "bitwise-entry-admission.json")
    replay_report = stage("replay-" + label, "tests/legacy_autograd_session_bitwise_family_v1/entry.py",
        ["--dtype", dtype, "--entry", "replay", "--binary", binary, "--build-report", build_path,
         "--reference", reference, "--native", target, "--output", replay_output],
        replay_output / "report.json", "PASS_INDEPENDENT_RANKN_" + tag + "_BITWISE_EVIDENCE_REPLAY",
        {"frames": planned["frames"], "successful_operations": 7527,
         "rejected_transactions": planned["rejected_frames"], "readonly_transactions": 25,
         "physical_matrix_cases": 172, "physical_lifecycles": 12,
         "native_processes": 82, "native_cases": 2559, "torch_calls": 7677,
         "runtime_executed_here": False, "original_native_execution_verified": True,
         "original_reference_execution_verified": True})
    replay_entry = inputs.json(replay_output / "bitwise-entry-admission.json")
    for kind, receipt, actual_native in (("native", native_entry, True), ("replay", replay_entry, False)):
        need(receipt["schema"] == "heptatorch.int32-i64-bitwise.complete-entry.v1"
             and receipt["status"] == "PASS_COMPLETE_BITWISE_ENTRY_ON_LEGACY_SESSION2487"
             and receipt["dtype"] == dtype and receipt["entry"] == kind
             and receipt["native_executed"] is actual_native and receipt["actual_Torch_executed"] is False
             and receipt["full_receiving_build"] == baseline
             and receipt["complete_receiving_source_and_cold_admission"]["complete_legacy_session_source"]["source"]["sha256"] ==
                 baseline["source_sha256"]
             and receipt["cold_pair"]["native_sha256"] == baseline["native_sha256"]
             and receipt["cold_pair"]["source_sha256"] == baseline["source_sha256"]
             and canonical(receipt["complete_original_source_proof"]) == canonical(proof)
             and receipt["all_ten_original_bitwise_build_fields_preserved"]
             and receipt["original_main_numeric_Owner_protocol_alias_and_resource_predicates_preserved"]
             and receipt["original_resource_limit_bytes"] == 56 << 20
             and not receipt["old_image_evidence_transferred"],
             "each real or pure entry retains its complete actual image/source role and exact original gate")
        for path, fact in receipt["complete_inputs"].items():
            inputs.read(path, fact)
    need(native_report["identity"]["reference"]["observations_sha256"] == ref["observations_sha256"]
         and replay_report["torch_observations_sha256"] == ref["observations_sha256"]
         and replay_report["native_report_sha256"] == identity(inputs.read(target / "report.json"))["sha256"]
         and native_entry["original_output_report"] == identity(inputs.read(target / "report.json"))
         and replay_entry["original_output_report"] == identity(inputs.read(replay_output / "report.json")),
         "all fresh Torch, actual native and whole raw readback records are the exact same evidence")
    need(source_check(inputs) == proof and census() == before
         and identity(inputs.read(binary)) == baseline["artifacts"]["heptatorch"],
         "all current complete producers and the actual image unchanged through every bitwise stage")
    return dict(status="PASS_COMPLETE_SELECTED_BITWISE_FAMILY_ON_LEGACY_SESSION2487", dtype=dtype,
        other_family_executed_here=False, required_stages=sorted(required),
        complete_source_preflight=proof,
        populations={dtype: dict(reference=ref, native=native_report, complete_raw_replay=replay_report,
                                native_entry=native_entry, replay_entry=replay_entry)},
        native_bitwise_input_pairs=2559, fresh_bitwise_input_pairs=2559, native_bitwise_matrix_calls=7677,
        actual_native_child_processes=82, actual_allocation_failures=3, same_process_recovery_results=3,
        actual_address_limit_bytes=56 << 20, native_frames=planned["frames"],
        rejected_native_frames=planned["rejected_frames"], successful_native_operations=7527,
        readonly_native_frames=25, physical_matrix_cases=172, full_physical_lifecycles=12,
        source_geometry_words64bit=True, original_full2559_and7677_populations_preserved=True,
        all_original_I64_numeric_Owner_and_resource_predicates_preserved=True,
        complete_private_installation_custody_required=True,
        complete_original_Int32_source_inverses_rechecked=True,
        original_native_execution_verified=True, full_bitwise_compatibility_contract="HOLD",
        general_dtype_promotion_qualified=False, general_autograd_qualified=False,
        old_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
