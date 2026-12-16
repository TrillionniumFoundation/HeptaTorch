#!/usr/bin/env python3
"""Read all original same5088 physical records without executing HIA."""
import argparse
import json
import lzma
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry
import types
base=types.SimpleNamespace(need=entry.need,identity=entry.identity,sha=lambda raw:entry.identity(raw)['sha256'])
image=types.SimpleNamespace(SOURCE=entry.admission.SOURCE,IMAGE=entry.admission.IMAGE,json_bytes=entry.encoded)


def census(directory, inputs):
    rows = {}
    for path in sorted(Path(directory).rglob("*")):
        info = path.lstat()
        base.need(not stat.S_ISLNK(info.st_mode), "ordinary complete frozen evidence tree")
        if stat.S_ISDIR(info.st_mode):
            continue
        base.need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "unique complete regular evidence file")
        raw = inputs.bind(path)
        rows[str(path.relative_to(directory))] = dict(**base.identity(raw), mode=stat.S_IMODE(info.st_mode))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original pure-reader predicates enabled")
    records, output = args.records.resolve(strict=True), args.output.resolve()
    base.need(not output.is_relative_to(records) and not records.is_relative_to(output), "new independent pure directory")
    output.mkdir(parents=True, exist_ok=False)
    profile, driver, reference, native = entry.install(args.admission_config,'same_f64_arithmetic')
    inputs, attempts = driver.Inputs(), []

    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp", "os.fork", "os.forkpty"}:
            attempts.append(event)
            raise RuntimeError("no native or reference process during complete same5088 pure replay")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import during complete same5088 pure replay")

    sys.addaudithook(audit)
    result = dict(schema="heptatorch.exact2504.unknown-u64max-same5088.complete-readback.v1", status="FAIL_INCOMPLETE",
        native_executed=False, Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_cases_expected_values_Owner_and_error_predicates_modified=False,
        original_arithmetic_control_predicates_unchanged=True, only_unknown_opcode_operand_changed=True,
        unknown_opcode_substitution_performed=True, old_unknown_opcode=125, new_unknown_opcode=(1<<64)-1,
        numerical_qualification_PASS=False, incomplete_original_controls_inferred=False,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, all35_qualified=False,
        default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        before = census(records, inputs)
        report_raw = inputs.bind(records / "report.json")
        original = json.loads(report_raw)
        for path, pin in original["inputs"].items():
            raw = inputs.bind(path, pin["sha256"])
            base.need(len(raw) == pin["bytes"] and stat.S_IMODE(Path(path).stat().st_mode) == pin["mode"],
                      "every full original native input remains physically unchanged")
        reference_root = Path(profile.config["reference_directory"]).resolve(strict=True)
        reference_execution = Path(profile.config["reference_execution"]).resolve(strict=True)
        reference_before = census(reference_root, inputs)
        build = profile.build_directory
        build_sha = base.sha(inputs.bind(build / "build.json"))
        built = profile.admit_build(build, inputs.bind, build_sha)
        base.need(original["schema"] == "heptatorch.same-f64-arithmetic.unknown-u64max-successor.native-observation.v1"
            and original["group"] == "same_f64_arithmetic"
            and original["cases"] == original["expected_cases"] == len(driver.CASES) == len(original["results"]) == 5088
            and original["case_sha256"] == driver.CASE_SHA256
            and original["original_case_count"] == driver.ORIGINAL_CASE_COUNT
            and original["original_case_sha256"] == driver.ORIGINAL_CASE_SHA256
            and original["original_case_prefix_unchanged"] is True
            and original["source_sha256"] == built["source_sha256"] == image.SOURCE
            and original["native_sha256"] == built["native_sha256"] == image.IMAGE
            and original["actual_build_sha256"] == build_sha
            and original["native_executed"] is True and original["Torch_executed"] is True
            and original["host_expected_values_computed"] is False and original["all_inputs_unchanged"] is True
            and original.get("error") is None, "complete original5088 execution with unchanged numerical inputs")
        base.need(reference_root == Path(original["reference_directory"]).resolve(strict=True)
            and reference_execution == Path(original["reference_process_directory"]).resolve(strict=True),
            "complete fresh actual reference and process paths equal the separately frozen config")
        fixed = driver.read_reference(reference_root, reference_execution, inputs)
        base.need(fixed["report_sha256"] == original["reference_sha256"],
                  "same whole independent actual5088 reference")
        failed = [row["name"] for row in original["results"] if row["status"] != "PASS"]
        base.need(failed == original["failures"] and original["status"] == ("FAIL" if failed else "PASS"),
                  "retain the original failure list and original overall conclusion")
        qualifier_result = None
        original_qualifier_rejection = None
        if failed:
            try:
                driver.qualify(original, profile.repository, build, build_sha, records, inputs)
            except ValueError as error:
                base.need(str(error) == "complete current same public F64 arithmetic native execution",
                          "the original all-pass qualifier rejects the retained FAIL at its unchanged predicate")
                original_qualifier_rejection = dict(type=type(error).__name__, message=str(error))
            else:
                raise ValueError("failed original gate must not obtain original full qualification")
        else:
            qualifier_result = driver.qualify(original, profile.repository, build, build_sha, records, inputs)
            base.need(qualifier_result["cases"] == qualifier_result["native_sessions"] == 5088
                and qualifier_result["physical_replay"] is True
                and qualifier_result["native_executed_by_qualifier"] is False
                and qualifier_result["Torch_executed_by_qualifier"] is False,
                "complete unmodified original qualifier for a wholly successful original baseline")
        wire = driver.load_wire(profile.repository, inputs.bind)
        outcomes = []
        frames = owners = checks = mappings = completed_elements = 0
        for row, saved in zip(fixed["report"]["rows"], original["results"]):
            directory = records / saved["name"]
            base.need(saved == json.loads(inputs.bind(directory / "observation.json"))
                and saved["name"] == "case-%03d" % row["index"] and saved["status"] in ("PASS", "FAIL")
                and "finish" in saved and "finish_error" not in saved,
                "complete original child observation and original process completion")
            session = driver.Replay(build / "heptatorch", wire, directory, inputs.bind)
            observer = driver.Observer(session, wire, fixed)
            observed = None
            rejection = None
            try:
                observed = driver.compare(observer, row)
            except BaseException as error:
                rejection = dict(type=type(error).__name__, message=str(error))
            finish = session.finish()
            base.need(observer.checks == saved["checks"] and finish == saved["finish"],
                      "every original comparison count and full raw child completion replay exactly")
            if saved["status"] == "PASS":
                base.need(rejection is None and observed == saved["result"] and "error" not in saved,
                          "every original successful comparison result is unchanged")
                completed_elements += observed["elements"]
            else:
                base.need(rejection is not None and "result" not in saved
                    and rejection == {key: saved["error"][key] for key in ("type", "message")}
                    and isinstance(saved["error"]["traceback"], str) and saved["error"]["traceback"],
                    "same original observed failure, never substitute a successful successor")
            frames += finish["frames"]
            owners += finish["owner_reads"]
            checks += observer.checks
            mappings += finish["mapping_reads"]
            outcomes.append(dict(name=saved["name"], original_status=saved["status"],
                original_checks=saved["checks"], reproduced_error=rejection,
                full_original_finish_equal=True))
        base.need((frames, owners, checks, mappings) ==
            (original["frames"], original["owner_reads"], original["checks"], original["mapping_reads"]),
            "complete original5088 raw frames, Owner reads, assertions and mapping observations")
        counts = dict(cases=5088, native_sessions=5088, passed_cases=5088-len(failed),
            failed_cases=len(failed), frames=frames, owner_snapshots=owners,
            assertions=checks, mapping_reads=mappings,
            bitwise_elements_in_complete_successful_cases=completed_elements)
        group = original["group"]
        owner_inventory = []
        for index, spec in enumerate(driver.CASES):
            directory = records / ("case-%03d" % index)
            owners = json.loads(inputs.bind(directory / "owners.json"))
            expected = {row["sha256"] + ".owner.xz" for row in owners}
            base.need(expected == {path.name for path in directory.glob("*.owner.xz")},
                      "all and only complete recorded Owner archives are physically present")
            for filename in sorted(expected):
                compressed = inputs.bind(directory / filename)
                decoder = lzma.LZMADecompressor()
                raw = decoder.decompress(compressed, max_length=(64 << 20) + 1)
                digest = base.sha(raw)
                base.need(decoder.eof and not decoder.unused_data and len(raw) <= 64 << 20
                    and filename == digest + ".owner.xz", "complete unique recorded Owner bytes and XZ EOF")
                base.need(all(row["length"] == len(raw) for row in owners if row["sha256"] == digest),
                          "entire recorded Owner length agrees with every original use")
                owner_inventory.append(dict(path=str((directory / filename).relative_to(records)), **base.identity(raw)))
        base.need(before == census(records, inputs) and reference_before == census(reference_root, inputs),
                  "full native and immutable reference file/mode censuses unchanged")
        inputs.recheck()
        base.need(not attempts and "torch" not in sys.modules, "pure reader attempted no process or Torch execution")
        result.update(status="PASS_COMPLETE_NEW_SAME5088_U64MAX_ON_EXACT2504",
            group=group, counts=counts, original_qualifier_result=qualifier_result,
            original_qualifier_rejection=original_qualifier_rejection,
            original_native_status=original["status"], original_native_failures=failed,
            original_report=base.identity(report_raw), numerical_qualification_PASS=not failed,
            every_original_observed_case_replayed=True, complete_original_case_outcomes=outcomes,
            complete_native_file_inventory=before, complete_reference_file_inventory=reference_before,
            complete_files_read=len(before),
            complete_file_bytes=sum(row["bytes"] for row in before.values()),
            nested_reference_files_rechecked=len(reference_before),
            nested_reference_bytes_rechecked=sum(row["bytes"] for row in reference_before.values()),
            complete_captured_Owner_archives=len(owner_inventory),
            complete_captured_Owner_logical_bytes=sum(row["bytes"] for row in owner_inventory),
            complete_captured_Owner_inventory=owner_inventory,
            every_native_frame_has_both_Owner_endpoints=False,
            all_original_files_and_modes_unchanged=True,
            pure_scope="The same5088 successor changes only the declared unknown suffix operand and exact-image admission. Its complete compare, unchanged Observer and unchanged Replay run over all saved requests/responses and complete captured Owner bytes. Each original success must match its full original result; each original failure must recur with the exact type/message and comparison count. All-pass qualify remains unchanged and rejects a failed original report. All5088 numerical reference files and its actual process streams are read completely. No unexecuted controls, missing intermediate Owner endpoints or fresh Torch execution are inferred.")
        code = 0
    except BaseException as error:
        result.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    finally:
        try:
            inputs.recheck()
            base.need(not attempts and "torch" not in sys.modules, "no process or Torch attempt during complete pure replay")
            result["all_inputs_unchanged"] = True
        except BaseException as error:
            result.update(status="FAIL", all_inputs_unchanged=False, input_error=repr(error))
            code = 1
        result["inputs"] = inputs.records
        result["process_launch_attempts"] = attempts
        (output / "report.json").write_bytes(image.json_bytes(result))
    print(json.dumps({key: result.get(key) for key in ("status", "group", "original_qualifier_result",
        "complete_files_read", "complete_captured_Owner_archives", "complete_captured_Owner_logical_bytes", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
