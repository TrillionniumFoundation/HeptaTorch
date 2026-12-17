#!/usr/bin/env python3
"""Cold-build the Bool/I64 bitwise successor through the entire image16 driver."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "complete frozen native build driver")
    edits = (
        ('"""Compose protocol60026 and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose Bool/I64 bitwise158 and cold-build every native unit with the fixed image16 linker."""', 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('schema="heptatorch.rankn-logical-not.build.v1"', 'schema="heptatorch.rankn-bool-bitwise.build.v1"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "rankn-bool-bitwise2704-v1", "--prefix", "hiaboolbits"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_build_driver_derivation=_BUILD_DERIVATION,\n'
         '                  original_build_driver=identity(_BUILD_ORIGINAL),', 1),
        ('composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         'composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        composer.need(identity(_BUILD_ORIGINAL) == report["original_build_driver"],\n'
         '                      "whole original driver unchanged")', 1),
    )
    value = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(value.count(a) == count and b not in value, "whole builder forward site")
        value = value.replace(a, b)
    inverse = value
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "whole builder inverse site")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original, "all original native build predicates restore")
    return value, dict(original=dict(bytes=len(original), sha256=sha(original)),
        derived=dict(bytes=len(value), sha256=sha(value)), complete_original_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        compiler_linker_partition_stack_abi_process_predicates_unchanged=True,
        numerical_runtime_qualification_granted=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    value, proof = derive()
    module = types.ModuleType("bool_bitwise_entire_frozen_build_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=ORIGINAL)
    exec(compile(value, str(ORIGINAL) + ":bool-bitwise", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
