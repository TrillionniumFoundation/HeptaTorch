"""Validate complete literal copies; full physical Oracle admission stays BLOCKED."""
import gzip
import importlib.util
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_capture_reference_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
QUALIFIED_REFERENCE_SHA = "b93ad00749c5f6c69c5b411fb9e579a565720e60a79d82ea9812122e8a270c37"


def source_paths():
    return {Path(__file__), HERE / "capture.py", HERE / "capture_resource.py",
            HERE / "capture-inputs.json",
            c.ROOT / "tests/rankn_inplace_not_v1/evidence/discovery-v2/cases.json"}


def read(reference, control, lock_path):
    reference, control, lock_path = (Path(p).absolute() for p in (reference, control, lock_path))
    lock = c.read(lock_path)
    c.need(lock["schema"] == "heptatorch.inplace-not.unqualified-primary-literal-copies.v1"
           and lock["runtime_qualified"] is False
           and lock["physical_reference_admission"] == "BLOCKED_REQUIRES_FULL_FRESH_SAME_HOST_READER",
           "explicit unqualified literal-copy scope, never an admitted physical reference")
    c.need(reference == control == Path(lock["copied_root"])
           and lock_path == HERE / "capture-inputs.json",
           "explicit actual byte-copy paths; no rewritten original process or Oracle identity")
    before = c.inventory(reference)
    c.need(set(before) == set(lock["original_records"]), "all five complete original copies and no undeclared additions")
    for name, pin in lock["original_records"].items():
        c.need(c.identity(reference / name) == {key: pin[key] for key in ("bytes", "sha256")},
               (name, "entire preserved original Primary bytes"))
    original = c.read(reference / "discovery-reference-v2.json")
    process = c.read(reference / "discovery-process-v2.json")
    resources = c.read(reference / "discovery-resource-v2.json")
    producer = reference / "discover_reference.py"
    cases = c.ROOT / lock["published_cases"]["path"]
    c.need(c.identity(cases) == {key: lock["published_cases"][key] for key in ("bytes", "sha256")}
           == original["outputs"]["cases.json"], "complete published original289 recipes")
    recipes = c.read(cases)
    qualified = HERE / "reference.py"
    c.need(c.identity(qualified)["sha256"] == QUALIFIED_REFERENCE_SHA,
           "whole unchanged qualified reader; its physical admission is not replaced")
    reader = c.load(qualified, "inplace_capture_original_literal_predicates")
    factory = c.load(HERE / "discover_reference.py", "inplace_capture_original_recipe_generator")
    c.need(c.identity(producer)["sha256"] == reader.PRODUCER
           and producer.read_bytes() == (HERE / "discover_reference.py").read_bytes()
           and recipes == factory.cases() and len(recipes) == 289,
           "entire original collector source and all actual fixed recipes")
    with gzip.open(reference / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    c.need(len(rows) == 578 and c.identity(reference / "observations.jsonl.gz") == original["outputs"]["observations.jsonl.gz"],
           "all original records and complete gzip CRC/EOF")
    successes = errors = 0
    for index, (recipe, operation) in enumerate(itertools.product(recipes, reader.OPERATORS)):
        yes, no = reader.record(rows[index], recipe, operation)
        successes += yes
        errors += no
    c.need(successes == 1140 and errors == 16 and
           original["schema"] == "heptatorch.inplace-not.actual-discovery.v1"
           and original["status"] == "PASS_COMPLETE_ACTUAL_DISCOVERY_CAPTURE"
           and original["cases"] == 289 and original["observation_rows"] == 578
           and original["actual_Torch_calls"] == 1156
           and original["successful_calls"] == successes and original["failed_calls"] == errors,
           "all original actual literal successes and errors retained")
    expected_errors = [dict(id=row["id"], operator=row["operator"], events=[event for event in row["events"] if event["status"] == "error"])
        for row in rows if any(event["status"] == "error" for event in row["events"])]
    c.need(original["errors"] == expected_errors and len(expected_errors) == 8,
           "every complete original error event remains unchanged")
    c.need(original["loaded_members_before"] == original["loaded_members_after"]
           and original["torch_version"] == factory.TORCH_VERSION and original["torch_git"] == factory.TORCH_GIT
           and original["cpu_capability"] == "AVX2" and process["exit_code"] == 0
           and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr_bytes"] == 0
           and resources["actual_process_resource_violation"] is resources["final_resource_violation"] is None,
           "complete original reported identity and process receipts, not a fresh H execution")
    missing = []
    for path in original["loaded_members_before"]:
        if not Path(path).is_file():
            missing.append(path)
    c.need(c.inventory(reference) == before and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
           "all copies remain unchanged; no Torch import")
    proof = dict(schema="heptatorch.inplace-not.unqualified-literal-copy-reader.v1",
        status="BLOCKED_PHYSICAL_ORACLE_ADMISSION_LITERAL_COPIES_VALIDATED",
        physical_reference_admission="BLOCKED_REQUIRES_FULL_FRESH_SAME_HOST_READER",
        runtime_qualified=False, full_qualified_reference_reader_executed=False,
        original_qualified_reference_source=dict(path=str(qualified), **c.identity(qualified)),
        original_complete_report=original, original_complete_process_receipt=process,
        original_complete_resource_receipt=resources,
        full_original_literal_copies=before, source_lock=dict(path=str(lock_path), **c.identity(lock_path)),
        missing_current_original_host_library_paths=missing,
        original_complete_process_stream_bytes_materialized_here=False,
        original_complete_maps_files_materialized_here=False,
        original_physical_loaded_library_identity_admitted=False,
        actual_calls_recorded_on_original_primary=1156, cases=289, records=578, successes=1140, errors=16,
        literal_numeric_and_alias_snapshot_predicates_unchanged=True,
        recorded_argv_paths_and_report_bytes_rewritten=False,
        actual_Torch_executed_here=False, runtime_executed_by_reader=False)
    return rows, proof
