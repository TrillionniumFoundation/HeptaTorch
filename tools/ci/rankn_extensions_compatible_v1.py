#!/usr/bin/env python3
"""Build and qualify explicit compatible profiles after the original cold bases."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CURRENT = ROOT / "tools/current_runtime"
PROFILE = "compatible-preserve"
BASES = {
    "common2019": dict(parent_source="f6e1717ea1c350e843e800a4283362e6fcb73a3d99375fad1894b7f673cbedc2",
        parent_native="10f8f5001a0d4f67c67c0fa7c97de98c5431a4a37547e402a0ce5baefcc5d8b3",
        source="d2cf30aaabf3a84788e986f56bfbb513ce4d1e4e83202f41a770d03c5d17ae16",
        native="ad4c942c2276546a1cfe84bced20e39cd8faee79d438f2873db8581b0e7e73b7",
        functions=2037, units=37, portable="linker_input32_v1",
        linker="8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"),
    "chain2414": dict(parent_source="dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d",
        parent_native="2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2",
        source="81cecfcff474d965a04c7bd8e7d464f16e09cceaedec4c3d536c4c28ccd1c608",
        native="4691a7ccef61dca101c861e793ad810ff54f5a0713d724f221b2a4cf1ff0bb68",
        functions=2433, units=44, portable="linker_image16_v1",
        linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
}
EXPECTED = {
    "rounding": dict(status="PASS_NATIVE_ACTUAL_TORCH_ROUNDING", cases=322, retained_views=12,
        unary_calls=2004, compared_elements=134256, protocol_refusals=78, allocation_refusals=6,
        smaller_recovery_calls=12, stale_input_rollbacks=336, native_executed=True),
    "legacy": dict(status="PASS_NATIVE_ACTUAL_TORCH_LEGACY_F64", cases=92, calls=368,
        compared_elements=68960, protocol_refusals=12, stale_input_rollbacks=92, native_executed=True),
    "join": dict(status="PASS_NATIVE_JOIN_PROMOTION", cases=658, successes=591, errors=67,
        controls=37, lifetime_cases=6, actual_allocation_failures=6, recovery_cases=6, native_executed=True),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable file: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path):
    return json.loads(read(path))


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def save(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    temporary.replace(path)


def parent_binding(path, base):
    expected = BASES[base]
    parent = load(path)
    need(parent["schema"] == "heptatorch.rankn-extensions.build.v1"
         and parent["status"] == "PASS_NATIVE_BUILD_ONLY"
         and parent["native_application_built"] is parent["all_bound_inputs_unchanged"] is True,
         "original complete quiet extension cold build")
    need(parent["functions"] == expected["functions"] - 2
         and parent["source"] == identity(path.parent / "aggregate.hepta")
         and parent["source"]["sha256"] == expected["parent_source"]
         and parent["native"] == identity(path.parent / "native/heptatorch")
         and parent["native"]["sha256"] == expected["parent_native"], "exact original quiet products")
    need(bool(parent.get("legacy_f64_rounding")) == (base == "chain2414"), "original selected legacy stage")
    package = "f64_rounding_nan_v1" if base == "chain2414" else "rankn_rounding_v1"
    binder = module(ROOT / "tests" / package / "binding.py", "compatible_original_build_binding")
    bound = binder.bind(path.parent / "native/build.json", path.parent / "native/heptatorch", expected["parent_source"])
    need(bound["functions"] == expected["functions"] - 2 and bound["objects"] == expected["units"]
         and bound["linker_sha256"] == expected["linker"], "original complete cold object population and linker")
    for stage in parent["stages"]:
        need(stage["returncode"] == 0 and stage["timed_out"] is False and stage["streams_complete"] is True,
             "complete original construction process")
        directory = path.parent / "processes" / stage["name"]
        need(identity(directory / "stdout.bin") == stage["stdout"]
             and identity(directory / "stderr.bin") == stage["stderr"], "complete original construction streams")
    return dict(report=identity(path), source=parent["source"], native=parent["native"],
                parent_route=parent["parent_route"], bound=bound)


def profile_binding(admission_path, native_path, base):
    expected = BASES[base]
    admission = load(admission_path)
    need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and admission["profile"] == PROFILE
         and admission["complete_parent_inverse"] is True
         and admission["parent_source_sha256"] == expected["parent_source"]
         and admission["source_sha256"] == expected["source"]
         and admission["functions"] == expected["functions"], "exact final explicit profile composition")
    need(identity(admission_path.with_name("aggregate.hepta"))["sha256"] == expected["source"],
         "complete composed source unchanged")
    binder = module(ROOT / "tests/f64_trunc_profile_v1/binding.py", "compatible_profile_build_binding")
    bound = binder.bind(native_path, native_path.parent / "heptatorch", expected["source"], expected["parent_source"])
    need(bound["native_sha256"] == expected["native"] and bound["objects"] == expected["units"]
         and bound["functions"] == expected["functions"] and bound["linker_sha256"] == expected["linker"],
         "fresh complete profile image, objects and selected linker")
    return bound


def build(args):
    expected = BASES[args.base]
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "processes").mkdir()
    result = dict(schema="heptatorch.rankn-extensions-compatible.build.v1", status="RUNNING",
                  base=args.base, profile=PROFILE, stages=[], inputs={}, native_executed=False,
                  runtime_qualified=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)

    def bind(path):
        path = Path(path).resolve(strict=True)
        observed = identity(path)
        need(result["inputs"].setdefault(str(path), observed) == observed, "stable coordinator input")

    def run(name, script, arguments):
        bind(script)
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        stage = dict(name=name, argv=argv, timeout_seconds=args.timeout)
        result["stages"].append(stage)
        save(args.output / "build.json", result)
        directory = args.output / "processes" / name
        directory.mkdir()
        started = time.monotonic()
        try:
            process = subprocess.run(argv, cwd=ROOT, capture_output=True, timeout=args.timeout)
            stdout, stderr = process.stdout, process.stderr
            stage.update(exit_code=process.returncode, timed_out=False, stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            stage.update(exit_code=None, timed_out=True, stdout_EOF=False, stderr_EOF=False)
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        stage.update(stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"),
                     elapsed_seconds=time.monotonic() - started)
        save(args.output / "build.json", result)
        if stage["exit_code"] != 0 or stderr:
            sys.stderr.buffer.write(stderr)
            raise RuntimeError("compatible build stage failed: " + name)
        print(json.dumps(dict(stage=name, status="PASS_PROCESS")), flush=True)

    try:
        for path in (Path(__file__), args.parent_build, args.compiler, args.linker):
            bind(path)
        result["original_quiet_build"] = parent_binding(args.parent_build, args.base)
        need(identity(args.linker)["sha256"] == expected["linker"], "explicit base-specific linker")
        aggregate = args.parent_build.parent / "aggregate.hepta"
        bind(aggregate)
        run("profile", CURRENT / "f64_trunc_profile_v1/compose.py", ["--parent", aggregate,
            "--expected-parent-sha256", expected["parent_source"], "--profile", PROFILE,
            "--output", args.output / "composed"])
        partition = CURRENT / "integrated_is_set_to1317_v1"
        for name in ("rng03.hepta", "owners.hepta"):
            bind(partition / name)
        run("partition", partition / "partition_portable.py", ["--runtime", args.output / "composed/aggregate.hepta",
            "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
            "--name", "rankn-extensions-compatible-v1", "--prefix", "f64profile", "--output", args.output / "source"])
        run("native", CURRENT / expected["portable"] / "portable.py", ["--manifest", args.output / "source/manifest.json",
            "--source-root", args.output / "source", "--compiler", args.compiler, "--linker", args.linker,
            "--output", args.output / "native"])
        result["build"] = profile_binding(args.output / "composed/source-admission.json", args.output / "native/build.json", args.base)
        need(result["original_quiet_build"] == parent_binding(args.parent_build, args.base), "original quiet build remains intact")
        need(all(identity(Path(path)) == value for path, value in result["inputs"].items()), "all coordinator inputs unchanged")
        result.update(status="PASS_COMPATIBLE_NATIVE_BUILD_ONLY", profile_composed_last=True, all_inputs_unchanged=True)
    except BaseException as error:
        result.update(status="FAIL_COMPATIBLE_BUILD", error=type(error).__name__ + ": " + str(error))
        raise
    finally:
        save(args.output / "build.json", result)
    print(json.dumps(dict(status=result["status"], **result["build"]), sort_keys=True))


def check(args):
    need(not args.output.exists(), "fresh same-image report destination")
    parent = parent_binding(args.parent_build, args.base)
    bound = profile_binding(args.profile_admission, args.native_build, args.base)
    gate = module(ROOT / "tests/f64_trunc_profile_v1/run.py", "compatible_frozen_profile_gate")
    sources = gate.source_inventory()
    results = {}
    for suite, expected in EXPECTED.items():
        path, reference_path = getattr(args, suite), getattr(args, suite + "_reference")
        report, profile = load(path), load(path.with_name("profile-native.json"))
        need(all(report.get(key) == value for key, value in expected.items()), "complete unchanged native population: " + suite)
        need(all(report["build"].get(key) == value for key, value in bound.items()), "same exact source and native image: " + suite)
        need(profile["status"] == "PASS_UNCHANGED_NATIVE_PROFILE_GATE" and profile["profile"] == PROFILE
             and profile["suite"] == suite and profile["build"] == report["build"]
             and profile["native_report_sha256"] == identity(path)["sha256"]
             and profile["numerical_and_owner_predicates_unchanged"] is True
             and profile["source_files"] == sources, "complete unchanged profile gate producer: " + suite)
        need(profile["reference"] == gate.reference_profile(reference_path, suite), "fresh explicit actual reference: " + suite)
        need(all(row["exit_code"] == 0 for row in report["sessions"]), "all native sessions finished successfully")
        results[suite] = dict(report=identity(path), profile_report=identity(path.with_name("profile-native.json")),
            reference=profile["reference"], counts=expected, sessions=len(report["sessions"]))
    need(parent == parent_binding(args.parent_build, args.base)
         and bound == profile_binding(args.profile_admission, args.native_build, args.base)
         and sources == gate.source_inventory(), "all complete builds and test producers unchanged")
    result = dict(schema="heptatorch.rankn-extensions-compatible.same-image.v1",
        status="PASS_SAME_IMAGE_COMPATIBLE_NATIVE_DIFFERENTIALS", base=args.base, profile=PROFILE,
        original_quiet_build=parent, build=bound, suites=results, same_source_and_executable=True,
        complete_parent_inverse=True, all_three_full_suites=True, numerical_predicates_unchanged=True,
        native_executed=True, actual_torch_comparison=True, default_runtime_changed=False,
        universal_nan_bit_guarantee=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], base=args.base, source_sha256=bound["source_sha256"],
                         native_sha256=bound["native_sha256"], suites=list(results)), sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build_parser = commands.add_parser("build", help="retain the quiet parent and freshly compile its explicit profile")
    check_parser = commands.add_parser("check", help="join the three complete actual native suites and their references")
    for child in (build_parser, check_parser):
        child.add_argument("--base", choices=tuple(BASES), required=True)
        child.add_argument("--parent-build", type=Path, required=True)
        child.add_argument("--output", type=Path, required=True)
    for name in ("compiler", "linker"):
        build_parser.add_argument("--" + name, type=Path, required=True)
    build_parser.add_argument("--timeout", type=int, default=3600)
    for name in ("profile-admission", "native-build", "rounding", "legacy", "join",
                 "rounding-reference", "legacy-reference", "join-reference"):
        check_parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    if args.command == "build":
        need(args.timeout > 0, "positive build timeout")
    for name, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, name, value.absolute())
    (build if args.command == "build" else check)(args)


if __name__ == "__main__":
    main()
