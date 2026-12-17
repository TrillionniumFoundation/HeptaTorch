#!/usr/bin/env python3
"""Replay every retained wide405 negation and explicit five-unary successor record without HIA or Torch."""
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
base, image = entry.base, entry.image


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
    admission, profile, driver, reference, native = entry.install(args.admission_config)
    inputs, attempts = driver.Inputs(), []

    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp", "os.fork", "os.forkpty"}:
            attempts.append(event)
            raise RuntimeError("no native or reference process during complete wide405 pure replay")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import during complete wide405 pure replay")

    sys.addaudithook(audit)
    result = dict(schema="heptatorch.exact2448.wide405-unary5-successor.complete-readback.v1", status="FAIL_INCOMPLETE",
        native_executed=False, Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_negation_cases_expected_values_and_Owner_predicates_modified=False,
        protocol_control_contract_explicitly_versioned=True, original_failure_reclassified=False,
        original_packet_and_unary_controls_unchanged=False, unknown_opcode_substitution_performed=True,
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
        reference_root = (records / "reference").resolve(strict=True)
        reference_before = census(reference_root, inputs)
        build = profile.build_directory
        build_sha = base.sha(inputs.bind(build / "build.json"))
        built = profile.admit_build(build, inputs.bind, build_sha)
        base.need(original["schema"] == "heptatorch.wide-neg.unary5-dispatch-successor.native-observation.v1"
            and original["group"] == "wide_neg"
            and original["cases"] == original["expected_cases"] == len(driver.CASES) == len(original["results"]) == 405
            and original["case_sha256"] == driver.CASE_SHA256
            and original["source_sha256"] == built["source_sha256"] == image.SOURCE
            and original["native_sha256"] == built["native_sha256"] == image.IMAGE
            and original["actual_build_sha256"] == build_sha
            and original["native_executed"] is True and original["Torch_executed"] is True
            and original["host_expected_values_computed"] is False and original["all_inputs_unchanged"] is True
            and original.get("error") is None, "complete original405 execution with unchanged numerical inputs")
        base.need(reference_root == Path(original["reference_directory"]).resolve(strict=True)
            and records / "reference-execution" == Path(original["reference_process_directory"]).resolve(strict=True),
            "entire actual405 reference resides within the original native census")
        fixed = driver.read_reference(reference_root, records / "reference-execution", inputs)
        base.need(fixed["report_sha256"] == original["reference_sha256"],
                  "same whole independent actual405 reference")
        declared = profile.config["original_typed_relu_reference"]
        typed_root = Path(declared["directory"]).resolve(strict=True)
        typed_execution = Path(declared["execution"]).resolve(strict=True)
        base.need(typed_root == Path(original["typed_relu_reference_directory"]).resolve(strict=True)
            and typed_execution == Path(original["typed_relu_reference_process_directory"]).resolve(strict=True)
            and not typed_root.is_relative_to(records) and not typed_execution.is_relative_to(records),
            "explicit independent entire shared776 reference and process locations")
        typed_before = census(typed_root, inputs)
        typed_process_before = census(typed_execution, inputs)
        typed = driver.relu_controls.read_reference(profile.repository, typed_root, typed_execution, inputs)
        base.need(typed["report_sha256"] == original["typed_relu_reference_sha256"]
            and typed["admission"] == original["typed_relu_reference_admission"]
            and typed["admission"]["reference_process_sha256"] == original["typed_relu_reference_process_sha256"]
            and typed["report"]["actual_process"]["python"] == fixed["report"]["actual_process"]["python"],
            "same original whole776 reference, literal control map, process and interpreter")
        unary_declared=profile.config["explicit_unary_reference"]
        unary_root=Path(unary_declared["directory"]).resolve(strict=True)
        unary_execution=Path(unary_declared["execution"]).resolve(strict=True)
        base.need(unary_root==Path(original["unary_reference_directory"]).resolve(strict=True)
            and unary_execution==Path(original["unary_reference_process_directory"]).resolve(strict=True)
            and not unary_root.is_relative_to(records) and not unary_execution.is_relative_to(records),
            "explicit full independent five-unary reference and process locations")
        unary_before=census(unary_root,inputs)
        unary_process_before=census(unary_execution,inputs)
        unary=driver.unary_controls.read_reference(unary_root,unary_execution,inputs)
        base.need(unary["report_sha256"]==original["unary_reference_sha256"]
            and unary["admission"]==original["unary_reference_admission"]
            and unary["admission"]["reference_process_sha256"]==original["unary_reference_process_sha256"]
            and unary["report"]["actual_process"]["python"]==fixed["report"]["actual_process"]["python"],
            "same complete fresh five-unary reference, original input map, process and interpreter")
        failed = [row["name"] for row in original["results"] if row["status"] != "PASS"]
        base.need(failed == original["failures"] and original["status"] == ("FAIL" if failed else "PASS"),
                  "retain the original failure list and original overall conclusion")
        qualifier_result = None
        original_qualifier_rejection = None
        if failed:
            try:
                driver.qualify(original, profile.repository, build, build_sha, records, inputs)
            except ValueError as error:
                base.need(str(error) == "complete current I64/F64 negation native execution",
                          "the original all-pass qualifier rejects the retained FAIL at its unchanged predicate")
                original_qualifier_rejection = dict(type=type(error).__name__, message=str(error))
            else:
                raise ValueError("failed original gate must not obtain original full qualification")
        else:
            qualifier_result = driver.qualify(original, profile.repository, build, build_sha, records, inputs)
            base.need(qualifier_result["cases"] == qualifier_result["native_sessions"] == 405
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
                observed = driver.compare(observer, row, typed, unary)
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
            "complete original405 raw frames, Owner reads, assertions and mapping observations")
        counts = dict(cases=405, native_sessions=405, passed_cases=405-len(failed),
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
        base.need(before == census(records, inputs) and reference_before == census(reference_root, inputs)
            and typed_before == census(typed_root, inputs) and typed_process_before == census(typed_execution, inputs)
            and unary_before == census(unary_root, inputs) and unary_process_before == census(unary_execution, inputs),
                  "full native and immutable reference file/mode censuses unchanged")
        inputs.recheck()
        base.need(not attempts and "torch" not in sys.modules, "pure reader attempted no process or Torch execution")
        result.update(status="PASS_COMPLETE_WIDE405_UNARY5_SUCCESSOR_EVIDENCE_REPLAY_ON_EXACT2448",
            group=group, counts=counts, original_qualifier_result=qualifier_result,
            original_qualifier_rejection=original_qualifier_rejection,
            original_native_status=original["status"], original_native_failures=failed,
            original_report=base.identity(report_raw), numerical_qualification_PASS=not failed,
            every_original_observed_case_replayed=True, complete_original_case_outcomes=outcomes,
            complete_native_file_inventory=before, complete_reference_file_inventory=reference_before,
            complete_support776_file_inventory=typed_before,
            complete_support776_process_file_inventory=typed_process_before,
            complete_unary5_file_inventory=unary_before, complete_unary5_process_file_inventory=unary_process_before,
            complete_files_read=len(before)+len(typed_before)+len(typed_process_before)+len(unary_before)+len(unary_process_before),
            complete_file_bytes=sum(row["bytes"] for table in (before,typed_before,typed_process_before,unary_before,unary_process_before)
                for row in table.values()),
            nested_reference_files_rechecked=len(reference_before),
            nested_reference_bytes_rechecked=sum(row["bytes"] for row in reference_before.values()),
            complete_captured_Owner_archives=len(owner_inventory),
            complete_captured_Owner_logical_bytes=sum(row["bytes"] for row in owner_inventory),
            complete_captured_Owner_inventory=owner_inventory,
            every_native_frame_has_both_Owner_endpoints=False,
            all_original_files_and_modes_unchanged=True,
            pure_scope="The complete versioned wide405 comparator retains every original negation numerical/Owner predicate while explicitly adding five fresh F64 unary successes and four unknown-u64max suffix controls. The whole comparator, unchanged Observer and Replay run over all saved requests/responses and complete captured Owner bytes. Every success, failure and comparison count must reproduce. All405 original numerical,776 support and five new unary reference files/processes are read completely. Original2350 failures are not reclassified. No unexecuted controls, missing intermediate Owner endpoints or new Torch execution are inferred.")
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
