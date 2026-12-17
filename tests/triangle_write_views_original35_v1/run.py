#!/usr/bin/env python3
"""Execute an unchanged original group on exact2350, then read all captured Owners.

This mode admits an already provided exact2330 parent and both actual cold2350
builds. It neither reruns the ancestor cold build nor qualifies the default
historical-parent reconstruction. Frozen2322 records remain separate.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import image
import entry

FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
HISTORICAL = "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
GETTER = "de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"
COMMON = {
    "admission.py": image.BASE_SHA,
    "ci_admission.py": "401b2fb82cf8ae0f2bacfad64bca26570781b975ff714ab159a65d20e10ff17f",
    "legacy76.py": "5f2c8929c541450e85afd91b2a769852125fdf1e7b58f2811e38ce71cf4e3357",
    "legacy76_explicit.py": entry.LEGACY,
    "legacy76_read.py": entry.LEGACY_READ,
    "f32.py": "aa651981efd9e8478b2097d3657471d67d2e84ca57c613be95f2b0a02ebf54b7",
    "f32_replay.py": "19f4cb9c6ceab4a0d652b2046901bec630b778696bca2eefd6946bbb6c0ede47",
}
EXPECTED76 = [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)]


def dump(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=("original76", "sum32"), required=True)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base = image.base
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "isolated unoptimized Python, no site imports or bytecode writes")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    output = args.output.resolve()
    base.need(not output.is_relative_to(original) and not output.is_relative_to(build_report.parent)
              and not output.is_relative_to(HERE), "new independent evidence outside frozen inputs")
    output.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "processes", "derivations"):
        (output / name).mkdir()
    source_path = image.SUM32 / "source.py"
    original_source = base.module(base.read(source_path, entry.SUM_SOURCE), source_path,
                                  "frozen_sum32_input_custody_provider")
    driver = original_source.original_worker(original)
    inputs, stages = driver.Inputs(), []
    result = dict(schema="heptatorch.write-views2350.original35-group-qualification.v1",
        status="RUNNING", group=args.group, native_image_functions=2350,
        source_sha256=image.SOURCE, native_sha256=image.IMAGE, accepted_parent_mode=image.MODE,
        fixed_original_commit=original_source.ORIGINAL_COMMIT,
        actual_torch_executed_this_run=False, previous_native_PASS_transferred=False,
        original_cases_or_population_modified=False, original_expected_values_modified=False,
        original_comparison_predicates_modified=False, original_reports_modified=False,
        original2322_unadapted_failure_reclassified=False,
        ancestor_cold_build_reexecuted=False, default_parent_mode_qualified=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)
    try:
        producers = {}

        def producer(path, name, pin=None):
            path = Path(path).resolve(strict=True)
            raw = inputs.bind(path, pin)
            producers[str(path)] = base.identity(raw)
            copied = output / "producers" / name
            copied.write_bytes(raw)
            base.need(inputs.bind(copied) == raw, "complete frozen producer copy")

        for name in ("image.py", "entry.py", "run.py"):
            producer(HERE / name, "new2350-" + name)
        for name, pin in COMMON.items():
            producer(image.COMMON / name, "common2322-" + name, pin)
        producer(source_path, "sum32-source.py", entry.SUM_SOURCE)
        producer(image.SUM32 / "read.py", "sum32-read.py", entry.SUM_READ)
        inputs.bind(original / "tests/current_runtime_legacy/sum32.py", original_source.WORKER)
        process_path = original / "tests/current_runtime_process.py"
        producer(process_path, "original-process.py", PROCESS)
        process = base.module(inputs.bind(process_path, PROCESS), process_path,
                              "fixed_original2350_complete_process_custody")

        def run(name, command, timeout):
            directory = output / "processes" / name
            directory.mkdir()
            command = [str(item) for item in command]
            dump(directory / "request.json", dict(command=command, cwd=str(original),
                timeout_seconds=timeout, isolated_python=True))
            receipt = process.execute(command, directory, timeout, cwd=original)
            dump(directory / "process.json", receipt)
            stages.append(dict(name=name, receipt=receipt))
            base.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt,
                "whole original supervisor receipt equality: " + name)
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                raw = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                base.need(len(raw) == receipt[stream + "_bytes"], "complete coordinator stream: " + name)
            base.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
                "complete original coordinator exit, EOF and cleanup: " + name)

        flags = [sys.executable, "-I", "-S", "-B"]
        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"
        inputs.bind(rechecker)
        before_path = output / "complete-build-before.json"
        recheck_command = flags + [rechecker, "--build-report", build_report,
                                  "--native-sha256", image.IMAGE, "--source-sha256", image.SOURCE]
        run("complete-build-before", recheck_command + ["--output", before_path], 300)
        before = json.loads(inputs.bind(before_path))
        contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, raw in entry.planned(args.group).items():
            path = output / "derivations" / name
            path.write_bytes(raw)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(raw))
        if args.group == "original76":
            producer(original / "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py",
                     "frozen1177-getter-adapter.py", GETTER)
            inputs.bind(original / "tests/current_runtime_historical/profile.py", HISTORICAL)
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
            original_repository=str(original), build_directory=str(build),
            derivations_directory=str(output / "derivations"), producers=producers,
            original_profiles=dict(historical=HISTORICAL), executed_derivations=derivations,
            paired_build_report=dict(path=str(build_report), **base.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **base.identity(inputs.bind(before_path))))
        config_path = output / "config.json"
        dump(config_path, config)
        inputs.bind(config_path)
        selected = image.install(config_path)
        profile = selected.Profile(config_path)
        profile.admit_build(build, inputs.bind)
        unused_old800, full800 = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        dump(output / "complete-source800-inverse.json", full800)
        inputs.bind(output / "complete-source800-inverse.json")
        build_sha = base.sha(inputs.bind(build / "build.json"))
        native_path, replay_path = output / "native/report.json", output / "readback/report.json"
        if args.group == "original76":
            fixture_path = original / "tests/current_runtime_fixtures.py"
            fixed = base.module(inputs.bind(fixture_path, FIXTURES), fixture_path,
                                "fixed_original76_fixture_restorer_for2350")
            reference = fixed.restore_original76(original, output / "reference", inputs)
            baseline = fixed.restore_baseline(original, output / "owner-baseline", inputs)
            legacy_inverse = fixed.verify_legacy_sources(original, baseline, inputs)
            dump(output / "legacy-source-inverse.json", legacy_inverse)
            inputs.bind(output / "legacy-source-inverse.json")
            owner_reader = fixed.prepare_f32_reader(original, output / "owner-reader", baseline, inputs)
            run("native", flags + [HERE / "entry.py", "--driver", "native76",
                "--admission-config", config_path, "--build-directory", build,
                "--expected-build-sha256", build_sha, "--references", reference,
                "--output", output / "native"], 3600)
            native_raw = inputs.bind(native_path)
            native = json.loads(native_raw)
            base.need(native["status"] == "PASS" and native["cases"] == native["passed_cases"] == 76
                and native["failed_cases"] == 0
                and [(row["name"], row["expected_cases"]) for row in native["native_suites"]] == EXPECTED76,
                "all76 original cases and actual native numerical assertions on exact2350")
            run("pure", flags + [HERE / "entry.py", "--driver", "read76",
                "--admission-config", config_path, "--native-directory", output / "native",
                "--execution-directory", output / "processes/native", "--f32-admission-config", config_path,
                "--f32-reader-directory", owner_reader, "--expected-report-sha256", base.sha(native_raw),
                "--getter-mode", "explicit", "--output", output / "readback"], 3600)
            replay_raw = inputs.bind(replay_path)
            replay = json.loads(replay_raw)
            base.need(replay["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_AND_ALL_CAPTURED_OWNER_RECORDS"
                and replay["counts"]["cases"] == 76 and replay["counts"]["frames"] == native["frames"]
                and replay["source_sha256"] == image.SOURCE and replay["native_sha256"] == image.IMAGE
                and replay["all_captured_Owner_payloads_fully_read_and_structurally_checked"] is True,
                "whole original76 captured-record reader on the actual2350 execution")
            result.update(actual_cases=76, actual_getter_request_mode=1,
                captured_owner_counts=replay["counts"], per_frame_two_endpoint_capture_claimed=False,
                missing_intermediate_Owner_states_reconstructed=False,
                original_final_qualifier_reexecuted_by_reader=True)
        else:
            source = entry.load_sum_source(config_path)
            preparation = source.prepare(original, output / "preparation")
            inputs.bind(output / "preparation/report.json")
            for path, expected in preparation["inputs"].items():
                inputs.bind(path, expected["sha256"])
                base.need(inputs.rows[str(Path(path).resolve())] == expected,
                          "complete original Sum32 preparation bytes, mode and path unchanged")
            shared = Path(preparation["shared_directory"]).resolve(strict=True)
            run("native", flags + [HERE / "entry.py", "--driver", "native32",
                "--admission-config", config_path, "--build-directory", build,
                "--expected-build-sha256", build_sha, "--original-source", shared / "original32-source",
                "--parent-source", shared / "parent-native32-source", "--reference-source", shared / "reference32-source",
                "--reference", shared / "reference32/actual.json", "--output", output / "native"], 3600)
            native_raw = inputs.bind(native_path)
            native = json.loads(native_raw)
            gate, unused_functions, qualifier_proof = source.original_gate(original, inputs.bind)
            original_final = gate.qualify_sum32(native, build_sha)
            dump(output / "original-final-qualifier.json", dict(result=original_final, source=qualifier_proof))
            inputs.bind(output / "original-final-qualifier.json")
            run("pure", flags + [HERE / "entry.py", "--driver", "read32",
                "--admission-config", config_path, "--native-directory", output / "native",
                "--execution-directory", output / "processes/native", "--preparation-directory", output / "preparation",
                "--expected-report-sha256", base.sha(native_raw), "--output", output / "readback"], 3600)
            replay_raw = inputs.bind(replay_path)
            replay = json.loads(replay_raw)
            base.need(replay["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_OWNER_REPLAY"
                and replay["counts"]["cases"] == 32 and replay["counts"]["events"] == 626
                and replay["counts"]["frames"] == native["frames"] == native["complete_frame_count"]
                and replay["counts"]["endpoint_checks"] == 2 * native["frames"]
                and replay["counts"]["original_owner_frame_predicates"] == native["frames"]
                and replay["all_original_owner_frame_predicates_reexecuted"] is True
                and replay["every_captured_endpoint_consumed"] is True
                and replay["complete_case_report_and_all_snapshot_fields_joined"] is True
                and replay["original_final_qualifier"] == original_final
                and replay["source_sha256"] == image.SOURCE and replay["native_sha256"] == image.IMAGE,
                "whole original32/626 qualification and every original two-Owner frame predicate")
            result.update(actual_cases=32, reference_events=626, owner_counts=replay["counts"],
                original_final_qualifier=original_final, original_final_qualifier_reexecuted_by_reader=True,
                original_owner_frame_predicates_reexecuted_by_reader=True,
                both_complete_Owner_endpoints_per_frame=True)
        after_path = output / "complete-build-after.json"
        run("complete-build-after", recheck_command + ["--output", after_path], 300)
        after = json.loads(inputs.bind(after_path))
        base.need(after == before and image.validate(after, build_report, inputs.bind) == contract,
                  "all source, product, process and build inputs unchanged after native and pure")
        errors = inputs.recheck()
        base.need(not errors, "every complete input, fixed reference, derivation and process record unchanged")
        result.update(status="PASS_EXACT2350_ORIGINAL_GROUP_AND_COMPLETE_CAPTURED_OWNER_REPLAY",
            native_frames=native["frames"], native_assertions=native["assertions"],
            explicit_image_admission=contract, original800_complete_inverse=True,
            complete_build_before=dict(path=str(before_path), **base.identity(inputs.bind(before_path))),
            complete_build_after=dict(path=str(after_path), **base.identity(inputs.bind(after_path))),
            native_report=dict(path=str(native_path), **base.identity(native_raw)),
            readback_report=dict(path=str(replay_path), **base.identity(replay_raw)),
            complete_native_files=replay["complete_native_files"], complete_native_bytes=replay["complete_native_bytes"],
            original_comparison_assertions_reexecuted_by_native=True, all_inputs_unchanged=True,
            input_recheck_errors=[])
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc()))
    result["processes"], result["inputs"] = stages, inputs.rows
    dump(output / "report.json", result)
    print(json.dumps({key: value for key, value in result.items() if key in
        ("status", "group", "actual_cases", "reference_events", "native_frames", "owner_counts", "captured_owner_counts", "error")}))
    return 0 if result["status"] == "PASS_EXACT2350_ORIGINAL_GROUP_AND_COMPLETE_CAPTURED_OWNER_REPLAY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
