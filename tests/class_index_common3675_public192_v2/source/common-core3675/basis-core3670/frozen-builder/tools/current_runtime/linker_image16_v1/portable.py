#!/usr/bin/env python3
"""Use the independently pinned image16 linker with the complete original portable build gate."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tools/current_runtime/linker_input32_v1/portable.py"
ORIGINAL_SHA = "1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e"
LOCK = HERE / "native-lock.json"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive():
    original, lock_raw = ORIGINAL.read_bytes(), LOCK.read_bytes()
    lock = json.loads(lock_raw)
    need(sha(original) == ORIGINAL_SHA and lock["image_bytes"] == 16 << 20,
         "complete original builder and explicit image16 lock")
    linker = lock["native"]["sha256"]
    need(linker == "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
         "separate reproduced image16 linker identity")
    edits = (
        ('LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"',
         'LINKER = "' + linker + '"'),
        ('"objects": 64, "link_bytes": 33554432, "stack_path_bytes": 8384512,',
         '"objects": 64, "link_bytes": 33554432, "image_bytes": 16777216, "stack_path_bytes": 8384512,'),
        ('len(image) <= LIMITS["link_bytes"]', 'len(image) <= LIMITS["image_bytes"]'),
        ('        bind(Path(__file__).resolve())\n',
         '        bind(Path(__file__).resolve())\n'
         '        bind(_IMAGE16_WRAPPER, _IMAGE16_WRAPPER_SHA)\n'
         '        bind(_IMAGE16_LOCK, _IMAGE16_LOCK_SHA)\n'),
        ('              "units": [], "processes": []}\n',
         '              "units": [], "processes": []}\n'
         '    report["linker_image16_derivation"] = _IMAGE16_DERIVATION\n'),
    )
    derived = original
    for before, after in edits:
        need(derived.count(before.encode()) == 1, "exact original portable build context")
        derived = derived.replace(before.encode(), after.encode(), 1)
    inverse = derived
    for before, after in reversed(edits):
        need(inverse.count(after.encode()) == 1, "exact inverse portable build context")
        inverse = inverse.replace(after.encode(), before.encode(), 1)
    need(inverse == original and ORIGINAL.read_bytes() == original and LOCK.read_bytes() == lock_raw,
         "complete original portable build source inverse")
    proof = dict(schema="heptatorch.linker-image16.portable-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived), complete_original_source_inverse=True,
        selected_linker_sha256=linker, selected_image_bytes=16 << 20,
        unchanged_input_bytes=32 << 20, unchanged_stack_bytes=8 << 20,
        all_original_compiler_object_module_stack_abi_and_process_predicates_preserved=True,
        new_image_size_check_tightens_old_outer_input_size_check=True)
    return derived, proof, lock_raw


def module():
    derived, proof, lock_raw = derive()
    result = types.ModuleType("image16_whole_original_portable_builder")
    result.__file__ = str(ORIGINAL)
    result.__dict__.update(_IMAGE16_WRAPPER=Path(__file__).resolve(),
        _IMAGE16_WRAPPER_SHA=sha(Path(__file__).read_bytes()), _IMAGE16_LOCK=LOCK,
        _IMAGE16_LOCK_SHA=sha(lock_raw), _IMAGE16_DERIVATION=proof)
    exec(compile(derived, str(ORIGINAL) + ":explicit-image16-linker", "exec",
                 dont_inherit=True, optimize=0), result.__dict__)
    return result, derived, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    implementation, _, _ = module()
    return implementation.main()


if __name__ == "__main__":
    raise SystemExit(main())
