#!/usr/bin/env python3
"""Derive explicit original87 successor accounting in the full35 coordinator."""
BASE = "4e12bef629d83d79ec62129ed337720593037976407264cff33d250422d002df"
RELATIVE = "tests/qualify_current_runtime.py"

def need(value, message):
    if not value:
        raise ValueError("unified original35 coordinator: " + message)

def derive(raw, rewrite):
    need(rewrite.sha(raw) == BASE, "complete fixed predecessor coordinator")
    edits = []
    def add(label, before, after):
        need(before != after and raw.count(before.encode()) == 1,
             "one exact source anchor: " + label)
        edits.append(dict(label=label, before=before, after=after, count=1))
    add("independent full48 proof must contain the exact new original87 census",
        '    successor = {}\n    if name == "half47":\n',
        '    successor = {}\n'
        '    if name == "f64_48":\n'
        '        successor = dict(original_refusal_recipes=87, retained_refusals=60,\n'
        '                         actual_numeric_successors=25, actual_view_successors=2,\n'
        '                         actual_sqrt_successors=1, actual_mixed_arithmetic_successors=23,\n'
        '                         actual_FE_arithmetic_successors=1,\n'
        '                         retained_bool_subtraction_refusals=2, original_OOM_controls=2)\n'
        '        require(all(proof.get(key) == value for key, value in successor.items()),\n'
        '                "the exact original87 requests require60 refusals,25 checked numeric results including1 sqrt, and2 checked views")\n'
        '    elif name == "half47":\n')
    add("wide-negation scope names the current complete original87 outcomes",
        '"original_f64_48_retained_refusals": 61, "original_f64_48_view_successors": 2, "original_entry_requests_preserved": 87,',
        '"original_f64_48_retained_refusals": 60, "original_f64_48_view_successors": 2, "original_entry_requests_preserved": 87,')
    add("arithmetic scope names the current complete original87 outcomes",
        '"original_f64_48_FE_arithmetic_successors": 1, "original_f64_48_retained_refusals": 61, "original_f64_48_view_successors": 2,',
        '"original_f64_48_FE_arithmetic_successors": 1, "original_f64_48_retained_refusals": 60, "original_f64_48_view_successors": 2,')
    add("retain all87 original requests and expose exact sqrt and view successors",
        '                  "allocation_controls": 2, "original_entry_control_count": 87, "entry_refusals": 63,\n'
        '                  "entry_negation_successors": 1, "entry_arithmetic_successors": 23,\n',
        '                  "allocation_controls": 2, "original_entry_control_count": 87, "entry_refusals": 60,\n'
        '                  "entry_negation_successors": 1, "entry_arithmetic_successors": 23,\n'
        '                  "entry_sqrt_successors": 1, "entry_view_successors": 2, "entry_numeric_successors": 25,\n')
    add("all actual successor reference families are explicit",
        '                  "successor_reference_groups": ["wide_neg", "public_f64_arithmetic"],\n',
        '                  "successor_reference_groups": ["wide_neg", "public_f64_arithmetic", "public_f64_sqrt_controls", "f64_view"],\n')
    add("do not credit the old sqrt refusal as an unchanged expectation",
        '                  "other61_expected_statuses_unchanged": True,\n',
        '                  "other58_refusal_expectations_unchanged": True,\n'
        '                  "original_sqrt_refusal_credited": False,\n')
    add("division scope includes the six already declared Half semantic successors",
        '                  "original_half47_retained_refusals": 151,\n',
        '                  "original_half47_retained_refusals": 145,\n')
    derived, proof = rewrite.derive(raw, edits, {"main", "save_physical_qualification"})
    need(rewrite.definitions(derived).keys() == rewrite.definitions(raw).keys(),
         "every original definition and order retained")
    return derived, proof
