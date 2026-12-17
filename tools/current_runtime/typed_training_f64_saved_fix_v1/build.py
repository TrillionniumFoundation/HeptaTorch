#!/usr/bin/env python3
"""Cold-build unified3061 through the complete pinned unified3056 image16 driver."""
import argparse
import hashlib
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = "tools/current_runtime/rankn_logical_not_v2/build.py"
ORIGINAL_IDENTITY = dict(bytes=6543, sha256="0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213")
PARENT_DRIVER = dict(bytes=5200, sha256="e687adfe6bdeec417da3f43c6a38a7e46e0b989f200cb7f74736d51ce0bfca7f")
PARENT = "7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete driver source")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete driver source")
    need(expected is None or identity(raw) == expected, "exact complete driver identity")
    return raw


def derive(repository, parent_package):
    root = Path(repository).resolve(strict=True)
    parent_path = Path(parent_package).resolve(strict=True) / "build.py"
    parent_raw = read(parent_path, PARENT_DRIVER)
    original_path = root / ORIGINAL
    original_raw = read(original_path, ORIGINAL_IDENTITY)
    parent = types.ModuleType("unified3061_complete_fixed_parent_build_driver")
    parent.__file__ = str(parent_path)
    exec(compile(parent_raw, str(parent_path), "exec", dont_inherit=True, optimize=0),
         parent.__dict__)
    parent_source, parent_proof = parent.derive(root)
    need(parent_proof["complete_original_file_inverse"] is True
         and parent_proof["original"] == ORIGINAL_IDENTITY
         and parent_proof["effective"] == identity(parent_source),
         "complete actual unified3056 driver derivation")
    edits = (
        ('"""Compose typed-training unified in-place and matmul and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose unified3061 Saved accumulation correction and cold-build every native unit with the fixed image16 linker."""', 1),
        ('parser.add_argument("--expected-parent-sha256", default="48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('composer.compose(args.parent, args.expected_parent_sha256, ROOT, _BUILD_BASE, _BUILD_CANONICAL)',
         'composer.compose(args.parent, args.expected_parent_sha256, ROOT, _BUILD_DONOR, _BUILD_PARENT_PACKAGE)', 2),
        ('schema="heptatorch.typed-training-unified-inplace.build.v1"',
         'schema="heptatorch.f64-saved-unified3061.build.v1"', 1),
        ('"--name", "typed-training-unified-inplace3056-v1", "--prefix", "hiaunified3056"',
         '"--name", "f64-saved-unified3061-v1", "--prefix", "hiaunified3061"', 1),
        ('                  original_driver=identity(_BUILD_ORIGINAL),',
         '                  original_driver=identity(_BUILD_ORIGINAL),\n'
         '                  parent_build_driver=identity(_BUILD_PARENT_DRIVER),', 1),
        ('                    "whole original native driver unchanged")',
         '                    "whole original native driver unchanged")\n'
         '        _BUILD_NEED(identity(_BUILD_PARENT_DRIVER) == report["parent_build_driver"],\n'
         '                    "whole original unified3056 driver unchanged")', 1),
    )
    source = parent_source
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(count > 0 and source.count(a) == count and b not in source,
             "exact complete unified3056 driver specialization")
        source = source.replace(a, b)
    inverse = source
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "exact entire unified3056 driver inverse")
        inverse = inverse.replace(b, a)
    need(inverse == parent_source, "every effective unified3056 driver byte restored")
    original_inverse = inverse
    for edit in reversed(parent_proof["edits"]):
        a, b = edit["before"].encode(), edit["after"].encode()
        need(original_inverse.count(b) == edit["occurrences"],
             "exact entire original image16 driver inverse")
        original_inverse = original_inverse.replace(b, a)
    need(original_inverse == original_raw, "every original image16 driver byte restored")
    need(read(parent_path, PARENT_DRIVER) == parent_raw
         and read(original_path, ORIGINAL_IDENTITY) == original_raw,
         "both complete physical original build drivers unchanged")
    proof = dict(
        schema="heptatorch.f64-saved-unified3061.build-derivation.v1",
        original=ORIGINAL_IDENTITY, parent_driver=PARENT_DRIVER,
        parent_effective=identity(parent_source), effective=identity(source),
        complete_unified3056_derivation=parent_proof,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        complete_parent_effective_file_inverse=True,
        complete_original_file_inverse=True,
        all_fresh_object_and_process_predicates_preserved=True,
        all_compiler_linker_source_partition_stack_ABI_checks_preserved=True,
        no_native_identity_or_unit_count_predicted=True,
        native_execution_or_numerical_qualification_claimed=False)
    return source, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=HERE.parents[2])
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--parent-package", type=Path, required=True)
    args, remaining = parser.parse_known_args()
    root = args.repository.resolve(strict=True)
    parent_package = args.parent_package.resolve(strict=True)
    source, proof = derive(root, parent_package)
    module = types.ModuleType("unified3061_complete_original_build_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(
        _BUILD_DERIVATION=proof, _BUILD_ORIGINAL=root / ORIGINAL,
        _BUILD_REPOSITORY=root, _BUILD_NEED=need,
        _BUILD_DONOR=args.donor, _BUILD_PARENT_PACKAGE=parent_package,
        _BUILD_PARENT_DRIVER=parent_package / "build.py")
    exec(compile(source, str(root / ORIGINAL) + ":unified3056:unified3061",
                 "exec", dont_inherit=True, optimize=0), module.__dict__)
    sys.argv = [sys.argv[0], *remaining]
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
