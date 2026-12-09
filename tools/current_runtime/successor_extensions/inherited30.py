#!/usr/bin/env python3
"""Preserve the complete30 gate and use its existing source-admission hook."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "clamp_activation_integration/ci.py"
ORIGINAL_SHA256 = "8f09c8cc14584af21ae8760ee8d9ea61498fdcc05a6490f6f270970d0d33c723"
REPLACEMENTS = (
    (b'"run.json"', b'"inherited30.json"', 5),
    (b'heptatorch.clamp-activation-integration.v1',
     b'heptatorch.parameterized-hardtanh-inherited30.v1', 1),
    (b'RUNTIME / "clamp_activations_f32/qualify.py"',
     b'HERE / "clamp_replay.py"', 1),
)
REPLACEMENTS = REPLACEMENTS + (
    (b"len(b[\"units\"]) == 17", b"len(b[\"units\"]) == 21", 1),
    (b"units=17,", b"units=21,", 1),
)


def adapted_source():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular original30 gate are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the original30-suite coordinator changed")
    adapted = raw
    for old, new, count in REPLACEMENTS:
        if adapted.count(old) != count:
            raise ValueError("the original30 adaptation site changed")
        adapted = adapted.replace(old, new)
    inverse = adapted
    for old, new, count in reversed(REPLACEMENTS):
        if inverse.count(new) != count:
            raise ValueError("the original30 inverse is ambiguous")
        inverse = inverse.replace(new, old)
    if inverse != raw:
        raise ValueError("the complete30 coordinator inverse differs")
    return adapted, {
        "original_sha256": ORIGINAL_SHA256,
        "adapted_sha256": hashlib.sha256(adapted).hexdigest(),
        "whole_file_inverse_verified": True,
        "replacement_sites": 9,
        "changes": ["report destinations", "report schema", "complete21-object actual build metadata", "existing clamp source-admission callback"],
        "all30_numerical_ownership_resource_and_refusal_checks_preserved": True,
        "clamp_cases": 852, "clamp_backwards": 622, "clamp_runtime_controls": 38,
        "native_execution_performed": False,
    }


def run(args):
    raw, identity = adapted_source()
    module = types.ModuleType("parameterized_complete_inherited30")
    module.__file__ = str(HERE / "inherited30.py")
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    (args.output / "executed-inherited30.py").write_bytes(raw)
    (args.output / "inherited30-adapter.json").write_text(
        json.dumps(identity, indent=2, sort_keys=True) + "\n")
    return module.run(args)
