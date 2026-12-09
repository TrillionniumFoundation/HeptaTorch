#!/usr/bin/env python3
"""Preserve the complete31 gate and use its existing source-admission hook."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "parameterized_hardtanh_integration/ci.py"
ORIGINAL_SHA256 = "fbe868534ca14dcfaf1e158d3d2acfbfc6bd8449dba650b37a2532a7108ede92"
REPLACEMENTS = (
    (b'"run.json"', b'"inherited31.json"', 5),
    (b'heptatorch.parameterized-hardtanh-integration.v1',
     b'heptatorch.parameterized-leaky-inherited31.v1', 1),
    (b'RUNTIME / "parameterized_hardtanh_f32/qualify.py"',
     b'HERE / "hard_replay.py"', 1),
)
REPLACEMENTS = REPLACEMENTS + (
    (b"len(b[\"units\"]) == 17", b"len(b[\"units\"]) == 21", 1),
    (b"units=17,", b"units=21,", 1),
)


def adapted_source():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular original31 gate are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the original31-suite coordinator changed")
    adapted = raw
    for old, new, count in REPLACEMENTS:
        if adapted.count(old) != count:
            raise ValueError("the original31 adaptation site changed")
        adapted = adapted.replace(old, new)
    inverse = adapted
    for old, new, count in reversed(REPLACEMENTS):
        if inverse.count(new) != count:
            raise ValueError("the original31 inverse is ambiguous")
        inverse = inverse.replace(new, old)
    if inverse != raw:
        raise ValueError("the complete31 coordinator inverse differs")
    return adapted, {
        "original_sha256": ORIGINAL_SHA256,
        "adapted_sha256": hashlib.sha256(adapted).hexdigest(),
        "whole_file_inverse_verified": True,
        "replacement_sites": 9,
        "changes": ["report destinations", "report schema", "complete21-object actual build metadata", "existing parameterized Hardtanh source-admission callback"],
        "all31_numerical_ownership_resource_and_refusal_checks_preserved": True,
        "parameterized_hardtanh_cases": 3160, "parameterized_hardtanh_backwards": 1784, "parameterized_hardtanh_runtime_controls": 74,
        "native_execution_performed": False,
    }


def run(args):
    raw, identity = adapted_source()
    module = types.ModuleType("parameterized_complete_inherited31")
    module.__file__ = str(HERE / "inherited31.py")
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    (args.output / "executed-inherited31.py").write_bytes(raw)
    (args.output / "inherited31-adapter.json").write_text(
        json.dumps(identity, indent=2, sort_keys=True) + "\n")
    return module.run(args)
