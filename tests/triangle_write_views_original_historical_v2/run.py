#!/usr/bin/env python3
"""Execute all original Bool27 or Integral24 cases and complete Owner replay on exact2350."""
import argparse
import ast
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import sys
import tarfile
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import entry

image, base = entry.image, entry.base
FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
PROCESS = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
COORDINATOR = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
SUM_INPUTS = "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"


def dump(path, value):
    with Path(path).open("xb") as stream:
        stream.write(image.json_bytes(value))


def reference_fixtures(repository, output, inputs):
    path = repository / "tests/qualify_current_runtime.py"
    raw = inputs.bind(path, COORDINATOR)
    tree = ast.parse(raw)
    definitions = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    def block(node):
        return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    constants = {}
    wanted = {"BOOL_ARCHIVE", "BOOL_REFERENCE", "SHARED_ARCHIVE", "SHARED_ARCHIVE_SHA", "SHARED_MANIFEST_SHA", "SUM32_REFERENCE"}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in wanted:
                constants[node.targets[0].id] = ast.literal_eval(node.value)
    base.need(set(constants) == wanted, "all exact original independent reference constants")
    methods = {node.name: node for node in definitions["Fixtures"].body if isinstance(node, ast.FunctionDef)}
    selected = {name: block(definitions[name]) for name in ("require", "sha", "dump")}
    selected.update({"Fixtures." + name: block(methods[name]) for name in ("__init__", "bool27", "shared")})
    body = b"\n\n".join(selected[name] for name in ("require", "sha", "dump")) + b"\n\nclass Fixtures:\n"
    body += b"\n\n".join(selected["Fixtures." + name] for name in ("__init__", "bool27", "shared")) + b"\n"
    proof = dict(original_module=base.identity(raw), extracted_module=base.identity(body),
                 selected_original_functions={name: base.identity(value) for name, value in selected.items()},
                 all_selected_function_bytes_unchanged=True, constants=constants,
                 actual_Torch_executed=False, native_executed=False)
    (output / "original-reference-fixtures.py").write_bytes(body)
    dump(output / "original-reference-fixtures.json", proof)
    inputs.bind(output / "original-reference-fixtures.py")
    inputs.bind(output / "original-reference-fixtures.json")
    module = base.module(body, path, "exact_original_historical_reference_fixtures",
        dict(ROOT=repository, hashlib=hashlib, io=io, json=json, lzma=lzma, tarfile=tarfile,
             Path=Path, PurePosixPath=PurePosixPath, **constants))
    return module.Fixtures(output, inputs, sys.executable), proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("bool27", "integral24"), required=True)
    for name in ("repository", "original-repository", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    repository, original, build_report = (getattr(args, name).resolve(strict=True)
                                          for name in ("repository", "original_repository", "build_report"))
    output = args.output.resolve()
    base.need(not output.is_relative_to(original) and not output.is_relative_to(build_report.parent)
              and not output.is_relative_to(HERE), "fresh evidence outside all frozen sources")
    output.mkdir(parents=True, exist_ok=False)
    for name in ("producers", "derivations", "processes"):
        (output / name).mkdir()
    inputs_path = original / "tests/current_runtime_legacy/sum32.py"
    original_inputs = base.module(base.read(inputs_path, SUM_INPUTS), inputs_path, "original_complete_historical_inputs")
    inputs, stages = original_inputs.Inputs(), []
    result = dict(schema="heptatorch.write-views2350.original-historical-full-suite.v1", status="RUNNING",
        suite=args.suite, source_sha256=image.SOURCE, native_sha256=image.IMAGE, native_image_functions=2350,
        accepted_parent_mode=image.MODE, fixed_original_commit="44876618468875bd9620ac8d9dea3e4ad814e9d5",
        actual_Torch_executed_this_run=False, previous_native_PASS_transferred=False,
        original_cases_expected_values_or_numerical_owner_error_predicates_modified=False,
        original_reports_modified=False, original_expected_dtype_failures_reclassified=False,
        ancestor_cold_build_reexecuted=False, default_parent_mode_qualified=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        producers = {}
        def producer(path, name, pin=None):
            path = Path(path).resolve(strict=True)
            raw = inputs.bind(path, pin)
            producers[str(path)] = base.identity(raw)
            copied = output / "producers" / name
            copied.write_bytes(raw)
            base.need(inputs.bind(copied) == raw, "complete unchanged selected producer copy")
        for name in ("entry.py", "read.py", "run.py"):
            producer(HERE / name, "new2350-historical-" + name)
        producer(entry.IMAGE_PATH, "exact2350-image-admission.py", entry.IMAGE_PIN)
        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)
        producer(image.COMMON / "f32.py", "frozen2322-f32.py", entry.F32)
        producer(image.COMMON / "f32_replay.py", "frozen2322-f32-replay.py", entry.OWNER_REPLAY)
        producer(inputs_path, "original-input-custody.py", SUM_INPUTS)
        producer(original / "tests/current_runtime_historical/profile.py", "original-historical-profile.py", entry.HISTORICAL)
        producer(original / "tests/current_runtime_historical/run.py", "original-historical-run.py", entry.DRIVER)
        producer(original / "tests/current_runtime_admission.py", "original-final-qualifier.py", entry.FINAL)
        fixture_path = original / "tests/current_runtime_fixtures.py"
        producer(fixture_path, "original-fixtures.py", FIXTURES)
        fixtures = base.module(inputs.bind(fixture_path, FIXTURES), fixture_path, "fixed_historical_reader_fixtures")
        baseline = fixtures.restore_baseline(original, output / "baseline", inputs)
        reader = fixtures.prepare_f32_reader(original, output / "reader", baseline, inputs)
        references, reference_proof = reference_fixtures(original, output, inputs)
        bool_reference, shared = references.bool27(), references.shared()
        process_path = original / "tests/current_runtime_process.py"
        producer(process_path, "original-process-supervisor.py", PROCESS)
        supervisor = base.module(inputs.bind(process_path, PROCESS), process_path, "original_historical_process_supervisor")

        def run(name, command, timeout):
            directory = output / "processes" / name
            directory.mkdir()
            command = [str(item) for item in command]
            dump(directory / "request.json", dict(command=command, cwd=str(original), timeout_seconds=timeout))
            receipt = supervisor.execute(command, directory, timeout, cwd=original)
            dump(directory / "process.json", receipt)
            stages.append(dict(name=name, receipt=receipt))
            base.need(json.loads(inputs.bind(directory / "runner.json")) == receipt
                and json.loads(inputs.bind(directory / "process.json")) == receipt, "entire original process receipt join")
            inputs.bind(directory / "request.json")
            for stream in ("stdout", "stderr"):
                data = inputs.bind(directory / ("runner." + stream), receipt[stream + "_sha256"])
                base.need(len(data) == receipt[stream + "_bytes"], "complete original process stream")
            base.need(receipt["started"] is True and receipt["exit_code"] == 0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
                and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
                "complete native/pure coordinator exit and both EOFs: " + name)

        flags = [sys.executable, "-I", "-S", "-B"]
        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"
        inputs.bind(rechecker)
        recheck = flags + [rechecker, "--build-report", build_report, "--native-sha256", image.IMAGE,
                           "--source-sha256", image.SOURCE]
        before_path = output / "complete-build-before.json"
        run("complete-build-before", recheck + ["--output", before_path], 300)
        before = json.loads(inputs.bind(before_path))
        contract = image.validate(before, build_report, inputs.bind)
        top = json.loads(inputs.bind(build_report))
        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
        derivations = {}
        for name, body in entry.planned(original).items():
            path = output / "derivations" / name
            path.write_bytes(body)
            producers[str(path)] = base.identity(inputs.bind(path))
            derivations[name] = dict(path=str(path), **base.identity(body))
        config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND, original_repository=str(original),
            build_directory=str(build), derivations_directory=str(output / "derivations"), producers=producers,
            executed_derivations=derivations, original_profiles=dict(historical=entry.HISTORICAL),
            paired_build_report=dict(path=str(build_report), **base.identity(inputs.bind(build_report))),
            complete_build_recheck=dict(path=str(before_path), **base.identity(inputs.bind(before_path))))
        config_path = output / "config.json"
        dump(config_path, config)
        inputs.bind(config_path)
        admission, profile, historical, driver = entry.install(config_path)
        profile.admit_build(build, inputs.bind)
        unused, inverse800 = profile.restore_800(inputs.bind(build / "runtime.hepta", image.SOURCE), inputs.bind)
        dump(output / "complete2350-original800-inverse.json", inverse800)
        inputs.bind(output / "complete2350-original800-inverse.json")
        build_sha = base.sha(inputs.bind(build / "build.json"))
        run("native", flags + [HERE / "entry.py", "--admission-config", config_path,
            "--suite", args.suite, "--repository", original, "--build-directory", build,
            "--expected-build-sha256", build_sha, "--bool-reference", bool_reference,
            "--references-directory", shared, "--owner-directory", reader, "--output", output / "native"], 1800)
        run("pure", flags + [HERE / "read.py", "--admission-config", config_path,
            "--native-directory", output / "native", "--reader-directory", reader, "--output", output / "readback"], 1800)
        native_path, pure_path = output / "native/report.json", output / "readback/report.json"
        native_raw, pure_raw = inputs.bind(native_path), inputs.bind(pure_path)
        native, pure = json.loads(native_raw), json.loads(pure_raw)
        cases, sessions = (27, 36) if args.suite == "bool27" else (24, 29)
        base.need(native["status"] == "PASS_701_COMPARISONS_WITH_ORIGINAL_FAILURES_RETAINED"
            and pure["status"] == "PASS_ORIGINAL_HISTORICAL_FINAL_AND_ALL_COMPLETE_OWNER_FRAMES_ON_EXACT2350"
            and pure["original_final_qualification"]["cases"] == cases
            and pure["complete_owner_counts"]["sessions"] == sessions
            and pure["suite"] == native["suite"] == args.suite
            and pure["source_sha256"] == native["source_sha256"] == image.SOURCE
            and pure["native_sha256"] == native["native_sha256"] == image.IMAGE,
            "same complete actual original gate and independent full Owner replay")
        after_path = output / "complete-build-after.json"
        run("complete-build-after", recheck + ["--output", after_path], 300)
        after = json.loads(inputs.bind(after_path))
        base.need(before == after and image.validate(after, build_report, inputs.bind) == contract,
                  "whole same-image paired build proof unchanged after original gates")
        base.need(not inputs.recheck(), "every bound original/reference/producer/process file remains unchanged")
        result.update(status="PASS_ORIGINAL_HISTORICAL_GROUP_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2350",
            actual_cases=cases, original_final_qualification=pure["original_final_qualification"],
            complete_owner_counts=pure["complete_owner_counts"], original_dtype_failures_retained=True,
            complete_native_files=pure["complete_native_files"], complete_native_bytes=pure["complete_native_bytes"],
            native_report=dict(path=str(native_path), **base.identity(native_raw)),
            readback_report=dict(path=str(pure_path), **base.identity(pure_raw)),
            complete_build_before=dict(path=str(before_path), **base.identity(inputs.bind(before_path))),
            complete_build_after=dict(path=str(after_path), **base.identity(inputs.bind(after_path))),
            original_reference_source_proof=reference_proof, original800_full_source_inverse=True,
            explicit_image_admission=contract, all_inputs_unchanged=True)
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["processes"], result["inputs"] = stages, inputs.rows
    dump(output / "report.json", result)
    print(json.dumps({key:value for key,value in result.items() if key in
        ("status", "suite", "original_final_qualification", "complete_owner_counts", "error")}))
    return 0 if result["status"] == "PASS_ORIGINAL_HISTORICAL_GROUP_AND_COMPLETE_OWNER_REPLAY_ON_EXACT2350" else 1


if __name__ == "__main__":
    raise SystemExit(main())
