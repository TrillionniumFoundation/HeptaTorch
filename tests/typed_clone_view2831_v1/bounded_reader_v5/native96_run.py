#!/usr/bin/env python3
"""Run or completely replay the original direct-view96 gate on the exact 2831 ELF."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXED = ROOT / "tests/fixed_torch_ci_v2"
FIXED_MANIFEST = "39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46"
COMMON_SHA = "a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if raw != path.read_bytes():
        raise ValueError("entire loaded coordinator unchanged")
    return module


def replay_source(args, adapter, common):
    root = args.native_root.resolve(strict=True)
    source = root / "source"
    common.need(adapter.pin(adapter.read(adapter.ROWS)) == adapter.ROWS_PIN,
                "entire fixed complete-report reader before preflight import")
    complete_rows = load(adapter.ROWS, "view2831_complete_original_native_report_preflight")
    original = complete_rows.load_report(root / "native96-v1/report.json")
    common.need(original["status"] == "PASS_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE"
                and len(original["rows"]) == len(original["sessions"]) == 96
                and original["failures"] == [], "all complete actual 2831 native96 successes")
    profile_path = source / "profile.py"
    common.need(common.simple(common.identity(profile_path)) == original["sources"][str(profile_path)],
                "the entire actual native profile before any replay import")
    profile = load(profile_path, "view2831_native96_replay_profile")
    common.need(profile.SOURCE == adapter.SOURCE and original["source"] == profile.SOURCE
                and original["native"] == profile.NATIVE
                and profile.BINARY.resolve(strict=True) == args.binary.resolve(strict=True)
                and profile.BUILD_REPORT.resolve(strict=True) == args.build_report.resolve(strict=True),
                "the exact actual native source, full build receipt and ELF")
    args.output.mkdir(parents=True, exist_ok=False)
    target = args.output / "source"
    target.mkdir()
    pure, proof = adapter.pure(root, profile.NATIVE)
    rows = adapter.read(adapter.ROWS)
    common.need(adapter.pin(rows) == adapter.ROWS_PIN,
                "entire fixed complete-report row reader before copying")
    bootstrap, bootstrap_proof = adapter.pure_bootstrap(args.basis_restored, target, source,
        args.repository, args.binary, profile.NATIVE)
    (target / "replay.py").write_bytes(pure)
    (target / "bootstrap.py").write_bytes(bootstrap)
    (target / "complete_report_rows.py").write_bytes(rows)
    common.save(target / "complete-source-inverses.json", dict(
        schema="heptatorch.typed-view2831.native96-pure-source.v1",
        pure=proof, bootstrap=bootstrap_proof, original_native_source=common.identity(source / "run.py"),
        every_original_numeric_and_complete_owner_byte_predicate_preserved=True,
        acquisition_observer_contract="heptatorch.complete-owner-publication-observer.v2",
        original_cross_mutating_command_host_pointer_premise_corrected=True,
        complete_report_reader_and_spool=adapter.ROWS_PIN,
        original_complete_raw_Replay_class_reused=True, children_permitted=0,
        native_executed=False, Torch_executed=False))
    return target, original


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("repository", "binary", "build-report", "basis-restored", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--actual", type=Path)
    parser.add_argument("--native-root", type=Path)
    parser.add_argument("--build-binding", type=Path)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use the original isolated unoptimized -I -S -B coordinator")
    args.output = args.output.absolute()
    adapter = load(HERE / "native96_adapter.py", "view2831_native96_runtime_adapter")
    if hashlib.sha256((FIXED / "common.py").read_bytes()).hexdigest() != COMMON_SHA:
        raise ValueError("whole original physical-input and receipt predicates before import")
    common = load(FIXED / "common.py", "view2831_native96_process_common")
    common.need(args.repository.resolve(strict=True) == ROOT, "explicit complete coordinator checkout")
    producers = common.source_manifest(FIXED, FIXED_MANIFEST)
    original_inputs, original_proof = adapter.check_originals()
    producers.update({path: common.identity(path) for path in original_inputs})
    for name in ("native96_adapter.py", "native96_prepare.py", "native96_run.py", "complete_report_rows.py"):
        producers[str(HERE / name)] = common.identity(HERE / name)
    if args.mode == "native":
        common.need(args.actual is not None and args.native_root is None,
                    "native execution requires the complete actual reference and a fresh output")
        prepare = load(HERE / "native96_prepare.py", "view2831_native96_complete_preparation")
        result = prepare.prepare(args.repository, args.binary, args.build_report,
                                 args.basis_restored, args.actual, args.output, args.build_binding)
        source = Path(result["source"])
    else:
        common.need(args.native_root is not None and args.actual is None,
                    "pure replay consumes one complete actual native96 capture")
        source, original = replay_source(args, adapter, common)
        del original  # The original pure child reopens and compares every report field.
    process_path = FIXED / "basis-process.py"
    supervisor = load(process_path, "view2831_native96_original_process_supervisor")
    directory = args.output / "process"
    directory.mkdir()
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(source / "bootstrap.py")]
    timeout = 3600
    common.save(directory / "request-intent.json", dict(argv=command, cwd=str(ROOT), timeout_seconds=timeout))
    status = "FAIL_COMPLETE_2831_DIRECTVIEW96_" + args.mode.upper()
    report = dict(schema="heptatorch.typed-view2831.native96-coordinator.v1", status=status, mode=args.mode,
                  complete_original_source_proof=original_proof,
                  actual_native_executed=False, Torch_executed=False,
                  component_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    try:
        receipt = supervisor.execute(command, directory, timeout, cwd=ROOT)
        report["process"] = receipt
        common.need(common.complete_receipt(receipt, command),
                    "complete authoritative zero-exit process, both EOF and no forced cleanup")
        common.need(json.loads(common.read(directory / "runner.json")) == receipt,
                    "the complete persisted process terminal")
        for channel in ("stdout", "stderr"):
            common.need(common.simple(common.identity(directory / ("runner." + channel))) ==
                        dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                        "each whole supervisor stream through EOF")
        if args.mode == "native":
            native = json.loads(common.read(args.output / "native96-v1/report.json"))
            bootstrap = json.loads(common.read(args.output / "bootstrap-outcome.json"))
            common.need(native["status"] == "PASS_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE"
                and bootstrap["status"] == "PASS_NEW2831_ORIGINAL_DIRECTVIEW96_NATIVE"
                and len(bootstrap["permitted_native_processes"]) == 96
                and bootstrap["audit_violations"] == [] and bootstrap["frozen_input_census_unchanged"]
                and native["failures"] == [] and len(native["rows"]) == len(native["sessions"]) == 96,
                "all 96 real HIA sessions and all full original numerical and complete Owner-byte assertions")
            counters = dict(cases=len(native["rows"]),
                view_calls=sum(row["view_calls"] for row in native["rows"]),
                clone_calls=sum(row["clone_calls"] for row in native["rows"]),
                backward_calls=sum(row["backward_calls"] for row in native["rows"]),
                retention_calls=sum(row["retention_calls"] for row in native["rows"]),
                early_public_view_releases=sum(row["view_public_release"] is not None for row in native["rows"]))
            common.need(counters == dict(cases=96, view_calls=96, clone_calls=192, backward_calls=384,
                                          retention_calls=384, early_public_view_releases=48),
                        "the full predeclared direct-view96 operation population")
            report.update(status="PASS_COMPLETE_2831_ORIGINAL_DIRECTVIEW96_NATIVE", counters=counters,
                actual_native_executed=True, source=native["source"], native=native["native"],
                frames=sum(row["frames"] for row in native["sessions"]),
                owners=sum(row["owner_observations"] for row in native["sessions"]),
                complete_logical_owner_bytes=sum(row["owner_storage"]["cumulative_raw_bytes"]
                                                for row in native["sessions"]))
        else:
            pure = json.loads(common.read(args.output / "pure96-v1/complete-readback.json"))
            bootstrap = json.loads(common.read(args.output / "bootstrap-outcome.json"))
            common.need(pure["status"] == "PASS_COMPLETE2831_ORIGINAL_DIRECTVIEW96_RAW_REPLAY"
                and pure["cases"] == 96 and pure["children_started"] == 0
                and pure["all_original_owners_and_blocks_consumed"]
                and pure["complete_original_frame_EOF"] and pure["all_original_normal_outcomes_identical"]
                and pure["native_executed"] is False and pure["Torch_executed"] is False
                and bootstrap["status"] == "PASS_NEW2831_ORIGINAL_DIRECTVIEW96_PURE"
                and bootstrap["permitted_native_processes"] == []
                and bootstrap["audit_violations"] == [] and bootstrap["frozen_input_census_unchanged"],
                "complete original pure loop, every raw frame, every physical Owner and no native child")
            resource_path = args.output / "pure96-v1/complete-case-resource-observations.jsonl"
            resources = [json.loads(line) for line in common.read(resource_path).splitlines()]
            phases = ("case-start", "all-original-finish-predicates-passed", "only-checked-byte-cache-released")
            common.need(len(resources) == 96 * len(phases), "three real resource observations per complete case")
            for index in range(96):
                group = resources[index * 3:index * 3 + 3]
                common.need([row["phase"] for row in group] == list(phases)
                    and all(row["case"] == "case-%04d" % index for row in group),
                    "each original Replay finish precedes its own cache release")
            report.update(status="PASS_COMPLETE_2831_ORIGINAL_DIRECTVIEW96_RAW_REPLAY",
                source=pure["source"], native=pure["native"], cases=96, frames=pure["frames"],
                owners=pure["owners"], complete_logical_owner_bytes=pure["complete_logical_owner_bytes"],
                complete_original_raw_replay=True, children_started_by_pure_reader=0,
                complete_case_resource_observations=common.identity(resource_path),
                maximum_replay_rss_kib=max(row["resources"]["maximum_rss_kib"] for row in resources),
                original_owner_consumption_sets_preserved_after_cache_release=True)
        common.unchanged(producers)
        report["source_inputs"] = producers
    except BaseException as error:
        report.update(error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        common.save(args.output / "coordinator-report.json", report)
        raise
    common.save(args.output / "coordinator-report.json", report)
    print(json.dumps({key: value for key, value in report.items()
                      if key in ("status", "counters", "source", "native", "frames", "owners",
                                 "complete_logical_owner_bytes")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
