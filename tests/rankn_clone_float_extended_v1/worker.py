#!/usr/bin/env python3
"""Execute complete frozen reference main bodies under an explicit private prefix."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import marshal
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_reference_support", HERE / "support.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(q.frozen()["families"]), required=True)
    for name in ("prefix", "copied-manifest", "output", "runtime-record"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
           and sys.version_info[:2] == (3, 12), "isolated CPython 3.12 with assertions")
    prefix = args.prefix.resolve(strict=True)
    python, wheel, lockpath = prefix / "bin/python3.12", prefix / "pytorch-reference-wheel.whl", prefix / "strict-oracle.lock"
    q.need(Path(sys.executable).resolve(strict=True) == python and Path(sys.prefix).resolve(strict=True) == prefix,
           "actual private child executable and interpreter prefix")
    q.need("torch" not in sys.modules, "private checks precede actual Torch import")
    fixed = q.frozen()
    relative = fixed["families"][args.family]["directory"] + "/reference.py"
    producer = q.original(relative, "extended_unchanged_reference_main")
    original_codes = {name: value.__code__ for name, value in vars(producer).items()
                      if isinstance(value, types.FunctionType)}
    body_hashes = {name: hashlib.sha256(marshal.dumps(code)).hexdigest() for name, code in original_codes.items()}
    overrides = []
    if args.family == "unary":
        identity = producer.identity_module()
        q.need(identity.LOCK_PATH == str(q.ROOT / "build/strict-oracle.lock"), "exact historical unary lock dependency")
        overrides.append(dict(kind="reference-identity-constant", module="tests/rankn_float_unary_v1/reference_identity.py",
                              name="LOCK_PATH", historical_value=identity.LOCK_PATH, actual_value=str(lockpath)))
        identity.LOCK_PATH = str(lockpath)
        producer.identity_module = lambda: identity
    lock_events = []

    def observed_flock(fd, operation):
        q.need(operation == fcntl.LOCK_EX | fcntl.LOCK_NB, "original exclusive nonblocking lock acquisition")
        descriptor = fd.fileno() if hasattr(fd, "fileno") else fd
        before = os.fstat(descriptor)
        current = lockpath.lstat()
        q.need((before.st_dev, before.st_ino) == (current.st_dev, current.st_ino), "actual original private lock descriptor")
        q.need("torch" not in sys.modules, "actual exclusive lock acquired before Torch import")
        fcntl.flock(fd, operation)
        lock_events.append(dict(path=str(lockpath), device=before.st_dev, inode=before.st_ino,
                                flock="LOCK_EX|LOCK_NB", held_before_torch_import=True))

    producer.fcntl = types.SimpleNamespace(flock=observed_flock, LOCK_EX=fcntl.LOCK_EX, LOCK_NB=fcntl.LOCK_NB)
    overrides.append(dict(kind="observing-dependency-wrapper", module="fcntl", name="flock",
                          actual_original_flock_executed=True, requested_flags_unchanged=True))
    command = [str(q.ROOT / relative), "--output", str(args.output.resolve()), "--wheel", str(wheel), "--lock", str(lockpath)]
    if args.family in ("half_compare", "half_unary"):
        command += ["--copied-manifest", str(args.copied_manifest.resolve(strict=True))]
    if args.family == "half_compare":
        command += ["--prefix", str(prefix)]
    previous = sys.argv
    sys.argv = command
    try:
        producer.main()
    finally:
        sys.argv = previous
    changed = {name for name, code in original_codes.items() if getattr(producer, name).__code__ is not code}
    q.need(changed == ({"identity_module"} if args.family == "unary" else set()),
           "all main/collect_case/numerical/layout/ownership function bodies remain unchanged")
    q.need(len(lock_events) == 1, "one actual original collector lock epoch")
    torch = sys.modules["torch"]
    torch_path = Path(torch.__file__).resolve(strict=True)
    q.need(torch_path == prefix / "lib/python3.12/site-packages/torch/__init__.py"
           and Path(sys.prefix).resolve(strict=True) == prefix, "actual Torch import remains inside verified private prefix")
    q.need(q.frozen() == fixed, "all original and custody producer bytes unchanged")
    record = dict(schema="heptatorch.clone-float-extended.reference-entry.v1", status="PASS_ORIGINAL_REFERENCE_MAIN_PRIVATE_ENTRY",
        family=args.family, pid=os.getpid(), executable=sys.executable, interpreter_prefix=str(Path(sys.prefix).resolve(strict=True)),
        torch_package_path=str(torch_path), original_reference=relative,
        original_reference_sha256=fixed["original_sources"][relative]["sha256"],
        original_main_argv=command, original_function_body_sha256=body_hashes,
        changed_original_functions=sorted(changed), declared_metadata_dependency_overrides=overrides,
        full_original_source_inverse=True, original_main_function_body_unchanged=True,
        original_collect_case_body_unchanged=True, original_numerical_layout_owner_predicates_unchanged=True,
        original_lock_event=lock_events[0], historical_entry_metadata_not_fabricated=True,
        native_executed=False, torch_executed=True, full_pytorch_rewrite_complete=False)
    q.save(args.runtime_record, record)


if __name__ == "__main__":
    main()
