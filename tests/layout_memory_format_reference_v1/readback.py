"""Independent pure readback of both complete actual-device reference collectors."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
PINS = {
  "tests/layout_memory_format_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/layout_memory_format_reference_v1/sources.py": {
    "bytes": 9422,
    "sha256": "318a1aedf503e4554aecc725c93bd207b24317ed7f1a5414a535b46c2375216f"
  },
  "tests/layout_memory_format_reference_v1/cpp_readback.py": {
    "bytes": 19004,
    "sha256": "9b92fc1a460356205829fb81da1d7ace299cee764bf1a4e6631dbc9faac3d009"
  },
  "tests/layout_memory_format_reference_v1/collect.py": {
    "bytes": 19639,
    "sha256": "933f6151d0dd2e72aa2c726c5951337b8fea0d94dc1ff410bf0a71e971c7b651"
  },
  "tests/layout_memory_format_reference_v1/reference-contract.json": {
    "bytes": 18102,
    "sha256": "649bee4ff2bf04a0e63f459e238892ca408f0bcf89c7a24cb448417d59769ac9"
  },
  "tests/layout_memory_format_reference_v1/cases.py": {
    "bytes": 7925,
    "sha256": "4559ed8454f1ddd505d7571bdd72502dea8b24b532610843116de51714d0b70c"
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
    common = load("tests/layout_memory_format_reference_v1/common.py", inputs, "device_full_readback_common")
    sources = load("tests/layout_memory_format_reference_v1/sources.py", inputs, "device_full_readback_sources")
    captured = sources.Capture(inputs)
    source_proof = sources.check(captured)
    cpp = load("tests/layout_memory_format_reference_v1/cpp_readback.py", captured, "device_full_cpp_readback")
    python = load("tests/layout_memory_format_reference_v1/collect.py", captured, "device_full_python_readback")
    cases = load("tests/layout_memory_format_reference_v1/cases.py", captured, "device_full_result_free_cases")
    contract_path = "tests/layout_memory_format_reference_v1/reference-contract.json"
    contract = json.loads(captured.read(ROOT / contract_path, PINS[contract_path]))
    cpp_directory = directory / "cpp"
    python_directory = directory / "python"
    cpp_proof, cpp_actual = cpp.read(cpp_directory, captured)
    common.need(cpp_proof["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_CPP_REFERENCE_CUSTODY"
                and set(cpp_actual) == {"cpp_rows"} and len(cpp_actual["cpp_rows"]) == 24,
                "all complete source-bound C++ enum/alias/count observations")
    private = cpp_proof["complete_private_before"]
    prefix = Path(private["prefix"]).resolve(strict=True)
    wheel = Path(private["wheel"]["path"]).resolve(strict=True)
    manifest = Path(cpp_proof["copied_manifest"]["path"]).resolve(strict=True)
    source_directory = Path(cpp_proof["complete_source_evidence_directory"]).resolve(strict=True)
    command = [str(ROOT / "tests/layout_memory_format_reference_v1/collect.py"),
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
                and python_proof["status"] == "READ_COMPLETE_LAYOUT_MEMORY_FORMAT_PYTHON_REFERENCE_AND_ALL_CUSTODY"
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
    python_raw = captured.read(python_directory / "observed/layout-memory-format-python-rows.jsonl",
                               python_proof["actual_records"])
    python_rows = [json.loads(line) for line in python_raw.splitlines()]
    common.need(len(python_rows) == contract["population"]["python_requests"] == 7043,
                "every actual public Python row returned without filtering")
    binding_path = python_directory / "observed/layout-memory-format-python-bindings.json"
    python_bindings = json.loads(captured.read(binding_path,
        python_proof["population"]["complete_binding_records"]))
    common.need(python_bindings == python_proof["population"]["complete_actual_binding_summary"]
                and cases.census() == contract["request_census"],
                "entire raw namespace/type-dictionary metadata independently reconstructed by the pure row reader")
    actual = dict(cpp_rows=cpp_actual["cpp_rows"],
                  python_rows=python_rows, python_bindings=python_bindings)
    files = {
        "cpp_rows": cpp_directory / "observed/layout-memory-format-cpp-rows.jsonl",
        "cpp_actual_report": cpp_directory / "observed/layout-memory-format-cpp-report.json",
        "cpp_collection": cpp_directory / "layout-memory-format-cpp-collection.json",
        "python_rows": python_directory / "observed/layout-memory-format-python-rows.jsonl",
        "python_bindings": binding_path,
        "python_actual_report": python_directory / "observed/layout-memory-format-python-report.json",
        "python_collection": python_directory / "layout-memory-format-python-collection.json",
    }
    identities = {name:dict(path=str(path), **common.identity(captured.read(path)))
                  for name,path in files.items()}
    processes = cpp_proof["complete_collection_report"]["process_receipts"]
    python_receipt = python_proof["complete_original_process_receipt"]
    common.need(len(processes) == 3
                and len({row["receipt"]["pid"] for row in processes} | {python_receipt["pid"]}) == 4,
                "all four genuinely distinct completed reference child processes")
    population = dict(cpp_rows=24, cpp_requests=24, python_rows=7043,
        cpp_enum_rows=12, cpp_alias_rows=10, cpp_count_rows=2,
        actual_reference_processes=4,
        actual_enum_stream_calls=cpp_proof["population"]["actual_enum_stream_calls"],
        actual_enum_hash_calls=cpp_proof["population"]["actual_enum_hash_calls"],
        python_snapshot_calls=python_proof["population"]["actual_snapshot_calls"],
        python_metadata_snapshot_calls=python_proof["population"]["metadata_snapshot_calls"],
        actual_total_python_value_calls=python_proof["population"]["actual_total_python_value_calls"],
        python_serialization_subcalls=python_proof["population"]["serialization_subcalls"],
        python_mutation_cleanup_calls=python_proof["population"]["mutation_cleanup_calls"],
        serialization_subcalls_overlap_primary_requests=True,
        python_primary_operations=contract["request_census"]["python_operations"],
        cpp_outcomes=cpp_proof["population"]["cpp_outcomes"],
        python_operation_outcomes=python_proof["population"]["operation_counts"],
        reference_replay_does_not_add_new_reference_calls=True)
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "the complete reference reader does not import Torch or execute retained binaries")
    proof = dict(schema="heptatorch.layout-memory-format.reference-readback.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_CUSTODY",
        complete_cpp_custody=cpp_proof, complete_python_custody=python_proof,
        population=population, complete_actual_files=identities,
        complete_source_proof=source_proof, complete_source_inputs=source_proof["complete_inputs"],
        complete_result_free_request_census=cases.census(),
        complete_original_python_pure_main=dict(argv=command,
            stdout=common.identity(stdout.getvalue().encode("utf-8")),
            complete_source=PINS["tests/layout_memory_format_reference_v1/collect.py"],
            argv_restored=True, no_readback_file_requested=True),
        all_inputs=captured.recheck(), actual_reference_only=True,
        HIA_executed_by_reader=False, Torch_executed_by_reader=False,
        retained_native_executed=False, public_acceptance_promoted=False,
        metadata_ABI_not_packed_or_qualified_here=True,
        frontend_observations_candidate_completion_credit=0)
    return proof, actual
