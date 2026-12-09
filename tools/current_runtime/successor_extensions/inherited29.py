#!/usr/bin/env python3
"""Execute the complete pinned29-suite gate with distinct report destinations."""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "native_extension_integration/ci.py"
ORIGINAL_SHA256 = "c9ff31f48d4445c556ef2ec175b50aec95da1ce577f2fa0db0e40e0ac6bbfa4a"
REPLACEMENTS = (
    (b'"run.json"', b'"inherited29.json"', 7),
    (b'heptatorch.native-extension-integration.v1',
     b'heptatorch.clamp-activation-inherited29.v1', 1),
)
REPLACEMENTS = REPLACEMENTS + (
    (b"len(row[\"units\"]) == 17", b"len(row[\"units\"]) == 21", 1),
    (b"functions=project.FUNCTIONS, units=17", b"functions=project.FUNCTIONS, units=21", 1),
    (b"all seventeen objects are required", b"all twenty-one objects are required", 1),
)


def adapted_source():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular original gate are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the original29-suite gate changed")
    adapted = raw
    for old, new, count in REPLACEMENTS:
        if adapted.count(old) != count:
            raise ValueError("the original29 report adaptation site changed")
        adapted = adapted.replace(old, new)
    inverse = adapted
    for old, new, count in reversed(REPLACEMENTS):
        if inverse.count(new) != count:
            raise ValueError("the original29 report inverse is ambiguous")
        inverse = inverse.replace(new, old)
    if inverse != raw:
        raise ValueError("the complete29-suite gate inverse differs")
    return adapted, {"original_sha256": ORIGINAL_SHA256,
                     "adapted_sha256": hashlib.sha256(adapted).hexdigest(),
                     "whole_file_inverse_verified": True,
                     "only_report_destinations_and_schema_changed": False,
                     "explicit_actual1009_21_object_metadata_adaptation": True,
                     "all29_numerical_ownership_resource_and_refusal_checks_preserved": True}


def run(args):
    raw, identity = adapted_source()
    module = types.ModuleType("clamp_complete_inherited29")
    module.__file__ = str(HERE / "inherited29.py")
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    (args.output / "executed-inherited29.py").write_bytes(raw)
    import json
    (args.output / "inherited29-adapter.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    return module.run(args)
