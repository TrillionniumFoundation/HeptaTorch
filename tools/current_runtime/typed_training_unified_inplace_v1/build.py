#!/usr/bin/env python3
"""Cold-build the exact typed-training unified in-place and matmul successor with the fixed image16 driver."""
import argparse
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = "tools/current_runtime/rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive(repository):
    path = Path(repository).resolve(strict=True) / ORIGINAL
    original = path.read_bytes()
    need(identity(original)["sha256"] == ORIGINAL_SHA,
         "complete fixed original image16 native driver")
    edits = (
        ('"""Compose protocol60026 and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose typed-training unified in-place and matmul and cold-build every native unit with the fixed image16 linker."""', 1),
        ('ROOT = HERE.parents[2]', 'ROOT = _BUILD_REPOSITORY', 1),
        ('CURRENT = HERE.parent', 'CURRENT = ROOT / "tools/current_runtime"', 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('composer.compose(args.parent, args.expected_parent_sha256)',
         'composer.compose(args.parent, args.expected_parent_sha256, ROOT, _BUILD_BASE, _BUILD_CANONICAL)', 2),
        ('composer.need(', '_BUILD_NEED(', original.count(b'composer.need(')),
        ('schema="heptatorch.rankn-logical-not.build.v1"',
         'schema="heptatorch.typed-training-unified-inplace.build.v1"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "typed-training-unified-inplace3056-v1", "--prefix", "hiaunified3056"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_original_driver_inverse=_BUILD_DERIVATION,\n'
         '                  original_driver=identity(_BUILD_ORIGINAL),', 1),
        ('_BUILD_NEED(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         '_BUILD_NEED(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        _BUILD_NEED(identity(_BUILD_ORIGINAL) == report["original_driver"],\n'
         '                    "whole original native driver unchanged")', 1),
    )
    source = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(count > 0 and source.count(a) == count and b not in source,
             "one complete driver specialization")
        source = source.replace(a, b)
    inverse = source
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "one entire driver inverse")
        inverse = inverse.replace(b, a)
    need(inverse == original and path.read_bytes() == original,
         "every original build-driver byte restored")
    return source, dict(schema="heptatorch.typed-training-unified-inplace.build-derivation.v1",
        original=identity(original), effective=identity(source),
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits],
        complete_original_file_inverse=True,
        all_fresh_object_and_process_predicates_preserved=True,
        all_compiler_linker_source_partition_stack_ABI_checks_preserved=True,
        no_native_identity_or_unit_count_predicted=True,
        native_execution_or_numerical_qualification_claimed=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument("--repository", type=Path, default=HERE.parents[2])
    p.add_argument("--base", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    args, remaining = p.parse_known_args()
    root = args.repository.resolve(strict=True)
    source, proof = derive(root)
    module = types.ModuleType("typed_training_unified_inplace_complete_original_build_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=root / ORIGINAL,
                           _BUILD_REPOSITORY=root, _BUILD_NEED=need,
                           _BUILD_BASE=args.base, _BUILD_CANONICAL=args.canonical)
    exec(compile(source, str(root / ORIGINAL) + ":typed-training-unified-inplace3056",
                 "exec", dont_inherit=True, optimize=0), module.__dict__)
    sys.argv = [sys.argv[0], *remaining]
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())

