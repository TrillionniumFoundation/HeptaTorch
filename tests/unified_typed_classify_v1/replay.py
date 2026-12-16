#!/usr/bin/env python3
"""Replay all2193 classification predicates and every original raw Owner."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_isfinite_logical_not_v1/replay.py"
ORIGINAL_SHA256 = "5d2a7bbde280708e7022fe5ed04405e82d1cc7cd0bb5f84117e39943480acf34"
ORIGINAL_LOCK_SHA256 = "75d1d1ee5a24fb00be4823ab17e8668c7e9f60e6b42d81ab4aa774f79f7f1634"
SOURCE = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"
ELF = "738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def previous():
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256, "entire original common2671 pure-reader wrapper")
    need(sha(ORIGINAL.with_name("replay-lock.json").read_bytes()) == ORIGINAL_LOCK_SHA256,
         "entire original common pure-reader lock")
    spec = importlib.util.spec_from_file_location("typed2678_original_complete_replay", ORIGINAL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    inherited = previous()
    original, inherited_proof = inherited.derive()
    need(sha(original.encode()) == "3d229225413138b0f5f41121fece311c044a2805f060da6016f9d8ac48661550",
         "entire original common2671 effective pure reader")
    old_lock_raw = ORIGINAL.with_name("replay-lock.json").read_bytes()
    old_lock = json.loads(old_lock_raw)
    lock_raw = (HERE / "replay-lock.json").read_bytes()
    lock = json.loads(lock_raw)
    restored = dict(lock)
    for key in ("classification_calls", "classification_actions", "classification_elements",
                "classification_allocation_failures", "classification_output_first_calls",
                "complete_original_common_lock_sha256", "explicit_native_report_sha256_required"):
        restored.pop(key)
    for key in ("schema", "opcode", "original_frames", "original_owner_observations"):
        restored[key] = old_lock[key]
    need((json.dumps(restored, indent=2, sort_keys=True)+"\n").encode() == old_lock_raw
         and lock["complete_original_common_lock_sha256"] == sha(old_lock_raw),
         "entire original lock restores; no transport or Owner reader removed")
    edits = [
        ('PACKAGE = Path(__file__).resolve().parent', 'PACKAGE = CLASSIFICATION_PACKAGE', 1),
        ("'output', 'donor-parent-source', 'temporary-root'):",
         "'output', 'donor-parent-source', 'temporary-root', 'base-build-report'):", 1),
        ('args = parser.parse_args()\n',
         'parser.add_argument("--native-report-sha256", required=True)\nargs = parser.parse_args()\n', 1),
        ('DONOR_PARENT = args.donor_parent_source.absolute()\n',
         'DONOR_PARENT = args.donor_parent_source.absolute()\nBASE_BUILD = args.base_build_report.absolute()\n', 1),
        ("SOURCE = '86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8'",
         "SOURCE = '" + SOURCE + "'", 1),
        ("ELF = '94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8'",
         "ELF = '" + ELF + "'", 1),
        ("    original = json.loads((NATIVE / 'report.json').read_bytes())",
         "    original_raw = (NATIVE / 'report.json').read_bytes()\n"
         "    need(len(args.native_report_sha256) == 64 and sha(original_raw) == args.native_report_sha256,\n"
         "         'explicit complete actual native report identity')\n"
         "    original = json.loads(original_raw)", 1),
        ("original['status'] == 'PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT'",
         "original['status'] == 'PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY'", 1),
        ("and original['cases'] == original['calls'] == original['success_calls'] == 731",
         "and original['cases'] == 731 and original['calls'] == original['success_calls'] == 2193", 1),
        ("and original['error_calls'] == 0 and original['frames'] == 5091\n         and original['owner_observations'] == 7739",
         "and original['error_calls'] == 0 and original['frames'] > 0\n         and original['owner_observations'] > 0", 1),
    ]
    edits += [
        ("source_paths.update((Path(__file__), OUT / 'plan.json', PACKAGE / 'replay-lock.json', PACKAGE / 'replay-derivation.json', PACKAGE / 'original/replay60025.py', ADAPTER / 'replay.py', ADAPTER / 'replay-lock.json'))",
         "source_paths.update((Path(__file__), OUT / 'plan.json',\n"
         "        ROOT / 'tests/rankn_logical_not_v2/replay-lock.json',\n"
         "        ROOT / 'tests/rankn_logical_not_v2/replay-derivation.json',\n"
         "        ROOT / 'tests/rankn_logical_not_v2/original/replay60025.py',\n"
         "        ROOT / 'tests/unified_isfinite_logical_not_v1/replay.py',\n"
         "        ROOT / 'tests/unified_isfinite_logical_not_v1/replay-lock.json',\n"
         "        ADAPTER / 'replay.py', ADAPTER / 'replay-lock.json', ADAPTER / 'execution-lock.json'))", 1),
        ("binding_metadata = json.loads((PACKAGE / 'producer-derivations.json').read_bytes())['binding']",
         "binding_metadata = json.loads((PACKAGE / 'native-derivations-v1.json').read_bytes())['modules']['binding']", 1),
        ("sha(binding_raw) == binding_metadata['wrapper_sha256']",
         "sha(binding_raw) == binding_metadata['source_sha256']", 1),
        ("captured_inputs['sources']['tests/rankn_logical_not_v2/binding.py']",
         "captured_inputs['sources']['tests/rankn_typed_classify_v1/binding.py']", 1),
        ("and binding_metadata['complete_original_inverse'] is True",
         "and binding_metadata['derivation']['complete_original_inverse'] is True", 1),
        ("captured_inputs['sources']['tests/unified_isfinite_logical_not_v1/binding.py']",
         "captured_inputs['sources']['tests/unified_typed_classify_v1/binding.py']", 1),
        ("binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT)",
         "binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT, BASE_BUILD)", 2),
        ("bound['functions'] == 2671 and bound['objects'] == 51",
         "bound['functions'] == 2678 and bound['objects'] == 51", 1),
        ("control_tree = ast.parse(control.source)", "control_tree = ast.parse(control.scope['source'])", 1),
        ("body = ''.join(control.source.splitlines(keepends=True)[definition.lineno - 1:definition.end_lineno])",
         "body = ''.join(control.scope['source'].splitlines(keepends=True)[definition.lineno - 1:definition.end_lineno])", 1),
        ("namespace = dict(control.scope, RETAINED_RESOURCE_ENTRY=active, json=json)",
         "namespace = dict(control.resources.__globals__, RETAINED_RESOURCE_ENTRY=active, json=json)", 1),
        ("original['allocation_refusals'] == 7", "original['allocation_refusals'] == 21", 1),
        ("original['smaller_recovery_calls'] == 7", "original['smaller_recovery_calls'] == 21", 1),
        ("all seven actual allocation failures and all seven original smaller-request recoveries",
         "all twenty-one actual allocation failures and all twenty-one original smaller-request recoveries", 1),
        ("frames == original['frames'] == 5091 and owners == original['owner_observations'] == 7739",
         "frames == original['frames'] and owners == original['owner_observations']", 1),
        ("owner_bytes == cas_report['cumulative_raw_bytes'] == 5409746736",
         "cas_report['cumulative_raw_bytes'] == owner_bytes", 1),
        ("len(cas.used_owners) == cas_report['unique_owners'] == 3208",
         "cas_report['unique_owners'] == len(cas.used_owners)", 1),
        ("len(cas.used_blocks) == cas_report['unique_blocks'] == 3862",
         "cas_report['unique_blocks'] == len(cas.used_blocks)", 1),
        ("original['compared_elements'] == 156332", "original['compared_elements'] == 468996", 1),
        ("original['output_first_unary_calls'] == 3", "original['output_first_unary_calls'] == 9", 1),
        ("schema='heptatorch.common2671.logical-not731.complete-independent-pure-review.v1'",
         "schema='heptatorch.common2678.classification2193.complete-independent-pure-review.v1'", 1),
        ("status='PASS_ALL731_COMPLETE_ORIGINAL_PREDICATES_AND_EVERY_RAW_OWNER'",
         "status='PASS_ALL2193_COMPLETE_ORIGINAL_PREDICATES_AND_EVERY_RAW_OWNER'", 1),
        ("cases=731, compared_elements=156332", "cases=731, calls=2193, compared_elements=468996", 1),
        ("inline_gradient_leaves=36, output_first_unary_calls=3, controls=controls",
         "inline_gradient_leaves=36, output_first_unary_calls=9, controls=controls", 1),
        ("actual_allocation_failures=7, smaller_request_recoveries=7",
         "actual_allocation_failures=21, smaller_request_recoveries=21", 1),
    ]
    source = original
    for before, after, count in edits:
        need(source.count(before) == count and after not in source, "one exact complete typed pure-reader substitution")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "one exact complete typed pure-reader inverse site")
        inverse = inverse.replace(after, before)
    need(inverse == original, "every byte of the complete previous common pure reader restores")
    import ast
    def body(text, name, parent=None):
        tree = ast.parse(text)
        nodes = tree.body if parent is None else next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == parent).body
        node = next(n for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
        return "".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    for name in ("identity", "census", "guard", "audit", "load"):
        need(body(original, name) == body(source, name), "whole original physical/transport predicate: " + name)
    for name in ("Session", "Retained", "no_session"):
        need(body(original, name, "main") == body(source, name, "main"), "whole original complete raw replay class: " + name)
    execution = json.loads((HERE / "execution-lock.json").read_bytes())
    need(execution["status"] == "OBSERVED_COMPLETE_COLD_BUILD" and execution["source_sha256"] == SOURCE
         and execution["native_sha256"] == ELF and execution["units"] == 51 and execution["portable_inputs"] == 59,
         "actual observed complete common2678 build")
    proof = dict(schema="heptatorch.common2678.classification-complete-pure-derivation.v1",
        original_wrapper_sha256=ORIGINAL_SHA256, original_effective_sha256=sha(original.encode()),
        derived_effective_sha256=sha(source.encode()), complete_original_reader_inverse=True,
        complete_original_common_lock_inverse=True, whole_original_raw_replay_classes_unchanged=True,
        all_frozen_classification_numerical_Owner_graph_control_resource_functions_reexecuted=True,
        original_session_hash_CRC_EOF_and_entire_case_equality_predicates_unchanged=True,
        population=731, actual_reference_calls=2193, compared_elements=468996,
        actual_allocation_failures=21, smaller_request_recoveries=21,
        aggregate_counts_from_explicit_full_native_report_and_independent_complete_consumption=True,
        old_single_operation_aggregate_numbers_not_reused=True,
        output_limit_bytes=50*(1<<20), address_space_limit_bytes=768*(1<<20),
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits], inherited=inherited_proof)
    return source, proof


def main():
    source, proof = derive()
    inherited = previous()
    scope = dict(__name__="__main__", __file__=str(ROOT / "tests/rankn_logical_not_v2/replay.py"),
        ADAPTER=HERE, CLASSIFICATION_PACKAGE=ROOT / "tests/rankn_typed_classify_v1",
        WORKSPACE=inherited.workspace, COMMON_REPLAY_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete2193-pure.py"), "exec"), scope)


if __name__ == "__main__":
    main()
