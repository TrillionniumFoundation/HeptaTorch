"""Complete common2757-to800 textual inverse for the original Generator gate.

This records every changed and added HIA function, including their complete
headers and order. It does not claim universal Tensor equivalence. The original
131 numerical, protocol, resource, Owner and bounded Tensor-domain predicates
remain mandatory on the actual current ELF.
"""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
BASELINE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HELPER = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
ORIGINAL_DELTA = "7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"
DELTA = "783780cd5b0c93337355c4613919fa445de4655878cf226752b92bc91003cbf0"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def restore_canonical(repository, source, bind):
    repository = Path(repository).resolve(strict=True)
    bind(Path(__file__).resolve())
    delta_raw = bind(HERE / "source-delta.json", DELTA)
    delta = json.loads(delta_raw)
    helper_path = repository / "tests/common2019_sum_f32_v1/source_binding.py"
    helper_raw = bind(helper_path, HELPER)
    helper = types.ModuleType("generator2757_frozen_whole_function_parser")
    helper.__file__ = str(helper_path)
    exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    baseline = bind(repository / "tools/current_runtime/source/runtime.hepta", BASELINE)
    old_delta = json.loads(bind(repository / "tests/common2019_sum_f32_v1/source-delta.json", ORIGINAL_DELTA))
    need(sha(source) == SOURCE == delta["current_source_sha256"]
         and delta["schema"] == "heptatorch.common2757.generator131.complete-source-delta.v1"
         and delta["baseline_source_sha256"] == BASELINE
         and delta["current_functions"] == 2757 and delta["baseline_functions"] == 800
         and delta["removed"] == [] and delta["unchanged_count"] == 710,
         "exact complete current2757 and original800 textual relation")
    header, current = helper.functions(source, 2757)
    old_header, original = helper.functions(baseline, 800)
    modified, added = delta["modified"], delta["added"]
    need(len(modified) == 90 and len(added) == 1957 and original.keys() <= current.keys()
         and set(current) - set(original) == set(added)
         and {name for name in original if current[name] != original[name]} == set(modified),
         "all and only ninety changed,1957 added and710 unchanged complete bodies")
    for name, pin in modified.items():
        need(sha(original[name]) == pin["before_sha256"] and sha(current[name]) == pin["after_sha256"],
             "both complete declared modified bodies: " + name)
    for name, pin in added.items():
        need(sha(current[name]) == pin, "complete declared added body: " + name)
    need(header.hex() == delta["current_header_hex"] and old_header.hex() == delta["baseline_header_hex"]
         and sha(helper.encoded(list(current))) == delta["current_order_sha256"]
         and sha(helper.encoded(list(original))) == delta["baseline_order_sha256"],
         "complete source headers and every function's order")
    restored = old_header + b"".join(original[name] if name in modified else current[name] for name in original)
    forward = header + b"".join(current[name] if name in modified or name in added else original[name]
                                for name in current)
    need(restored == baseline and sha(restored) == BASELINE and forward == source,
         "whole current-to800 inverse and entire forward roundtrip")
    core = delta["unchanged_numerical_core"]
    need(core == old_delta["unchanged_numerical_core"] and len(core) == 68
         and all(current[name] == original[name] and sha(current[name]) == pin for name, pin in core.items()),
         "all sixty-eight entire original numerical bodies remain unchanged")
    need(bind(helper_path, HELPER) == helper_raw and bind(HERE / "source-delta.json", DELTA) == delta_raw,
         "whole original parser and explicit current source relation remain unchanged")
    proof = dict(schema="heptatorch.common2757.generator131.complete-source-inverse.v1",
        source_sha256=SOURCE, restored_source_sha256=BASELINE, source_delta_sha256=DELTA,
        current_functions=2757, historical_functions=800, unchanged_functions=710,
        modified_functions=modified, added_functions=added, removed_functions=[],
        whole_inverse_exact=True, whole_forward_roundtrip_exact=True,
        historical_source_is_explicit_inverse_input=True, historical_body_presented_as_executable=False,
        unchanged_original_numerical_core=core,
        source_relation_is_textual_not_universal_behavior_equivalence=True,
        original_generator_module_resolved_dependency_closure_still_required=True,
        original_tensor_dispatch_opcodes=[38, 39], required_observed_rank_domain=[0, 4],
        required_observed_dtype_domain=[0, 1, 2, 3], required_observed_graph_operations=[0, 3, 44],
        required_observed_public_counts=[0, 1], required_maximum_Tensor_and_Saved_byte_offset=1073741824,
        all_original_numerical_Owner_resource_and_refusal_assertions_still_required=True,
        complete_original_Tensor_domain_scanner_unchanged=True,
        complete_original_correct_Saved_field_scanner_still_required=True,
        native_executed=False, runtime_qualification_transferred=False)
    return restored, proof
