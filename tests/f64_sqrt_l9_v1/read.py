#!/usr/bin/env python3
"""Reexecute all51 comparisons from complete retained raw frames and Owner bytes, without native or Torch."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import compare
import engine
import evidence

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--records", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "all pure predicates and isolated imports")
    records, out = args.records.resolve(strict=True), args.output.absolute()
    binding.need(not out.is_relative_to(records) and not records.is_relative_to(out), "independent pure output")
    out.mkdir(parents=True, exist_ok=False)
    inputs, attempts = binding.Inputs(), []
    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp", "os.fork", "os.forkpty"}:
            attempts.append(event)
            raise RuntimeError("no process during complete F64 pure replay")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch during F64 pure replay")
    sys.addaudithook(audit)
    result = dict(schema="heptatorch.f64-sqrt-runtime2475.complete-raw-replay.v1", status="FAIL_INCOMPLETE",
        native_executed=False, Torch_executed=False, original_records_modified=False,
        original_numerical_failure_reclassified=False, comparison_contract=compare.CONTRACT)
    try:
        inventory = binding.census(records, inputs)
        native_raw = inputs.bind(records / "report.json")
        report = json.loads(native_raw)
        binding.need(report["schema"] == "heptatorch.f64-sqrt-runtime2475.native.v1"
            and report["status"] in ("PASS_COMPLETE_ACTUAL_F64_SQRT51", "FAIL")
            and report["cases"] == len(report["results"]) == 51
            and report["source_sha256"] == binding.SOURCE and report["native_sha256"] == binding.IMAGE
            and report["comparison_contract"] == compare.CONTRACT and report["all_inputs_unchanged"] is True
            and report["native_executed"] is True and report["Torch_executed"] is False
            and report["actual_Torch_reference_admitted"] is True, "entire original51 observed native report")
        evidence.recorded_inputs(report, inputs)
        repository = Path(report["repository"]).resolve(strict=True)
        build, proof = binding.admit(repository, Path(report["build_report"]), Path(report["source_package"]), inputs)
        binding.need(proof == json.loads(inputs.bind(records / "complete-build-before.json", report["complete_build_before"]["sha256"]))
            == json.loads(inputs.bind(records / "complete-build-after.json", report["complete_build_after"]["sha256"])),
            "same complete fresh build reader before native, after native and pure")
        reference = evidence.read_reference(Path(report["reference_suite"]), repository, inputs)
        binding.need(report["reference_report"] == reference["report_identity"] and report["population"] == reference["report"]["population"],
                     "same whole actual reference")
        original = binding.native_module(repository, inputs)
        wire = original.load_wire(repository, inputs.bind)
        _, Replay = engine.session_classes(original)
        totals = dict(frames=0, owner_reads=0, mapping_reads=0, checks=0)
        failures, numerical_failures, structural_failures, replayed = [], [], [], []
        logical_owner_bytes = owner_files = 0
        for row, saved in zip(reference["report"]["rows"], report["results"]):
            directory = records / ("case-%04d" % row["index"])
            binding.need(saved == json.loads(inputs.bind(directory / "observation.json"))
                and saved["index"] == row["index"] and saved["name"] == directory.name, "every original per-case record")
            session = Replay(build / "heptatorch", wire, directory, inputs.bind)
            observer = original.Observer(session, wire, reference)
            observed = dict(index=row["index"], name=directory.name, status="FAIL_INCOMPLETE")
            try:
                observed["result"] = engine.execute(observer, row, original)
                observed["status"] = "PASS" if observed["result"]["accepted"] else "FAIL_NUMERICAL"
            except BaseException as error:
                observed.update(status="FAIL_STRUCTURAL", error=dict(type=type(error).__name__, message=str(error)))
            observed["finish"] = session.finish()
            observed["frame_endpoints"] = session.frame_endpoints
            observed["checks"] = observer.checks
            expected = dict(saved)
            if "error" in expected:
                expected["error"] = {k: expected["error"][k] for k in ("type", "message")}
            binding.need(observed == expected, "every exact comparison, failure, frame, Owner endpoint and release reproduced")
            binding.need(len(observed["frame_endpoints"]) == observed["finish"]["frames"], "both complete Owner endpoints on every frame")
            owners = json.loads(inputs.bind(directory / "owners.json"))
            names = {x["sha256"] + ".owner.xz" for x in owners}
            binding.need(names == {p.name for p in directory.glob("*.owner.xz")}, "all and only complete recorded Owner archives")
            logical_owner_bytes += sum(x["length"] for x in owners)
            owner_files += len(names)
            for key in ("frames", "owner_reads", "mapping_reads"):
                totals[key] += observed["finish"][key]
            totals["checks"] += observer.checks
            if observed["status"] != "PASS":
                failures.append(row["index"])
                (numerical_failures if observed["status"] == "FAIL_NUMERICAL" else structural_failures).append(row["index"])
            replayed.append(observed)
            if row["index"] % 32 == 0:
                print(json.dumps(dict(replayed=row["index"] + 1, original_status=saved["status"])), flush=True)
        binding.need(all(report[key] == value for key, value in totals.items()) and failures == report["failures"]
            and numerical_failures == report["numerical_failures"] and structural_failures == report["structural_failures"]
            and engine.summarize(replayed) == report["summary"], "complete original histogram, failures and census")
        numerical_qualified = not failures
        binding.need((report["status"] == "PASS_COMPLETE_ACTUAL_F64_SQRT51") == numerical_qualified,
                     "original numerical status is never reclassified")
        _, after = binding.admit(repository, Path(report["build_report"]), Path(report["source_package"]), inputs)
        binding.need(after == proof and binding.census(records, inputs) == inventory, "all original source and physical evidence unchanged")
        inputs.recheck()
        binding.need(not attempts and "torch" not in sys.modules, "no process or Torch executed during pure replay")
        result.update(status="PASS_COMPLETE_F64_SQRT51_RAW_REPLAY", original_native_status=report["status"],
            numerical_qualified=numerical_qualified, original_report=binding.identity(native_raw), cases=51,
            counts=totals, failures=failures, numerical_failures=numerical_failures, structural_failures=structural_failures,
            summary=report["summary"], complete_native_inventory=inventory, complete_files_read=len(inventory),
            complete_file_bytes=sum(x["bytes"] for x in inventory.values()), complete_owner_archives=owner_files,
            complete_owner_observation_bytes=logical_owner_bytes, every_frame_has_both_complete_Owner_endpoints=True,
            all_inputs_unchanged=True, complete_build=proof, complete_actual_reference_inventory=reference["complete_reference_inventory"])
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["inputs"] = inputs.records
    result["process_launch_attempts"] = attempts
    binding.save(out / "report.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "cases", "numerical_qualified", "counts", "complete_files_read", "error")}), flush=True)
    return 0 if result["status"] == "PASS_COMPLETE_F64_SQRT51_RAW_REPLAY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
