"""Entire2831-to800 source inverse for the opt-in original35 image16 admission.

This adapter preserves the already published complete textual inverse and all
68 unchanged numerical bodies. It grants no constructor, FE, reference or
numerical qualification; every original35 source and runtime gate still runs.
"""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = "tests/common2831_generator131_v1/source_contract.py"
ORIGINAL_SHA = "19f923837a6c17fb2d9c2a9e377ac7174c9eafaf7c31f70cde92ba4f3eb18622"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"


def verify(source, bind):
    if not (__debug__ and not sys.flags.optimize and callable(bind)):
        raise ValueError("assertion-enabled complete original source inverse and physical input binder")
    bind(Path(__file__).resolve())
    path = ROOT / ORIGINAL
    raw = bind(path, ORIGINAL_SHA)
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire published2831 source inverse implementation")
    module = types.ModuleType("original35_image16_complete_published2831_source_inverse")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    canonical, original = module.restore_canonical(ROOT, source, bind)
    if not (hashlib.sha256(source).hexdigest() == SOURCE
            and hashlib.sha256(canonical).hexdigest() == CANONICAL
            and original["current_functions"] == 2831
            and original["historical_functions"] == 800
            and original["unchanged_functions"] == 710
            and len(original["modified_functions"]) == 90
            and len(original["added_functions"]) == 2031
            and original["removed_functions"] == []
            and original["whole_inverse_exact"] is True
            and original["whole_forward_roundtrip_exact"] is True
            and len(original["unchanged_original_numerical_core"]) == 68
            and original["runtime_qualification_transferred"] is False):
        raise ValueError("whole2831/800 body/header/order inverse and complete68 unchanged numerical bodies")
    proof = dict(schema="heptatorch.original35.image16.complete2831-source-inverse.v1",
        source_sha256=SOURCE, functions=2831, canonical_source_sha256=CANONICAL,
        canonical_functions=800, original_implementation_sha256=ORIGINAL_SHA,
        complete_original_source_inverse=original,
        whole_actual_to_original800_source_chain_verified=True,
        whole_round_trip_exact=True, whole_source_inverse_exact=True,
        all_definitions_and_order_accounted_for=True, source_lineage_only=True,
        constructor_and_FE_domain_admission_still_required=True,
        original35_source_and_numerical_predicates_still_required=True,
        native_execution_performed=False, numerical_qualification_transferred=False)
    if bind(path, ORIGINAL_SHA) != raw:
        raise ValueError("whole original inverse implementation unchanged")
    return canonical, proof
