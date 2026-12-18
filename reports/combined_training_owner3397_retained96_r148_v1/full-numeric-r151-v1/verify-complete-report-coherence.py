"""Independently verify complete retained96 native/replay JSON and fixed observations.

This is data validation of original completed jobs. It executes neither Torch nor
the native runtime and does not replace the original raw-frame replay engine.
"""
import base64
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "complete-numeric-reports"
SOURCE = "dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a"
NATIVE = "e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98"
PINS = {
    "native": (43166933, "cba79b389417c9cab6a4c9e3dab50626e581f8c253027ebb56352e3a6013cbc8"),
    "replay": (43166950, "cf83818bd7bd28b135853bda5c37b566e30731bed7f17e4cfa3b461d9af195dc"),
}
def need(value, message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def load(path):
    return json.loads(path.read_bytes(), parse_int=int, parse_float=Decimal)
raw = {mode: (OUT / (mode + ".json")).read_bytes() for mode in PINS}
for mode, (size, digest) in PINS.items():
    need(pin(raw[mode]) == {"bytes": size, "sha256": digest}, mode + " complete original bytes")
reports = {mode: json.loads(value, parse_int=int, parse_float=Decimal) for mode, value in raw.items()}
a, b = reports["native"], reports["replay"]
allowed = {
    "mode": ("native", "replay"),
    "native_executed_here": (True, False),
    "schema": ("heptatorch.f64-retained-optimizer.native.v1", "heptatorch.f64-retained-optimizer.replay.v1"),
    "status": ("PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS",
               "PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS_FULL_RAW_REPLAY"),
}
need(set(a) == set(b), "all root fields present")
census = Counter()
def same(x, y, path):
    need(type(x) is type(y), "JSON type differs: " + path)
    if isinstance(x, dict):
        need(set(x) == set(y), "object keys differ: " + path)
        census["objects"] += 1
        for k in x:
            same(x[k], y[k], path + "/" + k)
    elif isinstance(x, list):
        need(len(x) == len(y), "array length differs: " + path)
        census["arrays"] += 1
        for i, (u, v) in enumerate(zip(x, y)):
            same(u, v, path + "/" + str(i))
    else:
        need(x == y, "value differs: " + path)
        census["scalar_fields"] += 1
        if type(x) is int and abs(x) > 2**53:
            census["integers_outside_binary64_exact_range"] += 1
for k in a:
    if k in allowed:
        need((a[k], b[k]) == allowed[k], "only explicit execution metadata differs: " + k)
    else:
        same(a[k], b[k], "/" + k)
need(a["source_sha256"] == SOURCE and a["native_sha256"] == NATIVE, "old dd5/e60 runtime binding")
for key, expected in {
    "cases": 96, "sessions": 96, "failed_cases": 0, "frames": 15320,
    "owner_reads": 42208, "mapping_reads": 2992, "prefix_rollbacks": 1464,
    "actual_backward_calls": 160, "actual_forward_calls": 112,
    "actual_optimizer_constructor_rejections": 16, "actual_sgd_calls": 80,
    "actual_zero_inplace_calls": 32, "actual_zero_none_calls": 32,
    "genuine_Saved_errors": 16,
}.items():
    need(a[key] == expected, "original population count: " + key)
for key in (
    "all16_consumer_Saved_refusals_observed",
    "all_SGD_gradient_zero_and_Version_interactions_observed",
    "all_Saved_retain_and_lifetime_fields_observed",
    "all_frames_and_Owner_bytes_preserved",
    "original_Model84words8tables_unchanged",
    "source_reference_and_cold_inputs_unchanged",
    "no_broader_rank_layout_or_resource_contract_qualification_claimed",
):
    need(a[key] is True, "original result gate: " + key)
need(a["Torch_executed_here"] is False and a["full_pytorch_rewrite_complete"] is False, "original scope flags")
ref_raw = (ROOT / "complete-reports/fixed-reference-observations.jsonl").read_bytes()
need(pin(ref_raw) == {"bytes": 3566084, "sha256": "c3d845accded51dda17e85a76e0190e91ad0de752e3e317cfb8ffefd3118edf8"}, "all fixed reference observations")
ref_lines = ref_raw.splitlines()
need(len(ref_lines) == len(a["results"]) == 96, "complete 96-case sequence")
case_rows = []
totals = Counter()
for i, (line, case) in enumerate(zip(ref_lines, a["results"])):
    ref = json.loads(line, parse_int=int, parse_float=Decimal)
    r, transport = case["result"], case["transport"]
    generations = r["actual_reference_generations"]
    need(r["id"] == ref["id"] == generations["id"], "same original case order")
    need(generations["input_sha256"] == ref["input_sha256"], "same fixed case input")
    need(generations["reference_observation_sha256"] == hashlib.sha256(line).hexdigest(), "whole original reference row")
    need(generations["all_live_initial_and_held_gradient_identities_preserved"] is True, "all original retained TensorImpl identities")
    need(generations["expected_tensor_values_or_layouts_calculated"] is False, "no computed substitute reference")
    need(r["status"] == "PASS_F64_RETAINED_OPTIMIZER_INTERACTION_CASE", "original case status")
    need(r["expected_numerical_values_or_layouts_calculated_by_host"] is False, "original host-computation flag")
    need(r["original_Model_body_unchanged"] is True and r["graph_alive_across_all_SGD_steps"] is True, "original Model and retained graph")
    owner = r["complete_owner_contract"]
    for key in ("all84_descriptor_words_and_all8_tables_checked",
                "all_Saved_Storage_Version_references_checked", "complete_objects_reclaimed"):
        need(owner[key] is True, "complete original Owner predicate")
    need(r["actual_events"] == ref["calls"] == len(ref["results"]) == len(r["events"]), "all reference/native events")
    for key in ("actual_backward_calls", "actual_sgd_calls", "actual_zero_inplace_calls",
                "actual_zero_none_calls", "actual_optimizer_constructor_rejections"):
        need(r[key] == ref[key], "reference event count: " + key)
        totals[key] += r[key]
    for j, (event, expected) in enumerate(zip(r["events"], ref["results"])):
        need(event["action"] == expected["action"], "same event action")
        need(event["status"] == expected["status"], "same event outcome")
        need(event["complete_raw_contract"] is True, "original full raw event contract")
    for control in r["controls"]:
        need(control["complete_owner_rollback"] is True, "original whole Owner rollback")
        if control["status"] == 4:
            need(control["complete_mapping_rollback"] is True, "original allocated-prefix mapping rollback")
    totals["events"] += len(r["events"])
    totals["checks"] += r["checks"]
    totals["prefix_rollbacks"] += r["successful_prefix_rollbacks"]
    totals["genuine_expected_errors"] += r["genuine_expected_errors"]
    totals["genuine_saved_errors"] += r["genuine_saved_errors"]
    totals["owner_observations"] += len(owner["observations"])
    for key, value in transport.items():
        totals[key] += value
    case_rows.append({"id": r["id"], "input_sha256": ref["input_sha256"],
                      "reference_observation_sha256": hashlib.sha256(line).hexdigest(),
                      "events": len(r["events"]), "checks": r["checks"],
                      "transport": transport, "whole_native_replay_case_equal": True})
need(len({x["id"] for x in case_rows}) == 96 and totals["events"] == 320, "all unique original cases/events")
for key in ("frames", "owner_reads", "mapping_reads", "prefix_rollbacks"):
    need(totals[key] == a[key], "complete case totals: " + key)
direct_chunks = []
for mode in ("native", "replay"):
    for p in sorted((ROOT / "transport").glob(mode + "-full-report-chunk-*.json")):
        q = json.loads(p.read_bytes())
        data = base64.b64decode(q["data_base64"], validate=True)
        need(hashlib.sha256(data).hexdigest() == q["chunk_sha256"], "original direct range SHA")
        need(raw[mode][q["offset"]:q["next_offset"]] == data, "independent raw range equals gzip recovery")
        direct_chunks.append({"mode": mode, "offset": q["offset"], "bytes": len(data),
                              "sha256": q["chunk_sha256"]})
result = {
    "schema": "heptatorch.retained96.complete-report-coherence.v1",
    "status": "PASS_COMPLETE_NATIVE_REPLAY_REPORTS_AND_FIXED_REFERENCE_IDENTITY",
    "source_sha256": SOURCE, "native_sha256": NATIVE,
    "complete_reports": {k: pin(v) for k, v in raw.items()},
    "reference_observations": pin(ref_raw),
    "complete_native_replay_results_identical": True,
    "only_root_differences": {k: list(v) for k, v in allowed.items()},
    "exact_json_census": dict(census), "totals": dict(totals), "cases": case_rows,
    "independent_direct_read_ranges": direct_chunks,
    "scope": {
        "original_native_job": "1a287e78377-774e-4851",
        "original_raw_replay_job": "1a287ef01db-774e-489a",
        "two_completed_report_copy_job": "1a28825d137-774e-4a44",
        "native_or_Torch_executed_by_this_verifier": False,
        "original_raw_frame_comparator_reexecuted_by_this_verifier": False,
        "new_a38_runtime_qualified_by_this_evidence": False,
        "whole_raw_directory_archive_4903_status": "UNKNOWN",
        "whole_raw_directory_archive_included": False,
        "historical_local_git_bundle_recovered": False,
        "all_27_full_source_and_request_files_recovered_from_remote": True,
        "full_pytorch_rewrite_complete": False,
    },
}
(OUT / "complete-report-coherence.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({"status": result["status"], "census": result["exact_json_census"],
                  "totals": result["totals"], "cases": len(case_rows),
                  "direct_ranges": len(direct_chunks)}))

