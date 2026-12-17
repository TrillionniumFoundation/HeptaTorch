#!/usr/bin/env python3
"""Cold-build the complete common2778 source through the original image16 driver."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "4e4ec3e55e981e5ebe972e44119785cee752f44d0981bcbb5a411a149f721f40"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original = ORIGINAL.read_bytes()
    need(identity(original)["sha256"] == ORIGINAL_SHA, "entire fixed original cold-build driver")
    edits = (
        ('"""Compose protocol60026 and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose common2778 Bool bitwise_not and cold-build every native unit with the fixed image16 linker."""', 1),
        ('    parser.add_argument("--parent", type=Path, required=True)\n',
         '    parser.add_argument("--parent", type=Path, required=True)\n'
         '    parser.add_argument("--parent2769", type=Path, required=True)\n'
         '    parser.add_argument("--parent2764", type=Path, required=True)\n'
         '    parser.add_argument("--parent2699", type=Path, required=True)\n'
         '    parser.add_argument("--parent2712", type=Path, required=True)\n', 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('composer.compose(args.parent, args.expected_parent_sha256)',
         'composer.compose(args.parent, args.expected_parent_sha256, args.parent2769, args.parent2764, args.parent2699, args.parent2712)', 2),
        ('schema="heptatorch.rankn-logical-not.build.v1"',
         'schema="heptatorch.rankn-bool-bitwise-not.build.v1"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "common2778-bool-bitwise-not-v1", "--prefix", "hiacommonboolnot"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_build_driver_derivation=_BUILD_DERIVATION,\n'
         '                  original_build_driver=identity(_BUILD_ORIGINAL),\n'
         '                  original2769_source=identity(args.parent2769),\n'
         '                  original2764_source=identity(args.parent2764), original2699_source=identity(args.parent2699),\n'
         '                  original2712_source=identity(args.parent2712),', 1),
        ('composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         'composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        composer.need(identity(_BUILD_ORIGINAL) == report["original_build_driver"], "whole original driver unchanged")\n'
         '        composer.need(identity(args.parent2769) == report["original2769_source"]\n'
         '                      and identity(args.parent2764) == report["original2764_source"]\n'
         '                      and identity(args.parent2699) == report["original2699_source"]\n'
         '                      and identity(args.parent2712) == report["original2712_source"], "all four entire ancestor sources unchanged")', 1),
    )
    source = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(source.count(a) == count and b not in source, "one complete cold-driver specialization")
        source = source.replace(a, b)
    inverse = source
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "one entire cold-driver inverse site")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original, "every complete original native-build predicate restored")
    return source, dict(original=identity(original), derived=identity(source),
        complete_original_inverse=True, edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        compiler_linker_fresh_object_partition_stack_ABI_and_process_predicates_unchanged=True,
        no_ELF_identity_or_compiler_unit_count_predicted=True, runtime_qualification_granted=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    source, proof = derive()
    module = types.ModuleType("common2778_entire_original_cold_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=ORIGINAL)
    exec(compile(source, str(ORIGINAL) + ":common2778", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
