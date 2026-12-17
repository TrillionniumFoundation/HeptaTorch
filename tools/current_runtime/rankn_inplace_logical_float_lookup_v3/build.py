#!/usr/bin/env python3
"""Cold-build graph-preserving floating forward mutation with the exact image16 driver."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c"
ANCESTORS = ("parent2788", "parent2784", "parent2778", "parent2777", "parent2769", "parent2764", "parent2699", "parent2712")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original = ORIGINAL.read_bytes()
    need(identity(original)["sha256"] == ORIGINAL_SHA, "entire exact original cold-build driver")
    arguments = "".join('    parser.add_argument("--' + name + '", type=Path, required=True)\n' for name in ANCESTORS)
    call = "composer.compose(args.parent, args.expected_parent_sha256, " + ", ".join("args." + name for name in ANCESTORS) + ")"
    report = "".join('\n                  original_' + name + '=identity(args.' + name + '),' for name in ANCESTORS)
    checks = "".join('\n        composer.need(identity(args.' + name + ') == report["original_' + name + '"], "entire fixed ancestor ' + name + ' unchanged")' for name in ANCESTORS)
    edits = (
        ('"""Compose protocol60026 and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose floating protocol60028 and cold-build every native unit with the fixed image16 linker."""', 1),
        ('    parser.add_argument("--parent", type=Path, required=True)\n',
         '    parser.add_argument("--parent", type=Path, required=True)\n' + arguments, 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('composer.compose(args.parent, args.expected_parent_sha256)', call, 2),
        ('schema="heptatorch.rankn-logical-not.build.v1"', 'schema="heptatorch.rankn-inplace-logical-float-lookup.build.v3"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "rankn-inplace-logical-float-lookup-v3", "--prefix", "hiafloatlookup"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_build_driver_derivation=_BUILD_DERIVATION,\n'
         '                  original_build_driver=identity(_BUILD_ORIGINAL),' + report, 1),
        ('composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         'composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        composer.need(identity(_BUILD_ORIGINAL) == report["original_build_driver"], "entire original driver unchanged")' + checks, 1),
    )
    source = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(source.count(a) == count and b not in source, "complete explicit cold-build specialization")
        source = source.replace(a, b)
    inverse = source
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "complete cold-build inverse site")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original, "whole original native-build driver restored")
    compile(source, str(ORIGINAL) + ":inplace-logical-float", "exec", dont_inherit=True, optimize=0)
    return source, dict(original=identity(original), derived=identity(source),
        complete_original_inverse=True, edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        compiler_linker_fresh_object_partition_stack_ABI_and_process_predicates_unchanged=True,
        no_ELF_identity_or_compiler_unit_count_predicted=True, runtime_qualification_granted=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with all assertions enabled")
    source, proof = derive()
    value = types.ModuleType("inplace_logical_float_lookup_entire_original_cold_driver")
    value.__file__ = str(Path(__file__).resolve())
    value.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=ORIGINAL)
    exec(compile(source, str(ORIGINAL) + ":inplace-logical-float", "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value.main()


if __name__ == "__main__":
    raise SystemExit(main())
