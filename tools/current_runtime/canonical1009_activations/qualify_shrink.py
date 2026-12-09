#!/usr/bin/env python3
"""Run the frozen384 Shrink observer after complete actual1009 source admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
NATIVE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
INVERSE = "344ba167a325e95f3ff162b3df3486c1b93efd07a5a46421495b78adc5862cf1"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
OBSERVER = "d1aa9d928eb37d7ac52feb326a774f7e09515b3a240ea8c6522db74a6bcae5d1"
FIXTURES = "152c0e0bbed8429b467d9393a152997aacafab3b7f38a6cd1a9ff2c529045a29"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def run(args):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated unoptimized source-bound numerical process")
    need(Path.cwd().resolve() == ROOT, "actual repository working directory")
    args.build = args.build.resolve(strict=True)
    args.second_build = args.second_build.resolve(strict=True)
    args.output = args.output.absolute()
    need(args.build != args.second_build and not args.output.exists(), "two distinct cold builds and fresh evidence")
    admission = args.output.with_name(args.output.name + "-source-admission")
    admission.mkdir(parents=True, exist_ok=False)
    watched = {}

    def bind(path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical source dependency")
        before = path.lstat()
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1, "single-link source dependency")
        raw = path.read_bytes()
        after = path.lstat()
        identity = lambda info: (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        need(identity(before) == identity(after), "complete dependency unchanged during read")
        need(expected is None or sha(raw) == expected, "fixed complete dependency digest: " + str(path))
        need(path not in watched or watched[path] == raw, "consistent dependency bytes")
        watched[path] = raw
        return raw

    def load(path, role, expected):
        raw = bind(path, expected)
        spec = importlib.util.spec_from_file_location("canonical1009_shrink_" + role, path)
        module = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        return module

    bind(Path(__file__).resolve())
    inverse = load(HERE / "source_inverse.py", "inverse", INVERSE)
    common = load(ROOT / "tools/current_runtime/unified_cpu/qualify.py", "build", COMMON)
    first, left_inputs = common.admit_build(ROOT, args.build)
    second, right_inputs = common.admit_build(ROOT, args.second_build)
    need(first["functions"] == second["functions"] == 1009
         and first["source_sha256"] == second["source_sha256"] == SOURCE
         and first["native_sha256"] == second["native_sha256"] == NATIVE
         and first["units"] == second["units"], "two actual complete1009 source/object/ELF identities")
    for path, raw in {**left_inputs, **right_inputs}.items():
        need(bind(path, sha(raw)) == raw, "complete physical build inputs")
    source = bind(args.build / "runtime.hepta", SOURCE)
    need(bind(args.second_build / "runtime.hepta", SOURCE) == source, "same complete actual source in both builds")
    canonical, proof = inverse.verify(source, bind)
    need(proof["whole_actual_to_original800_source_chain_verified"] is True
         and proof["numerical_qualification_transferred"] is False, "whole source inverse grants no numerical credit")
    observer = ROOT / "tools/current_runtime/shrink_layout_f32/qualify_geometry.py"
    bind(observer, OBSERVER)
    bind(observer.parent / "fixtures.py", FIXTURES)
    save(admission / "source.json", dict(schema="heptatorch.canonical1009-shrink.source-admission.v1",
        status="PASS_SOURCE_AND_BUILD_ADMISSION_ONLY", actual_source_sha256=SOURCE, actual_native_sha256=NATIVE,
        original800_sha256=sha(canonical), complete_source_proof=proof,
        original_observer_sha256=OBSERVER, original_observer_bytes_modified=False,
        original_numerical_predicates_modified=False, expected_cases=384,
        inputs={str(path):dict(bytes=len(raw), sha256=sha(raw)) for path, raw in watched.items()},
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False))
    saved_argv = sys.argv
    code = None
    try:
        sys.argv = [str(observer), "--build", str(args.build), "--output", str(args.output)]
        try:
            runpy.run_path(str(observer), run_name="__main__")
        except SystemExit as result:
            code = result.code
        need(code == 0, "the entire frozen384-case observer must exit0")
        report = json.loads((args.output / "report.json").read_bytes())
        need(report["status"] == "PASS_SHRINK_GEOMETRY384" and report["cases"] == 384
             and report["mismatches"] == [] and report["source_sha256"] == SOURCE
             and report["native_sha256"] == NATIVE and report["functions"] == 1009,
             "all actual384 cases on this same1009 image")
        need(all(bind(path, sha(raw)) == raw for path, raw in list(watched.items())),
             "every complete source/build input survives actual numerical execution")
        save(admission / "completed.json", dict(status="PASS_ACTUAL1009_SHRINK384",
            original_observer_exit_code=code, actual_cases=384, native_sha256=NATIVE,
            original_observer_report_sha256=sha((args.output / "report.json").read_bytes()),
            all_inputs_unchanged=True, independent_physical_readback_completed=False,
            full_pytorch_rewrite_complete=False))
    except BaseException:
        save(admission / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
            original_observer_exit_code=code, numerical_qualification_transferred=False))
        raise
    finally:
        sys.argv = saved_argv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
