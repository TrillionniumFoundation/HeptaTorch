#!/usr/bin/env python3
"""Recheck exact original populations from complete independently replayed batches."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_original_cast_aggregate_records", HERE / "records.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def terminal(record, native):
    R.require(record["exit_code"] == 0 and record["clean_eof"] and record["process_stopped"]
              and record["error"] is None and record["cleanup_errors"] == []
              and record["stderr"]["bytes"] == record["stdout_after_responses"]["bytes"] == 0,
              "every original and replay child must terminate cleanly")
    R.require(record["binary_before"] == record["binary_after"] == native,
              "every child must execute the same bound native image")
    R.require(record["attempted_frames"] == record["completed_frames"] > 0,
              "every attempted native frame must complete")


def verify_recovery(directory, report):
    """Independently bind a fresh observed replay to every retained attempt byte."""
    index_path = directory / "RECORDED_ATTEMPT_INDEX.json"
    raw = R.read_regular(index_path)
    R.require(R.identity(raw) == {k: report["recorded_attempt_index"][k] for k in ("bytes", "sha256")},
              "retained attempt index binding")
    index = R.parse_json(raw)
    R.require(index["complete_readback_verified"] is True and index["original_attempt_status_not_rewritten"] is True
              and report["recorded_attempt_status_not_rewritten"] is True, "original attempt remains separately recorded")
    archive = R.member(directory, index["archive"]["file"])
    R.require(R.identity(R.read_regular(archive, 1 << 30))
              == {k: index["archive"][k] for k in ("bytes", "sha256")}, "whole retained attempt archive binding")
    retained = {}
    with tarfile.open(archive, "r:xz") as tar:
        members = tar.getmembers()
        R.require(len(members) == len(index["members"]) and {m.name for m in members} == set(index["members"]),
                  "complete retained attempt inventory")
        for member in members:
            R.require(member.isfile(), "retained archive regular file")
            with tar.extractfile(member) as stream:
                digest, size = hashlib.sha256(), 0
                chunks = [] if member.name in ("START.json", "SELECTED_CASES.json", "CASE_OBSERVATIONS.jsonl",
                                               "batches/0000/native/transport.json") else None
                for block in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(block)
                    size += len(block)
                    if chunks is not None:
                        chunks.append(block)
            R.require({"bytes": size, "sha256": digest.hexdigest()} == index["members"][member.name],
                      "complete retained attempt member readback")
            if chunks is not None:
                retained[member.name] = b"".join(chunks)
    old = R.parse_json(retained["START.json"])
    for key in ("native", "client_root", "client_role", "client14", "source_index", "driver_files",
                "population", "selected_case_ids", "original_reference_pins", "bounds"):
        R.require(report[key] == old[key], "fresh recovery preserves original binding: " + key)
    R.require(retained["SELECTED_CASES.json"] == R.read_regular(directory / "SELECTED_CASES.json")
              and retained["CASE_OBSERVATIONS.jsonl"] == R.read_regular(directory / "CASE_OBSERVATIONS.jsonl"),
              "fresh selected rows and complete observation/release journal equal retained original")
    R.require(len(report["batches"]) == 1 and len(report["actual_children"]) == 1,
              "one fresh native observer process for one original bounded batch")
    batch = report["batches"][0]
    original_terminal = R.parse_json(retained["batches/0000/native/transport.json"])
    R.require(original_terminal == batch["native_terminal"], "retained complete native terminal")
    fresh_terminal = R.parse_json(R.read_regular(directory / "batches/0000/native/transport.json"))
    R.require(fresh_terminal == batch["replay"]["terminal"]
              and batch["replay"]["mode"] == "original_observers_driving_fresh_native"
              and batch["replay"]["original_observations_recomputed"] is True
              and batch["replay"]["recorded_observations_equal"] is True, "fresh native observer replay binding")
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
        R.require(original_terminal[name] == fresh_terminal[name]
                  == index["members"]["batches/0000/native/" + name]
                  == R.identity(R.read_regular(directory / "batches/0000/native" / name, 1 << 30)),
                  "whole original/fresh wire and event bytes equal")
    R.require(report["recorded_attempt_final_report_present"] == index["original_final_report_present"]
              == ("REPORT.json" in index["members"]), "no reconstructed prior final report")
    R.require(report["recovery_driver"]["file"] == "replay_observed.py"
              and R.identity(R.read_regular(HERE / "replay_observed.py"))
              == {k: report["recovery_driver"][k] for k in ("bytes", "sha256")}, "exact recovery driver")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records-package", type=Path, required=True)
    parser.add_argument("--population", choices=("all3043", "half318", "highrank196"), required=True)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    R.require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
              and not sys.flags.optimize, "run with python3 -I -S -B")
    plan, expected = R.load_population(args.records_package.absolute())
    observer, custody = R.load_observer(args.records_package.absolute())
    selected = R.select_cases(plan, args.population)
    selected_ids = [c["id"] for c in selected]
    population = {c["id"]: c for c in selected}
    seen, reports, batches, execution_modes = {}, [], [], []
    common = None
    totals = {"cases": 0, "observed": 0, "matched": 0, "mismatched": 0,
              "fields": 0, "errors": 0, "values": 0}
    for directory in args.run:
        directory = directory.absolute()
        raw_report = R.read_regular(directory / "REPORT.json")
        report = R.parse_json(raw_report)
        recovered = report["schema"] == "heptatorch.current-host-original-observed-recovery.v1"
        R.require(report["status"] in (("PASS_RECOVERED_CURRENT_HOST_ORIGINAL_CASE_COMPARISON",
                                         "FAIL_RECOVERED_CURRENT_HOST_ORIGINAL_CASE_DIFFERENCES") if recovered else
                                        ("PASS_CURRENT_HOST_ORIGINAL_CASE_COMPARISON",
                                         "FAIL_CURRENT_HOST_ORIGINAL_CASE_DIFFERENCES")),
                  "only complete native execution can join an aggregate")
        R.require(report["population"] == args.population and report["native_executed"] is True
                  and report["Torch_executed"] is False and report["Python_numerical_fallback"] is False,
                  "one frozen population and real native execution required")
        binding = {k: report[k] for k in ("client_role", "client14", "source_index", "driver_files",
                                        "original_reference_pins", "bounds")}
        binding["native"] = {k: report["native"][k] for k in ("bytes", "sha256")}
        if common is None:
            common = binding
        R.require(binding == common, "batch native/client/source/observer/resource identities differ")
        present = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
        R.require(present == set(report["artifacts"]) | {"REPORT.json"}, "whole run artifact inventory differs")
        for name, pin in report["artifacts"].items():
            R.require(R.identity(R.read_regular(R.member(directory, name), 1 << 30)) == pin,
                      "complete archived run member differs: " + name)
        if recovered:
            verify_recovery(directory, report)
        rows = R.parse_json(R.read_regular(directory / "OBSERVATIONS.json"))
        cases = R.parse_json(R.read_regular(directory / "SELECTED_CASES.json"))
        ids = report["selected_case_ids"]
        R.require(ids and ids == sorted(set(ids)) and ids == [r["case_id"] for r in rows],
                  "complete original ordering within each run")
        R.require(set(ids) <= set(population) and cases == [population[i] for i in ids],
                  "selected plan differs from the frozen original rows")
        recomputed = {k: 0 for k in totals}
        for row in rows:
            number = row["case_id"]
            R.require(number not in seen, "duplicate original case across independent runs")
            ds = observer["diff"](expected[number], row)
            seen[number] = R.identity(R.encoded(row))
            recomputed["cases"] += 1
            recomputed["observed"] += 1
            recomputed["matched" if not ds else "mismatched"] += 1
            recomputed["fields"] += len(ds)
            recomputed["errors" if row["kind"] == "error" else "values"] += 1
        R.require(recomputed == report["counts"], "independent original comparison changed run counts")
        batch_ids = []
        for batch in report["batches"]:
            R.require(batch["status"] == "PASS_CURRENT_HOST_RELEASE_AUDIT_AND_WHOLE_WIRE_REPLAY"
                      and batch["audit_after_release"] is True
                      and batch["replay"]["whole_requests_responses_equal"] is True,
                      "complete release, audit and wire replay required for every batch")
            terminal(batch["native_terminal"], binding["native"])
            terminal(batch["replay"]["terminal"], binding["native"])
            R.require(batch["replay"]["frames"] == batch["native_terminal"]["completed_frames"]
                      == batch["replay"]["terminal"]["completed_frames"], "whole frame population replay")
            batch_ids.extend(batch["case_ids"])
            batches.append({"case_ids": batch["case_ids"], "run": str(directory),
                            "native_frames": batch["native_terminal"]["completed_frames"]})
        R.require(batch_ids == ids and len(report["actual_children"]) == (1 if recovered else 2) * len(report["batches"]),
                  "complete case/batch/process population")
        reports.append({"path": str(directory / "REPORT.json"), **R.identity(raw_report)})
        execution_modes.append({"run": str(directory), "status": report["status"],
                                "mode": "fresh_original_observers_against_retained_native_wire" if recovered else "original_native_and_raw_wire_replay",
                                "actual_new_children": len(report["actual_children"]),
                                "retained_complete_native_processes": len(report["batches"]) if recovered else 0,
                                "recovery_bounds": report.get("recovery_bounds"),
                                "recorded_attempt_final_report_present": report.get("recorded_attempt_final_report_present")})
        for key in totals:
            totals[key] += recomputed[key]
    R.require(sorted(seen) == selected_ids, "aggregate must cover every original case exactly once")
    batches.sort(key=lambda batch: batch["case_ids"][0])
    R.require([b["case_ids"] for b in batches] == [selected_ids[i:i + 128] for i in range(0, len(selected_ids), 128)],
              "independent batches must preserve the original 128-case boundaries")
    uses_recovery = any(row["retained_complete_native_processes"] for row in execution_modes)
    result = {"schema": "heptatorch.current-host-original-cast-aggregate.v1",
              "status": (("PASS_CURRENT_HOST_COMPLETE_ORIGINAL_POPULATION_WITH_RECORDED_REPLAY_RECOVERY" if uses_recovery else
                          "PASS_CURRENT_HOST_COMPLETE_ORIGINAL_POPULATION") if totals["mismatched"] == 0
                         else "FAIL_CURRENT_HOST_COMPLETE_ORIGINAL_POPULATION_DIFFERENCES"),
              "population": args.population, "counts": totals, "binding": common, "reports": reports,
              "case_ids": selected_ids, "observation_identities_by_case": seen, "batches": batches,
              "complete_exact_population": True, "original_batch_boundaries_preserved": True,
              "all_members_verified": True, "strict_comparison_independently_recomputed": True,
              "all_batches_clean_release_audit_and_whole_wire_replay": True,
              "execution_modes": execution_modes, "uses_recorded_replay_recovery": uses_recovery,
              "interrupted_attempt_statuses_preserved": True,
              "full_physical_Owner_gate": False, "historical_supervisor_replayed": False,
              "full_SOURCE_admission": False, "full_PyTorch_qualification": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    receipt = R.write_new(args.output, result)
    print(json.dumps({"status": result["status"], "counts": totals, "report": receipt}, sort_keys=True))
    return 0 if totals["mismatched"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
