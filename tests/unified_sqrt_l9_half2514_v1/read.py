#!/usr/bin/env python3
"""Read every original Half arithmetic record with the explicit65535 control contract."""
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
    parser.add_argument("--family", choices=tuple(entry.FAMILIES), required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original pure-reader predicates enabled")
    records, output = args.records.resolve(strict=True), args.output.resolve()
    base.need(not output.is_relative_to(records) and not records.is_relative_to(output), "new independent pure directory")
    output.mkdir(parents=True, exist_ok=False)
    admission, profile, driver, reference, native = entry.install(args.admission_config, args.family)
    inputs, attempts = driver.Inputs(), []

    def audit(event, arguments):
        if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp", "os.fork", "os.forkpty"}:
            attempts.append(event)
            raise RuntimeError("no native or reference process during complete half2514 pure replay")
        if event == "import" and arguments and (arguments[0] == "torch" or arguments[0].startswith("torch.")):
            raise RuntimeError("no Torch import during complete half2514 pure replay")

    sys.addaudithook(audit)
    result = dict(schema="heptatorch.exact2662.original-half2514.complete-readback.v1", status="FAIL_INCOMPLETE",
        native_executed=False, Torch_executed=False, compiler_executed=False, original_files_modified=False,
        previous_PASS_transferred=False, original_cases_expected_values_Owner_and_error_predicates_modified=False,
        versioned_unknown_control_opcode=65535, historical_unknown_opcode=125,
        versioned_unknown_request_sites=entry.UNKNOWN_SITES[args.family],
        historical_unknown125_executed_in_this_qualification=False,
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
        reference_roots = profile.config["original_arithmetic_references"]
        base.need(set(reference_roots) == set(entry.FAMILIES), "all three exact current arithmetic references")
        reference_before, fixed_references = {}, {}
        for family in entry.ORDER:
            pin = reference_roots[family]
            base.need(set(pin) == {"directory", "execution"}, "explicit original reference and process roots")
            directory = Path(pin["directory"]).resolve(strict=True)
            execution = Path(pin["execution"]).resolve(strict=True)
            base.need(not directory.is_relative_to(records) and not execution.is_relative_to(records)
                and directory != execution, "separate frozen shared reference and process trees")
            for root in (directory, execution):
                key = str(root)
                base.need(key not in reference_before, "unique complete reference tree")
                reference_before[key] = census(root, inputs)
            original_path = profile.repository / "tests" / family / "run.py"
            reader = base.module(base.read(original_path, entry.PINS["tests/"+family+"/run.py"]),
                original_path, "half2514_pure_original_reference_"+family, dict(__package__=family))
            fixed_references[family] = reader.read_reference(directory, execution, inputs)
        selected = reference_roots[args.family]
        base.need(original["reference_directory"] == selected["directory"]
            and original["reference_process_directory"] == selected["execution"],
            "native used the same complete selected original reference")
        if args.family in ("half_mul", "half_addsub"):
            base.need(original["division_reference_directory"] == reference_roots["half_div"]["directory"]
                and original["division_reference_process_directory"] == reference_roots["half_div"]["execution"]
                and original["division_reference_sha256"] == fixed_references["half_div"]["report_sha256"],
                "same complete actual1196 original division control reference")
        if args.family == "half_mul":
            base.need(original["addsub_reference_directory"] == reference_roots["half_addsub"]["directory"]
                and original["addsub_reference_process_directory"] == reference_roots["half_addsub"]["execution"]
                and original["addsub_reference_sha256"] == fixed_references["half_addsub"]["report_sha256"],
                "same complete actual1006 original addsub control reference")
        build = profile.build_directory
        build_sha = base.sha(inputs.bind(build / "build.json"))
        counts = driver.qualify(original, profile.repository, build, build_sha, records, inputs)
        group = original["group"]
        base.need(group == args.family and counts["cases"] == entry.FAMILIES[args.family]
            and counts["physical_replay"] is True and counts["native_executed_by_qualifier"] is False
            and counts["Torch_executed_by_qualifier"] is False
            and counts["native_sessions"] == entry.FAMILIES[args.family]
            and counts["host_expected_values_computed"] is False,
            "entire selected original arithmetic numerical and Owner population")
        base.need(fixed_references[args.family]["report_sha256"] == counts["reference_sha256"],
                  "same whole original actual arithmetic reference")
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
        base.need(before == census(records, inputs)
            and all(rows == census(Path(root), inputs) for root, rows in reference_before.items()),
            "all native and all three shared reference complete file/mode censuses unchanged")
        inputs.recheck()
        base.need(not attempts and "torch" not in sys.modules, "pure reader attempted no process or Torch execution")
        result.update(status="PASS_COMPLETE_ORIGINAL_HALF2514_RAW_NUMERICAL_OWNER_REPLAY_ON_EXACT2662",
            group=group, original_qualifier_result=counts, original_report=base.identity(report_raw),
            complete_native_file_inventory=before, complete_reference_file_inventory=reference_before,
            complete_files_read=len(before) + sum(len(rows) for rows in reference_before.values()),
            complete_file_bytes=sum(row["bytes"] for row in before.values())
                + sum(row["bytes"] for rows in reference_before.values() for row in rows.values()),
            complete_native_files_rechecked=len(before),
            shared_reference_files_rechecked=sum(len(rows) for rows in reference_before.values()),
            shared_reference_bytes_rechecked=sum(row["bytes"] for rows in reference_before.values() for row in rows.values()),
            complete_captured_Owner_archives=len(owner_inventory),
            complete_captured_Owner_logical_bytes=sum(row["bytes"] for row in owner_inventory),
            complete_captured_Owner_inventory=owner_inventory,
            every_native_frame_has_both_Owner_endpoints=False,
            all_original_files_and_modes_unchanged=True,
            pure_scope="Entire original arithmetic qualify, reference readers, Replay and Observer definitions and every original check/require assertion remain unchanged. Only the declared unknown request suffix sites use65535 instead of historical125; their status4 and fullOwner rollback predicates remain intact. Every saved request/response, complete captured Owner, OOM limit/mapping record, actual Torch field, exact result bits, geometry and lifetime comparison is replayed. Missing intermediate Owner observations and fresh Torch execution are not inferred.")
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
