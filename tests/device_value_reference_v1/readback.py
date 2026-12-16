"""Independent pure readback of both complete actual-device reference collectors."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
PINS = {
  "tests/device_value_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/device_value_reference_v1/sources.py": {
    "bytes": 8738,
    "sha256": "0bf48d51f04338a34aa458bd660b6c1702a84f4b3f4051ac1745d799abab3920"
  },
  "tests/device_value_reference_v1/cpp_readback.py": {
    "bytes": 18610,
    "sha256": "444a18062aa107d5af8fd6a079ed8fcc590fb4b5a113ddf76eaf0518c3641b2c"
  },
  "tests/device_value_reference_v1/collect.py": {
    "bytes": 19264,
    "sha256": "dbee6258aaa1498ddd35d97b2af482a8a95f68928da4dda928513b85070b7dba"
  },
  "tests/device_value_reference_v1/reference-contract.json": {
    "bytes": 15362,
    "sha256": "65223a5e8c7e01e9adc0e47621c10c3d8dabac36401f474f5c8870ed36dce670"
  },
  "tests/device_value_reference_v1/cases.py": {
    "bytes": 6877,
    "sha256": "19e52903598582226a569d53e9c66f2e9872a6b3e9bdcf5542ac353a48c2ce59"
  },
  "tests/device_value_reference_v1/subset.py": {
    "bytes": 2189,
    "sha256": "22a9bbdc871eb184ace98de18a39c1510e53cdc97c26c7a06a8a57f9e129ce92"
  }
}


def load(path, inputs, name):
    raw = inputs.read(ROOT / path, PINS[path])
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ROOT / path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    if inputs.read(ROOT / path, PINS[path]) != raw:
        raise ValueError("whole fixed device reader source changed during load")
    return value


def read(directory, inputs):
    """External inputs.json accepts one path; all pinned JSON uses read then loads."""
    directory = Path(directory).resolve(strict=True)
    inputs.read(Path(__file__))
    common = load("tests/device_value_reference_v1/common.py", inputs, "device_full_readback_common")
    sources = load("tests/device_value_reference_v1/sources.py", inputs, "device_full_readback_sources")
    captured = sources.Capture(inputs)
    source_proof = sources.check(captured)
    cpp = load("tests/device_value_reference_v1/cpp_readback.py", captured, "device_full_cpp_readback")
    python = load("tests/device_value_reference_v1/collect.py", captured, "device_full_python_readback")
    cases = load("tests/device_value_reference_v1/cases.py", captured, "device_full_result_free_cases")
    subset = load("tests/device_value_reference_v1/subset.py", captured, "device_full_static_input_scope")
    contract_path = "tests/device_value_reference_v1/reference-contract.json"
    contract = json.loads(captured.read(ROOT / contract_path, PINS[contract_path]))
    cpp_directory = directory / "device-value-cpp"
    python_directory = directory / "device-value-python"
    cpp_proof, cpp_actual = cpp.read(cpp_directory, captured)
    common.need(cpp_proof["status"] == "PASS_COMPLETE_DEVICE_CPP_REFERENCE_CUSTODY"
                and set(cpp_actual) == {"cpp_descriptors", "cpp_parser"}
                and len(cpp_actual["cpp_descriptors"]) == 5376 and len(cpp_actual["cpp_parser"]) == 1784,
                "the complete source-bound C++ descriptor and parser reference")
    private = cpp_proof["complete_private_before"]
    prefix = Path(private["prefix"]).resolve(strict=True)
    wheel = Path(private["wheel"]["path"]).resolve(strict=True)
    manifest = Path(cpp_proof["copied_manifest"]["path"]).resolve(strict=True)
    source_directory = Path(cpp_proof["complete_source_evidence_directory"]).resolve(strict=True)
    command = [str(ROOT / "tests/device_value_reference_v1/collect.py"),
        "--prefix", str(prefix), "--wheel", str(wheel), "--copied-manifest", str(manifest),
        "--source-evidence", str(source_directory), "--output", str(python_directory), "--verify-only"]
    previous_argv = sys.argv
    stdout = io.StringIO()
    try:
        sys.argv = command
        with contextlib.redirect_stdout(stdout):
            python_proof = python.main()
    finally:
        sys.argv = previous_argv
    common.need(sys.argv is previous_argv
                and python_proof["status"] == "READ_COMPLETE_DEVICE_PYTHON_REFERENCE_AND_ALL_CUSTODY"
                and python_proof["native_executed_by_reader"] is False
                and python_proof["Torch_executed_by_reader"] is False,
                "whole fixed Python collector pure main completed with exact argv restoration")
    summary = dict(status=python_proof["status"],
        python_requests=python_proof["population"]["python_requests"],
        actual_snapshot_calls=python_proof["population"]["actual_snapshot_calls"],
        complete_actual_records=python_proof["actual_records"])
    common.need(stdout.getvalue() == common.canonical(summary)+"\n",
                "the complete original pure-main result, with bounded stdout and full file evidence")
    for path, expected in python_proof["all_inputs"].items():
        captured.read(path, expected)
    common.need(python_proof["complete_private_installation"] == private
                and python_proof["complete_fixed_sources"] == cpp_proof["complete_upstream_before"]
                and python_proof["complete_actual_observation_report"]["wheel"] ==
                    {key:contract["official_wheel"][key] for key in ("bytes", "sha256")}
                and python_proof["historical_lock_equals_current_inode_required"] is False,
                "both independent actual collectors used one complete fixed private installation/source scope")
    python_raw = captured.read(python_directory / "observed/device-value-python-rows.jsonl",
                               python_proof["actual_records"])
    python_rows = [json.loads(line) for line in python_raw.splitlines()]
    common.need(len(python_rows) == contract["population"]["python_requests"] == 43688,
                "every actual public Python row returned without filtering")
    requests = cases.requests()
    static_scope = subset.declare(requests)
    common.need(subset.partition(requests) ==
                {row["index"]:row["route"] for row in static_scope["rows"]},
                "complete static scope is independent of all recorded outcomes")
    actual = dict(cpp_descriptors=cpp_actual["cpp_descriptors"],
                  cpp_parser=cpp_actual["cpp_parser"], python_rows=python_rows)
    files = {
        "cpp_descriptors": cpp_directory / "observed/device-value-cpp-descriptors.jsonl",
        "cpp_parser": cpp_directory / "observed/device-value-cpp-parser.jsonl",
        "cpp_actual_report": cpp_directory / "observed/device-value-cpp-report.json",
        "cpp_collection": cpp_directory / "device-value-cpp-collection.json",
        "python_rows": python_directory / "observed/device-value-python-rows.jsonl",
        "python_actual_report": python_directory / "observed/device-value-python-report.json",
        "python_collection": python_directory / "device-value-python-collection.json",
    }
    identities = {name:dict(path=str(path), **common.identity(captured.read(path)))
                  for name,path in files.items()}
    processes = cpp_proof["complete_collection_report"]["process_receipts"]
    python_receipt = python_proof["complete_original_process_receipt"]
    common.need(len(processes) == 3
                and len({row["receipt"]["pid"] for row in processes} | {python_receipt["pid"]}) == 4,
                "all four genuinely distinct completed reference child processes")
    population = dict(cpp_descriptors=5376, cpp_parser=1784, python_rows=43688,
        actual_reference_processes=4,
        cpp_descriptor_property_calls=cpp_proof["population"]["descriptor_property_calls"],
        cpp_parser_property_calls=cpp_proof["population"]["parser_property_calls"],
        python_snapshot_calls=python_proof["population"]["actual_snapshot_calls"],
        python_primary_operations=contract["request_census"]["python_primary_operations"],
        cpp_parser_outcomes=cpp_proof["population"]["parser_outcomes"],
        python_operation_outcomes=python_proof["population"]["operation_counts"],
        reference_replay_does_not_add_new_reference_calls=True)
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "the complete reference reader does not import Torch or execute retained binaries")
    proof = dict(schema="heptatorch.device-value.reference-readback.v1",
        status="PASS_COMPLETE_DEVICE_VALUE_REFERENCE_CUSTODY",
        complete_cpp_custody=cpp_proof, complete_python_custody=python_proof,
        population=population, complete_actual_files=identities,
        complete_source_proof=source_proof, complete_source_inputs=source_proof["complete_inputs"],
        complete_static_python_scope=static_scope,
        complete_original_python_pure_main=dict(argv=command,
            stdout=common.identity(stdout.getvalue().encode("utf-8")),
            complete_source=PINS["tests/device_value_reference_v1/collect.py"],
            argv_restored=True, no_readback_file_requested=True),
        all_inputs=captured.recheck(), actual_reference_only=True,
        HIA_executed_by_reader=False, Torch_executed_by_reader=False,
        retained_native_executed=False, public_acceptance_promoted=False,
        value_core_subset_not_selected_here=True,
        frontend_observations_candidate_completion_credit=0)
    return proof, actual
