#!/usr/bin/env python3
"""Replay all371 negation records and explicit unary/dispatch successors without executing HIA."""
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
            raise RuntimeError("no native or reference process during complete halfneg371 pure replay")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import during complete halfneg371 pure replay")

    sys.addaudithook(audit)
    result = dict(schema="heptatorch.exact2350.halfneg371-unary-dispatch-successor.complete-readback.v1", status="FAIL_INCOMPLETE",
        native_executed=False, Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_negation_cases_expected_values_and_Owner_predicates_modified=False,
        protocol_control_contract_explicitly_versioned=True,original_failure_reclassified=False,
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
        typed_root = Path(original["typed_relu_reference_directory"]).resolve(strict=True)
        typed_execution = Path(original["typed_relu_reference_process_directory"]).resolve(strict=True)
        base.need(typed_root == records.parent / "typed-relu-reference"
            and typed_execution == records.parent / "processes/typed-relu-reference",
            "actual fresh typed776 reference and original process locations")
        typed_before = census(typed_root, inputs)
        typed_execution_before = census(typed_execution, inputs)
        unary_root=Path(original["unary_reference_directory"]).resolve(strict=True)
        unary_execution=Path(original["unary_reference_process_directory"]).resolve(strict=True)
        base.need(unary_root==records.parent/"unary-reference"
            and unary_execution==records.parent/"processes/unary-reference",
            "actual fresh ten-unary reference and its complete original process directory")
        unary_before=census(unary_root,inputs);unary_execution_before=census(unary_execution,inputs)
        build = profile.build_directory
        build_sha = base.sha(inputs.bind(build / "build.json"))
        counts = driver.qualify(original, profile.repository, build, build_sha, records, inputs)
        group = original["group"]
        base.need(group == "half_neg" and counts["cases"] == 371
            and counts["physical_replay"] is True and counts["native_executed_by_qualifier"] is False
            and counts["Torch_executed_by_qualifier"] is False and counts["native_sessions"] == 371
            and counts["host_expected_values_computed"] is False
            and counts["protocol_controls"] == 46 and counts["actual_allocation_refusals"] == 2
            and counts["typed_relu_control_successors"]["explicit_numerical_successors"] == 2
            and counts["unary_control_successors"]["explicit_numerical_successors"] == 10
            and counts["unknown_suffix_controls"] == 4 and counts["original_failure_reclassified"] is False,
            "entire original371 Half negation bitwise numerical and Owner population")
        base.need(reference_root == records / "reference", "actual native collector reference is within full original records")
        fixed = driver.read_reference(reference_root, records / "reference-execution", inputs)
        base.need(fixed["report_sha256"] == counts["reference_sha256"],
                  "same whole independent actual Half negation reference")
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
            and typed_before == census(typed_root, inputs)
            and typed_execution_before == census(typed_execution, inputs)
            and unary_before==census(unary_root,inputs) and unary_execution_before==census(unary_execution,inputs),
                  "full native and immutable reference file/mode censuses unchanged")
        inputs.recheck()
        base.need(not attempts and "torch" not in sys.modules, "pure reader attempted no process or Torch execution")
        result.update(status="PASS_COMPLETE_HALFNEG371_UNARY_DISPATCH_SUCCESSOR_RAW_REPLAY_ON_EXACT2350",
            group=group, original_qualifier_result=counts, original_report=base.identity(report_raw),
            complete_native_file_inventory=before, complete_reference_file_inventory=reference_before,
            complete_typed_reference_file_inventory=typed_before,
            complete_typed_reference_process_inventory=typed_execution_before,
            complete_unary_reference_file_inventory=unary_before,
            complete_unary_reference_process_inventory=unary_execution_before,
            complete_files_read=len(before)+len(typed_before)+len(typed_execution_before)+len(unary_before)+len(unary_execution_before),
            complete_file_bytes=sum(row["bytes"] for rows in (before,typed_before,typed_execution_before,unary_before,unary_execution_before) for row in rows.values()),
            nested_reference_files_rechecked=len(reference_before),
            nested_reference_bytes_rechecked=sum(row["bytes"] for row in reference_before.values()),
            complete_captured_Owner_archives=len(owner_inventory),
            complete_captured_Owner_logical_bytes=sum(row["bytes"] for row in owner_inventory),
            complete_captured_Owner_inventory=owner_inventory,
            every_native_frame_has_both_Owner_endpoints=False,
            all_original_files_and_modes_unchanged=True,
            pure_scope="Every original371 negation input and bitwise numerical, geometry, ownership and release predicate is replayed against saved complete physical records. The original Observer and negation read_reference are byte-identical; explicitly versioned compare/qualify add ten real-Torch unary successes and use unknown-u64max for four rollback suffix controls. Every recorded Owner and all three fresh reference directories are fully reread. The actual original failed gate remains frozen. Missing intermediate Owner observations and fresh execution are not inferred.")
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
