#!/usr/bin/env python3
"""Run frozen numerical and Owner predicates with explicit profile admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trunc_profile_native_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def reference_profile(directory, suite):
    profile_raw = (directory / "profile.json").read_bytes()
    value = json.loads(profile_raw)
    report_raw = (directory / "report.json").read_bytes()
    report = json.loads(report_raw)
    c.need(value["schema"] == "heptatorch.f64-trunc-profile.reference.v1"
           and value["status"] == "PASS_EXPLICIT_PROFILE_REFERENCE"
           and value["profile"] == c.PROFILE and value["suite"] == suite,
           "actual explicit profile reference identity")
    c.need(value["torch_executed"] is True and value["numerical_oracle_rewritten"] is False
           and value["original_output_bytes_rewritten"] is False
           and value["process_id"] == report["process_id"], "unchanged collector executed in the observed process")
    expected_env = {"MKL_CBWR": "COMPATIBLE", "ATEN_CPU_CAPABILITY": "avx2",
                    "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    for key in ("environment_selected_before_torch_import", "environment_after_collection"):
        c.need(all(value[key].get(name) == entry for name, entry in expected_env.items())
               and "MKL_ENABLE_INSTRUCTIONS" not in value[key], "explicit selected execution environment")
    c.need(value["loaded_members"] == report["loaded_members_after"]
           and value["actual_mkl_mode"]["library_sha256"] == report["loaded_members_after"]["torch/lib/libtorch_cpu.so"]["sha256"],
           "mode availability probe belongs to the actual loaded pinned library")
    c.need(value["actual_mkl_mode"]["environment_is_mode_measurement"] is False,
           "environment selection does not substitute for a measured MKL mode")
    own_reference = [HERE / name for name in ("reference.py", "collect_reference.py", "common.py", "inputs-lock.json")]
    expected_sources = dict(c.locked_sources(), **c.identities(own_reference))
    c.need(value["source_files"] == expected_sources, "all frozen collector and profile producer identities")
    collector = "tests/" + c.SUITES[suite] + "/reference.py"
    c.need(value["unchanged_collector"] == collector
           and value["unchanged_collector_sha256"] == expected_sources[collector], "the exact frozen collector")
    c.need({"report.json", "observations.jsonl.gz"} <= set(value["original_outputs"]), "complete original numerical outputs")
    for name, identity in value["original_outputs"].items():
        c.need(Path(name).name == name, "one original output basename")
        raw = (directory / name).read_bytes()
        c.need(identity == dict(bytes=len(raw), sha256=c.sha(raw)), "unchanged original output: " + name)
    c.need(c.file_hash(directory / "profile-cpuinfo.txt") == value["cpuinfo_sha256"]
           and c.file_hash(directory / "profile-maps.txt") == value["maps_sha256"], "complete CPU and mapped-library observations")
    fixed = json.loads((HERE / "inputs-lock.json").read_bytes())["expected_populations"][suite]
    c.need(all(report[key] == expected for key, expected in fixed.items()), "complete unchanged fixture population")
    process = json.loads((directory / "process.json").read_bytes())
    c.need(process["exit_code"] == 0 and process["timed_out"] is False
           and process["collector_sha256"] == c.file_hash(HERE / "collect_reference.py"), "actual successful profile collector process")
    for name in ("stdout", "stderr"):
        raw = (directory / ("process." + name)).read_bytes()
        c.need(process[name + "_EOF"] is True and process[name + "_bytes"] == len(raw)
               and process[name + "_sha256"] == c.sha(raw), "complete actual collector stream")
    c.need(process["stderr_bytes"] == 0, "clean actual collector stderr")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    c.need(all(report[key] == entry for key, entry in terminal.items()), "unchanged collector terminal and report agree")
    return dict(profile_sha256=c.sha(profile_raw), report_sha256=c.sha(report_raw),
                observations_sha256=report["observations_sha256"], process_sha256=c.file_hash(directory / "process.json"))


def source_inventory():
    paths = [HERE / name for name in ("run.py", "binding.py", "cold_build.py", "common.py",
                                      "reference.py", "collect_reference.py", "inputs-lock.json")]
    paths += [c.ROOT / "tools/current_runtime/f64_trunc_profile_v1" / name
              for name in ("compose.py", "kernels.hepta", "source-lock.json")]
    return dict(c.locked_sources(), **c.identities(paths))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(c.SUITES), required=True)
    parser.add_argument("--profile", choices=[c.PROFILE], required=True)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-source-sha256", required=True)
    parser.add_argument("--expected-parent-sha256", required=True)
    args = parser.parse_args()
    c.need(__debug__ and not args.output.exists(), "assertions enabled and fresh native output")
    sources = source_inventory()
    reference = reference_profile(args.reference, args.suite)
    profile_binding = c.module(HERE / "binding.py", "trunc_profile_complete_binding")
    gate_path = HERE.parent / c.SUITES[args.suite] / "run.py"
    gate = c.module(gate_path, "trunc_profile_unchanged_native_gate")
    old_binder = gate.binder
    bindings = []

    def bind(report_path, binary, source_sha256):
        bound = profile_binding.bind(report_path, binary, source_sha256, args.expected_parent_sha256)
        if args.suite == "join":
            join_bound = old_binder.bind(report_path, binary, source_sha256)
            c.need(all(bound[key] == value for key, value in join_bound.items()), "unchanged original join kernel admission")
            bound["original_join_admission_unchanged"] = True
        bindings.append(bound)
        return bound

    gate.binder = SimpleNamespace(bind=bind, STANDALONE_SOURCE=args.expected_source_sha256,
                                 SOURCE_SHA256=args.expected_source_sha256)
    original_argv = list(sys.argv)
    source_flag = "--source-sha256" if args.suite == "join" else "--expected-source-sha256"
    sys.argv = [str(gate_path), "--binary", str(args.binary), "--build-report", str(args.build_report),
                "--reference", str(args.reference), "--output", str(args.output), source_flag, args.expected_source_sha256]
    try:
        gate.main()
        c.need(len(bindings) == 2 and bindings[0] == bindings[1], "unchanged complete cold build before and after execution")
        c.need(sources == source_inventory() and reference == reference_profile(args.reference, args.suite),
               "all old predicates, profile sources and reference bytes unchanged")
        report_raw = (args.output / "report.json").read_bytes()
        report = json.loads(report_raw)
        c.need(report["build"] == bindings[0] and report["native_executed"] is True
               and report["status"].startswith("PASS_"), "complete frozen native gate passed")
        c.save(args.output / "profile-native.json", dict(schema="heptatorch.f64-trunc-profile.native.v1",
            status="PASS_UNCHANGED_NATIVE_PROFILE_GATE", profile=args.profile, suite=args.suite,
            build=bindings[0], reference=reference, native_report_sha256=c.sha(report_raw),
            source_files=sources, unchanged_gate=str(gate_path.relative_to(c.ROOT)),
            gate_sha256=c.file_hash(gate_path), numerical_and_owner_predicates_unchanged=True,
            adaptation="Only the gate module's binder reference selects strict profile source admission.",
            native_executed=True, actual_torch_comparison=True, default_runtime_changed=False,
            universal_nan_bit_guarantee=False, full_pytorch_rewrite_complete=False))
    except BaseException:
        args.output.mkdir(parents=True, exist_ok=True)
        c.save(args.output / "profile-failure.json", dict(profile=args.profile, suite=args.suite,
            traceback=traceback.format_exc(), source_files=sources, reference=reference))
        raise
    finally:
        gate.binder = old_binder
        sys.argv = original_argv


if __name__ == "__main__":
    main()
