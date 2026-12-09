#!/usr/bin/env python3
"""Execute all32 original matrices and216/582/140 through explicit1009 admission."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "parameterized_leaky_relu_integration/ci.py"
ORIGINAL_SHA256 = "1e80f4bf21dc5260821442f1e26e41c4902cac2abdf557f7e42f9884253f50b4"
REPLACEMENTS = (
    ('"run.json"', '"inherited32.json"', 5),
    ("heptatorch.parameterized-leaky-relu-integration.v1",
     "heptatorch.parameterized-threshold-inherited32.v1", 1),
    ("    owner_parent_raw = projection.view_gradient_fix().apply_extension(\n"
     "        projection.component().project(parent.read_bytes()))",
     "    owner_parent_raw = projection.owner_parent(parent.read_bytes())", 1),
    ('["gradient_fixed_source_sha256"]', '["actual1009_owner_parent_sha256"]', 1),
    ('RUNTIME / "half_view_owner_audit/geometry_v2/qualify.py",',
     'HERE / "owner_observer.py",', 1),
)
REPLACEMENTS = REPLACEMENTS + (
    ("len(b[\"units\"]) == 17", "len(b[\"units\"]) == 21", 1),
    ("units=17,", "units=21,", 1),
    ("owner[\"native_objects\"] == 17", "owner[\"native_objects\"] == 21", 1),
)


def adapted_source():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("enabled predicates and the regular original32 coordinator required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the original32 coordinator changed")
    spec = importlib.util.spec_from_file_location("threshold_inherited32_rewrite", HERE / "rewrite.py")
    rewrite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rewrite)
    adapted, identity = rewrite.derive(raw, REPLACEMENTS, {"run", "main"})
    identity.update(original32_matrices_preserved=True,
        original9672_cases_preserved=True, original216_broadcast_cases_preserved=True,
        original582_direct_view_cases_preserved=True, original140_owner_cases_preserved=True,
        numerical_comparisons_or_refusal_expectations_replaced=False,
        owner_metadata_successor_explicit=True, actual_owner_parent_has_functions=1009)
    return adapted, identity


def run(args):
    raw, identity = adapted_source()
    module = types.ModuleType("threshold_complete_inherited32")
    module.__file__ = str(HERE / "inherited32.py")
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    (args.output / "executed-inherited32.py").write_bytes(raw)
    (args.output / "inherited32-adapter.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    return module.run(args)
