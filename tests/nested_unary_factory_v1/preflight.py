#!/usr/bin/env python3
"""Admit all original factory predicates and reject complete-source counterexamples."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ADAPTER_SHA = "a545158db676347d6965617044785bcc05fa017a39209c9a40e902609a32c0e4"


def check():
    import hashlib
    path = HERE / "adapters.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ADAPTER_SHA
    spec = importlib.util.spec_from_file_location("nested_int32_factory_complete_source_checker", path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    need = adapter.need
    source = adapter.static()
    view = dict(functions=2371, native_sha256="a"*64, source_sha256="b"*64, units_planned=42)
    def forbidden(*args, **kwargs):
        raise AssertionError("source-only preflight cannot admit or execute a native image")
    native, replay, resources, execution = adapter.modules(view, forbidden)
    need(native.verify.native.bind is forbidden
         and replay.native is resources.native is native and resources.replay is replay,
         "all full original live and replay entries share the explicitly selected binding")
    rows, boundaries = native.cases.cases(), native.cases.boundaries()
    need(len(rows) == 1354 and len(boundaries) == 50
         and rows[:1318] == native.cases.old.cases()
         and boundaries == native.cases.old.boundaries()
         and len({row["id"] for row in rows+boundaries}) == 1404,
         "all original recipes, actual wrapping-coordinate recipes, order and mathematical boundaries")
    need(sum(native.cases.expected(row)["status"] != 0 for row in rows+boundaries) == 12
         and sum(min(row["rows"], row["columns"]) < 0 for row in rows) == 8,
         "all eight actual dimension errors and four declared mathematical count refusals")
    need(len(resources.recipes()) == 2 and resources.LIMIT == 20 << 20,
         "both complete real-OOM recipes retain their actual20MiB child limit")
    original = (HERE / "original_verify.py").read_bytes()
    controls = []
    def rejected(name, action):
        try:
            action()
        except (AssertionError, ValueError, SyntaxError, KeyError):
            controls.append(name)
        else:
            raise AssertionError("accepted complete-source counterexample: " + name)
    edits = (
        ("raw-output", 'first_after["physical_hex"] == first_after["logical_hex"] == expected_fill',
         'first_after["physical_hex"] != first_after["logical_hex"] == expected_fill'),
        ("Version", 'mutated.tensor(handle)["version"] == 1',
         'mutated.tensor(handle)["version"] == 0'),
        ("Storage-identity", 'initial["storage"] != duplicate["storage"]',
         'initial["storage"] == duplicate["storage"]'),
        ("Version-identity", 'initial["version_handle"] != duplicate["version_handle"]',
         'initial["version_handle"] == duplicate["version_handle"]'),
        ("actual-reference", 'result=outcome["result"]', 'result=cases.expected(row)["result"]'),
        ("dimension-refusal", 'status=expected["status"]', 'status=0'),
        ("release-order", 'label + ":release-first"', 'label + ":release-second"'),
        ("stale-refusal", 'label + ":stale", status=1', 'label + ":stale", status=0'),
    )
    for name, before, after in edits:
        need(original.count(before.encode()) == 1, "one actual original numerical predicate counterexample")
        changed = original.replace(before.encode(), after.encode(), 1)
        rejected(name, lambda changed=changed: adapter.admit_physical(changed, original, [2326]))
    rejected("missing-native-identity", lambda: adapter.admit_physical(
        original.replace(b'NATIVE = "', b'OTHER_NATIVE = "', 1), original, [2326]))
    rejected("duplicate-source-identity", lambda: adapter.admit_physical(
        original+b'\nSOURCE = "'+b"c"*64+b'"\n', original, [2326]))
    rejected("old2323-physical-profile", lambda: adapter.admit_physical(
        original.replace(b'value["functions"] == 2326', b'value["functions"] == 2323'),
        original, [2326]))
    rejected("receiving-image-is-not-original", lambda: adapter.admit_physical(
        original.replace(b'value["functions"] == 2326', b'value["functions"] == 2371'),
        original, [2326]))
    bad = dict(adapter.image_fields(original), NATIVE="z"*64)
    rejected("invalid-image-literal", lambda: adapter.relocate(original, bad))
    rejected("duplicate-count-identity", lambda: adapter.admit_physical(
        original+b'\nassert value["functions"] == 2326\n', original, [2326]))
    rejected("wrong-receiving-functions", lambda: adapter.derive(dict(view, functions=2357)))
    rejected("missing-unit-count", lambda: adapter.derive({key:value for key,value in view.items()
                                                         if key != "units_planned"}))
    rejected("unbounded-unit-count", lambda: adapter.derive(dict(view, units_planned=65)))
    rejected("invalid-receiving-native", lambda: adapter.derive(dict(view, native_sha256="A"*64)))
    need(len(controls) == len(set(controls)) == 18, "all eighteen complete source controls executed")
    need(adapter.static() == source and path.read_bytes() == raw,
         "all complete source predicates and full source inputs unchanged after controls")
    return dict(schema="heptatorch.nested-int32-factory.source-preflight.v1",
        status="PASS_COMPLETE_INT32_FACTORY_RECEIVING_PREFLIGHT",
        complete_source_proof=source, complete_program_probe=execution,
        source_controls=controls, rejected_source_controls=18, python_sources=6,
        actual_reference_inputs=1354, original_actual_inputs=1318, added_actual_coordinate_overflow_inputs=36,
        mathematical_inputs=50, numerical_inputs=1404, expected_successes=1392,
        expected_argument_refusals=12, resource_sessions=2,
        binding_probe_values_only=True, generic_image_binding_explicitly_replaced=True,
        original_actual_reference_numeric_Owner_and_resource_predicates_unchanged=True,
        public_I64_entry_executed=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "python_sources", "rejected_source_controls", "numerical_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
