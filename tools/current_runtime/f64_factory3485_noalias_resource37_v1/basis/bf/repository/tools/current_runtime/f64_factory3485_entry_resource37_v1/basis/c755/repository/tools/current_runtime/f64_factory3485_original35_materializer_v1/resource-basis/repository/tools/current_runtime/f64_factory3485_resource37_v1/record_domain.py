"""Exact record proof plus the actual additional typed-constructor layer."""
import importlib.util
from pathlib import Path
import re
import struct
import sys

_spec = importlib.util.spec_from_file_location("_resource37_record_common",
    Path(__file__).resolve().with_name("common.py"))
c = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = c
_spec.loader.exec_module(c)
SOURCE, CANONICAL = c.SOURCE, c.CANONICAL
OBLIGATIONS = "4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb"
OWNER_PINS = {
    "r4": "e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501",
    "r3": "4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f",
}
U64_MAX = (1 << 64) - 1
need, sha = c.need, c.sha
TYPED = "95efe6a0948606c84fb22b5a4da6a30b029715b48d79ae46ed18dadf06e65807"
RETAINED = "1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83"


def source_paths():
    return c.source_paths(include_audit=False)


def typed_paths(actual, old, original, guard):
    alias_name = "unifiedhalf2876_previous_typed_descriptor"
    alias = actual[alias_name]
    restored = original.rename(alias, alias_name, "typed_descriptor")
    need(sha(restored) == RETAINED
         and original.rename(restored, "typed_descriptor", alias_name) == alias,
         "the entire retained original2831 typed wrapper has only its header renamed")
    retained_mapping = dict(actual, typed_descriptor=restored)
    retained_proof = original.typed_paths(retained_mapping, old, guard)
    state, rank, shape, own = (guard.Symbol("state"), guard.Symbol("entire-rank"),
        guard.Symbol("entire-shape-address"), guard.Symbol("entire-ownership-word"))
    dtype = guard.Symbol("original-dtype", minimum=0, maximum=3)
    returned = guard.Symbol("entire-original-constructor-return")
    cases = []
    for low, high in ((0, 0), (1, 1), (2, U64_MAX)):
        requires = guard.Symbol("entire-requires-word", minimum=low, maximum=high)
        arguments = (state, rank, shape, requires, own, dtype)
        def previous(args):
            need(args == arguments, "all six original constructor arguments in order")
            return returned
        vm = guard.GuardVM(actual, delegates={alias_name: previous}, max_steps=64)
        value = vm.run("typed_descriptor", arguments)
        need(value == returned and vm.calls == [dict(function=alias_name, arguments=arguments)],
             "one complete original target and identical return; no new read, error, allocation or write")
        need(not any(block in ("admit", "allocate", "enable", "zero", "bad")
                     for _, block in vm.path), "the whole added Half/BF16 path is excluded")
        cases.append(dict(dtype_interval=[0, 3], requires_interval=[low, high],
            complete_actual_path=vm.evidence(), arguments=original.serial(arguments, guard),
            identical_return=original.serial(returned, guard)))
    return dict(actual_body=c.identity(actual["typed_descriptor"]),
        actual_retained_body=c.identity(alias), restored_historical_body=c.identity(restored),
        full_header_only_inverse=True, historical_proof_subject_explicit=True,
        actual_root_not_replaced_by_retained_body=True,
        unchanged_original_typed_paths_proof=retained_proof,
        complete_actual_outer_paths=cases, all_unsigned_requires_words_covered=True,
        rank_shape_ownership_return_cover_full_unsigned_word=True)


def prove(actual_source, canonical_source, obligations_raw, owner_readers):
    import json
    actual, old = c.subjects(actual_source, canonical_source)
    need(type(obligations_raw) is bytes and sha(obligations_raw) == OBLIGATIONS,
         "whole original37 obligation document")
    obligations = json.loads(obligations_raw)["functions"]
    need(len(obligations) == 37, "all original37 entries")
    original = c.basis(c.LEGACY + "resource_record_domain.py")
    for name, (current_pin, old_pin) in original.PINS.items():
        need(sha(old[name]) == old_pin, "whole required canonical body: " + name)
        if name == "typed_descriptor":
            need(sha(actual[name]) == TYPED, "whole actual additional typed wrapper")
        else:
            need(sha(actual[name]) == current_pin, "whole unchanged original proof subject: " + name)
    for name in ("so_audit_records", "typed_descriptor"):
        need(obligations[name] == sha(old[name]), "entire original obligation body")
    before = c.dependencies(include_audit=False)
    guard = original.guard()
    record = dict(inverse=original.record_inverse(actual, old),
        complete_prefix_partitions=original.record_paths(actual, old, guard),
        original_owner_domain_origins=original.owner_domain_origins(owner_readers))
    typed = typed_paths(actual, old, original, guard)
    after = c.dependencies(include_audit=False)
    need(before == after, "all complete record and constructor inputs physically unchanged")
    rows = {name: dict(name=name, original_sha256=obligations[name],
        actual_sha256=sha(actual[name]), actual_bytes=len(actual[name]),
        conditional_dtype_domain=[0, 1, 2, 3], historical_body_substituted_for_actual_body=False,
        relation=record if name == "so_audit_records" else typed)
        for name in ("so_audit_records", "typed_descriptor")}
    return dict(schema="heptatorch.final3485.original7-record-and-constructor-domain.v1",
        status="PASS_COMPLETE_SOURCE_DOMAIN_ONLY", source_sha256=SOURCE,
        canonical_source_sha256=CANONICAL, actual_functions=3485,
        original_obligations=37, obligations=rows, complete_record_scanner_proof=record,
        complete_constructor_proof=typed, source_inputs_before=before, source_inputs_after=after,
        all_observed_original_owners_require_full_hold_certificate=True,
        unobserved_intermediate_state_equivalence_claimed=False,
        native_execution_performed=False, Torch_execution_performed=False,
        original7_qualified=False, full_original35_qualified=False,
        original_numerical_or_Owner_assertions_changed=False)


def certify_snapshot(snapshot):
    function, provenance = c.execute_original_definition(
        c.LEGACY + "resource_record_domain.py", "certify_snapshot",
        dict(SOURCE=SOURCE, U64_MAX=U64_MAX, need=need, sha=sha, re=re, struct=struct))
    return function(snapshot)
