#!/usr/bin/env python3
"""Cold-build the complete bounded F64 clone source through the original image16 driver."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/build.py"
ORIGINAL_SHA = "0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"
PARENT = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original = ORIGINAL.read_bytes()
    need(hashlib.sha256(original).hexdigest() == ORIGINAL_SHA,
         "complete fixed original image16 native driver")
    edits = (
        ('"""Compose protocol60026 and cold-build every native unit with the fixed image16 linker."""',
         '"""Compose F64 clone2725 and cold-build every native unit with the fixed image16 linker."""', 1),
        ('parser.add_argument("--expected-parent-sha256", default="021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb")',
         'parser.add_argument("--expected-parent-sha256", default="' + PARENT + '")', 1),
        ('schema="heptatorch.rankn-logical-not.build.v1"',
         'schema="heptatorch.f64-clone-dispatch.build.v1"', 1),
        ('"--name", "rankn-logical-not-v2", "--prefix", "hianot"',
         '"--name", "f64-clone-dispatch2725-v2", "--prefix", "hiaf64clonecfg"', 1),
        ('builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),',
         'builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),\n'
         '                  whole_original_driver_inverse=_BUILD_DERIVATION,\n'
         '                  original_driver=identity(_BUILD_ORIGINAL),', 1),
        ('composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")',
         'composer.need(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")\n'
         '        composer.need(identity(_BUILD_ORIGINAL) == report["original_driver"],\n'
         '                      "whole original native driver unchanged")', 1),
    )
    source = original
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(source.count(a) == count and b not in source, "one complete driver specialization")
        source = source.replace(a, b)
    inverse = source
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "one entire driver inverse")
        inverse = inverse.replace(b, a)
    need(inverse == original and ORIGINAL.read_bytes() == original,
         "every original build-driver byte restored")
    return source, dict(schema="heptatorch.f64-clone-dispatch.build-derivation.v1",
        original=identity(original), effective=identity(source),
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits],
        complete_original_file_inverse=True, all_fresh_object_and_process_predicates_preserved=True,
        all_compiler_linker_source_partition_stack_ABI_checks_preserved=True,
        no_native_identity_or_unit_count_predicted=True,
        native_execution_or_numerical_qualification_claimed=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    source, proof = derive()
    module = types.ModuleType("f64_clone_complete_original_build_driver")
    module.__file__ = str(Path(__file__).resolve())
    module.__dict__.update(_BUILD_DERIVATION=proof, _BUILD_ORIGINAL=ORIGINAL)
    exec(compile(source, str(ORIGINAL) + ":f64-clone2725", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
