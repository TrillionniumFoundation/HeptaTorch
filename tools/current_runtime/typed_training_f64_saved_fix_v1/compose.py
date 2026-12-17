#!/usr/bin/env python3
"""Compose unified3061 from the two complete fixed programs and unchanged Saved graft."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=9998305, sha256="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397")
DONOR = dict(bytes=9219023, sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b")
SOURCE = dict(bytes=10020515, sha256="c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393")
GRAFT = dict(bytes=14049, sha256="3aa72a411bd4269dabee9aa1fead3c0f6928e2486815d03a69e36342d1fc8aa4")
INPUTS = dict(bytes=3923, sha256="5fb53fc230826718dda444279cbed7ce10b807589524e7c4e8a785607dcd2ba8")
ORIGINAL = "tools/current_runtime/rankn_logical_not_v2/build.py"
ORIGINAL_IDENTITY = dict(bytes=6543, sha256="0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213")
OWN_FILES = ("graft.py", "inputs-lock.json", "compose.py", "build.py", "build-derivation.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete production input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete production input")
    need(expected is None or identity(raw) == expected, "exact complete production input identity")
    return raw


def compose(parent, expected_parent_sha256, repository, donor, parent_package):
    need(__debug__ and expected_parent_sha256 == PARENT["sha256"], "fixed entire unified3056 parent")
    root = Path(repository).resolve(strict=True)
    parent_package = Path(parent_package).resolve(strict=True)
    parent_raw, donor_raw = read(parent, PARENT), read(donor, DONOR)
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.f64-saved-unified3061.source-lock.v1"
         and lock["parent"] == PARENT and lock["donor"] == DONOR and lock["source"] == SOURCE
         and set(lock["files"]) == set(OWN_FILES), "complete exact source lock")
    own = {name: read(HERE / name, lock["files"][name]) for name in OWN_FILES}
    need(identity(own["graft.py"]) == GRAFT and identity(own["inputs-lock.json"]) == INPUTS,
         "complete frozen original graft and dependency lock")
    inputs = json.loads(own["inputs-lock.json"])
    need(inputs["schema"] == "heptatorch.f64-saved-unified.source-inputs.v1",
         "unchanged complete original dependency lock")
    paths = {}
    for name, expected in inputs["files"].items():
        path = root / name
        paths[str(path)] = read(path, expected)
    for name, expected in inputs["parent_package_files"].items():
        path = parent_package / name
        paths[str(path)] = read(path, expected)
    paths[str(root / ORIGINAL)] = read(root / ORIGINAL, ORIGINAL_IDENTITY)
    graft = types.ModuleType("unified3061_complete_original_saved_graft")
    graft.__file__ = str(HERE / "graft.py")
    exec(compile(own["graft.py"], graft.__file__, "exec", dont_inherit=True, optimize=0),
         graft.__dict__)
    source, report = graft.generate(parent_raw, donor_raw, root, parent_package)
    need(identity(source) == SOURCE and report["source"] == SOURCE and report["functions"] == 3061
         and report["status"] == "PASS_COMPLETE_SOURCE_ONLY"
         and report["native_executed"] is False and report["numerical_qualification_transferred"] is False
         and report["all_inputs_unchanged"] is True, "complete newly emitted original graft admission")
    need(read(parent, PARENT) == parent_raw and read(donor, DONOR) == donor_raw,
         "both complete original source programs unchanged")
    need(read(HERE / "source-lock.json") == lock_raw
         and all(read(HERE / name) == raw for name, raw in own.items())
         and all(read(path) == raw for path, raw in paths.items()),
         "all complete locked production inputs unchanged")
    report["complete_composer_wrapper"] = dict(
        schema="heptatorch.f64-saved-unified3061.composer-wrapper.v1",
        original_graft=GRAFT, original_input_lock=INPUTS, source_lock=identity(lock_raw),
        own_files={name: identity(raw) for name, raw in own.items()},
        complete_input_files={name: identity(raw) for name, raw in sorted(paths.items())},
        parent_path=str(Path(parent).resolve()), donor_path=str(Path(donor).resolve()),
        parent_package_path=str(parent_package), repository=str(root),
        all_complete_inputs_unchanged=True, original_graft_bytes_unchanged=True,
        complete_original_report_retained=True, native_execution_claimed=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent", "donor", "repository", "parent-package", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    source, report = compose(args.parent, PARENT["sha256"], args.repository, args.donor, args.parent_package)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + chr(10))
    print(json.dumps({name: report[name] for name in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
