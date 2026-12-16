#!/usr/bin/env python3
"""Cold-build common2699 through the whole frozen image16 driver."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"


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
         '"""Compose common2699 and cold-build every native unit with the fixed image16 linker."""', 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('schema="heptatorch.rankn-logical-not.build.v1"', 'schema="heptatorch.common2699.build.v1"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "unified-retained-leaf-layout2699-v1", "--prefix", "hiaret2699"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_build_driver_derivation=_BUILD_DERIVATION,\n'
         '                  original_build_driver=identity(_BUILD_ORIGINAL),', 1),
        ('composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         'composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        composer.need(identity(_BUILD_ORIGINAL) == report["original_build_driver"],\n'
         '                      "whole original driver unchanged")', 1),
    )
    derived, records = original, []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(derived.count(a) == count and b not in derived, "whole builder specialization site")
        derived = derived.replace(a, b)
        records.append(dict(before=before, after=after, occurrences=count))
    inverse = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "whole builder inverse site")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original, "every frozen original build-driver byte restores")
    proof = dict(schema="heptatorch.common2699.whole-build-driver-derivation.v1",
        original=dict(bytes=len(original), sha256=sha(original)),
        derived=dict(bytes=len(derived), sha256=sha(derived)), edits=records,
        complete_original_inverse=True, parent_only_composer_calls_unchanged=True,
        compiler_linker_partition_stack_abi_process_predicates_unchanged=True,
        all_source_composition_and_tool_checks_before_and_after_preserved=True,
        numerical_runtime_qualification_granted=False)
    return derived, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    derived, proof = derive()
    module = types.ModuleType("common2699_complete_frozen_build_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=ORIGINAL)
    exec(compile(derived, str(ORIGINAL) + ":common2699", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
