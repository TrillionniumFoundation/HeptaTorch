#!/usr/bin/env python3
"""Bind the complete qualified2019 build before the unchanged original Sum32 worker."""
import hashlib
import json
from pathlib import Path
import stat
import types

SOURCE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
FUNCTIONS = 2019
UNITS = 37
READER = "tests/typed_view_vjp_combined_v1/build_binding.py"
READER_SHA = "14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"
BUILDER_SHA = "2717e80b4e6c045f05b86c65aa9956a815ae7d7c62ab147a872582e3482ee7e0"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def stable(path):
    requested = Path(path)
    need(not requested.is_symlink(), "ordinary build input, without a final symlink")
    path = requested.resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "entire ordinary build input")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size,
         "build input unchanged during complete read")
    return raw


def load(path, pin, name, bind):
    raw = bind(path, pin)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def admit(directory, expected, bind):
    directory = Path(directory).resolve(strict=True)
    need(directory.name == "native", "complete existing native build directory")
    report_path = directory / "build.json"
    report_raw = bind(report_path, expected)
    outer_path = directory.parent / "candidate.json"
    outer_raw = bind(outer_path)
    outer = json.loads(outer_raw)
    builders = [Path(path).resolve(strict=True) for path in outer["source_files"]
                if path.endswith("/tools/current_runtime/typed_view_vjp_combined_v1/build.py")]
    need(len(builders) == 1, "one exact complete2019 builder in the original source inventory")
    bind(builders[0], BUILDER_SHA)
    reader_path = builders[0].parents[3] / READER
    reader = load(reader_path, READER_SHA, "sum32_complete2019_build_reader", bind)
    need((reader.SOURCE_SHA, reader.NATIVE_SHA, reader.FUNCTIONS) == (SOURCE_SHA, NATIVE_SHA, FUNCTIONS),
         "the exact unchanged qualified2019 reader")
    bound = reader.bind_current(report_path, directory / "heptatorch")
    need(bound["source_sha256"] == SOURCE_SHA and bound["native_sha256"] == NATIVE_SHA
         and bound["functions"] == FUNCTIONS and bound["units"] == UNITS,
         "exact2019 native identity")
    need(bound["build_report"] == dict(bytes=len(report_raw), sha256=sha(report_raw))
         and bound["candidate"] == dict(bytes=len(outer_raw), sha256=sha(outer_raw)),
         "the actual full build and candidate receipts")
    for key in ("complete_build_custody_rechecked", "all_external_build_inputs_rechecked",
                "complete_parent_and_original_source_inverses_rechecked",
                "complete_child_source_inverses_rechecked"):
        need(bound[key] is True, "the complete existing2019 admission: " + key)
    need(len(bound["complete_native_artifacts"]["artifacts"]) == 117,
         "all117 actual source, object, tool and process artifacts")
    need(bound["runtime_qualified"] is False and bound["native_executed"] is False,
         "source/build custody alone does not supply numeric qualification")
    for name, identity in bound["source_files"].items():
        raw = bind(Path(name), identity["sha256"])
        need(len(raw) == identity["bytes"], "whole producer source length")
    bind(directory / "runtime.hepta", SOURCE_SHA)
    bind(directory / "heptatorch", NATIVE_SHA)
    need(bind(report_path, expected) == report_raw and bind(outer_path) == outer_raw,
         "complete top-level receipts unchanged after admission")
    return bound


def build_binding(directory, expected, out, bind):
    """The original Sum32 helper API; every assertion remains in the fixed full reader."""
    directory, out = Path(directory), Path(out)
    before = admit(directory, expected, bind)
    dump(out / "complete2019-build-before.json", before)
    profile = out / "profile"
    profile.mkdir()
    for name, pin in (("heptatorch", NATIVE_SHA), ("runtime.hepta", SOURCE_SHA),
                      ("actual-build.json", expected)):
        original = directory / ("build.json" if name == "actual-build.json" else name)
        raw = bind(original, pin)
        target = profile / name
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(0o500 if name == "heptatorch" else 0o400)
        need(bind(target, pin) == raw, "complete independently copied native execution input")
        need(original.stat().st_ino != target.stat().st_ino
             or original.stat().st_dev != target.stat().st_dev,
             "the execution image is an independent physical copy")
    dump(profile / "admission.json", dict(
        schema="heptatorch.common2019.original-sum32.complete-build-bridge.v1",
        source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA, functions=FUNCTIONS, units=UNITS,
        complete_native_artifacts=117, actual_build_sha256=expected,
        reader_locator="tests reader beside the one SHA-bound original2019 builder",
        reader_sha256=READER_SHA, complete_existing2019_admission=before,
        descriptor_bytes=672, state_format="HTSINT02", backing_format="HTOSIN02",
        native_executed=False, runtime_qualified=False, old_PASS_transferred=False))
    return profile

