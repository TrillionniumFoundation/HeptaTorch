#!/usr/bin/env python3
"""Replay every original720 legacy lifecycle predicate and current60011 control on the exact2454 image."""
import argparse
import json
import sys

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "663d253ca835d7707ba6a8ff89cfb54f077b533aa202a766c7f7ea2df290ddd0"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

native = admission.lifecycle.admission.load(HERE / "native.py", "f32_lifecycle_all_recorded_predicates",
                        "647a2acf39a550198a81e7db1e0126d60d98eed35e57dcac629cb34dd43e9e3e")
lifecycle, s, reader = native.lifecycle, native.s, native.reader
inventory, json_lines = lifecycle.original_replay.inventory, lifecycle.original_replay.json_lines
SUCCESS = "PASS_COMPLETE_DEFAULT720_CURRENT_PROTOCOL_PHYSICAL_REPLAY"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "host unoptimized Python -I -S -B")
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    s.need(report["schema"] == "heptatorch.f32-default-current-protocol.native720.v1"
           and report["status"] == native.SUCCESS
           and report["factory_mode"] == admission.DEFAULT_MODE
           and report["actual_backward_interface"] == "legacy57-217-221" and report["native_executed"] is True
           and report["actual_torch_comparison"] is True and report["all_inputs_unchanged"] is True,
           "complete actual native720 differential lifecycle evidence")
    binary, candidate = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = native.bind(binary, candidate)
    s.need(build == report["build"] == report["post_execution_build"]
           and report["complete_build_equal_after_execution"] is True,
           "same complete cold source, exact ELF and every paired build artifact")
    source_proof, predicates = native.admission.frozen_source_inverses(), native.predicates()
    code_stability = native.derive.code_reference_stability()
    constant_controls = native.derive.code_constant_controls()
    s.need(source_proof == report["source_inverses"] == report["post_execution_source_inverses"]
           and predicates == report["actual_predicates"] == report["post_execution_actual_predicates"]
           and report["complete_predicate_code_equal_after_execution"] is True
           and native.derive.assert_actual_module(native)
               == report["actual_entry_code"] == report["post_execution_actual_entry_code"]
           and native.admission.query_abi(build)
               == report["native_query_abi"] == report["post_execution_native_query_abi"]
           and code_stability == report["complete_CodeType_reference_stability"]
           and constant_controls == report["complete_typed_constant_controls"],
           "all complete original source inverses and actual physical/numerical callable CodeTypes")
    entry_code = native.derive.assert_actual_module(sys.modules[__name__])
    recipes = native.cases.cases()
    observations, reference = reader.read(args.reference, recipes, admission.DEFAULT_MODE)
    s.need(reference == report["reference"]
           and len(recipes) == len(observations) == report["cases"] == report["planned_cases"] == 720
           and native.cases.digest(recipes) == report["population_sha256"]
           and native.cases.coverage(recipes) == report["coverage"],
           "entire exact actual720 numerical recipe and phase population")
    required = {path.relative_to(ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == required, "complete old and current producer census")
    for relative, expected in report["sources"].items():
        raw = (root / "producer" / relative).read_bytes()
        s.need(s.sha(raw) == expected and raw == (ROOT / relative).read_bytes(),
               "all complete original and current producer files are byte-identical")
    results = json_lines(root / "cases.jsonl")
    s.need(len(results) == len(recipes), "all720 serialized native trajectories retained")
    expected_names = [f"batch-{index:04d}" for index in range(23)] + ["controls"]
    s.need([row["directory"] for row in report["sessions"]] == expected_names,
           "all twenty-four complete native sessions")
    cursor, replayed = 0, []
    for session in report["sessions"][:-1]:
        run = lifecycle.Replay(root / session["directory"], build)
        for _ in range(min(32, len(recipes) - cursor)):
            row = native.execute(run, recipes[cursor], observations[cursor])
            row["session"] = session["directory"]
            # Normalize the complete JSON representation; no fields or predicates are omitted.
            s.need(json.loads(reader.canonical(row)) == results[cursor],
                   "all raw-owner, graph, gradient and numerical observations replay exactly")
            cursor += 1
        replayed.append(run.finish(session))
        print(reader.canonical(dict(completed=cursor, planned=len(recipes))), flush=True)
    run = lifecycle.Replay(root / "controls", build)
    s.need(native.controls(run) == report["controls"], "all retained v2 requests and current v3 protocol controls replay")
    replayed.append(run.finish(report["sessions"][-1]))
    s.need(cursor == 720 and report["backward_successes"] == 4320
           and report["rolled_back_backward_requests"] == 2160
           and report["total_native_backward_requests"] == 6480
           and report["full_lifetime_phases"] == 12960
           and report["private_leaf_backward_successes"] == 1440
           and report["private_intermediate_backward_successes"] == 720,
           "entire actual forward/backward/private-lifetime and transaction populations")
    for field in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(item[field] for item in replayed) == report[field], "complete physical " + field)
    s.need(report["rollback_frames"] == 5801, "all complete error frames retained and physically replayed")
    post_build = native.bind(binary, candidate)
    post_sources = native.admission.frozen_source_inverses()
    post_predicates = native.predicates()
    post_entry_code = native.derive.assert_actual_module(sys.modules[__name__])
    s.need(post_build == build and post_sources == source_proof
           and post_predicates == predicates and post_entry_code == entry_code
           and native.derive.code_reference_stability() == code_stability
           and native.derive.code_constant_controls() == constant_controls
           and reader.read(args.reference, recipes, admission.DEFAULT_MODE)[1] == reference
           and inventory(root) == originals,
           "all complete source, code, build, reference and original evidence bytes remain unchanged")
    result = dict(schema="heptatorch.f32-default-current-protocol.readback720.v1",
        status=SUCCESS, cases=cursor, backward_successes=4320,
        factory_mode=admission.DEFAULT_MODE, actual_backward_interface="legacy57-217-221",
        rolled_back_backward_requests=2160, total_native_backward_requests=6480,
        full_lifetime_phases=12960, build=build, reference=reference, source_inverses=source_proof,
        actual_predicates=predicates, actual_reader_code=entry_code, native_query_abi=report["native_query_abi"],
        post_execution_build=post_build, post_execution_source_inverses=post_sources,
        post_execution_actual_predicates=post_predicates, post_execution_actual_reader_code=post_entry_code,
        complete_build_equal_after_execution=post_build == build,
        complete_predicate_code_equal_after_execution=post_predicates == predicates,
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        coverage=native.cases.coverage(recipes),
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in replayed),
        frames=sum(row["frames"] for row in replayed), owner_observations=sum(row["owner_observations"] for row in replayed),
        rollback_frames=sum(row["rollback_frames"] for row in replayed),
        complete_original_files=len(originals), complete_original_bytes=sum(row["bytes"] for row in originals.values()),
        original_inventory=originals, sessions=replayed, original_report=reader.identity(root / "report.json"),
        actual_torch_comparison=True, native_executed_by_reader=False, torch_executed_by_reader=False,
        original_evidence_modified=False, complete_JSON_ABI_normalized_without_projection=True,
        full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "report.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(reader.canonical({key: result[key] for key in
        ("status", "cases", "backward_successes", "full_lifetime_phases",
         "complete_owner_bytes_read", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
