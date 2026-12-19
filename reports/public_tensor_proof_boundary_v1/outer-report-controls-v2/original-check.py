#!/usr/bin/env python3
"""Exercise the complete JSON proof boundary in three real source readers.

These are isolated CPython fixtures. The original journal reader is replaced only
inside each fixture function's globals, and execution stops immediately after
the actual runtime-boundary predicate. No native process or numerical kernel runs.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import FunctionType, SimpleNamespace

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
OLD = '           and runtime["complete_original_build_readback"] == build_proof'
NEW = '           and c.canonical(runtime["complete_original_build_readback"]) == c.canonical(build_proof)'
PROFILES = (
    ("public_tensor_frontend_v1", (("readback.py", "read_session"),),
     "heptatorch.public.tensor-runtime.v1"),
    ("public_tensor_autograd_frontend_v1",
     (("baseline_readback.py", "read_session"), ("readback.py", "load_session")),
     "heptatorch.public.tensor-autograd-runtime.v1"),
)


def need(condition, message):
    if not condition:
        raise ValueError("proof-boundary controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_common(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    need(name not in sys.modules, "fresh source helper")
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(path.read_bytes() == raw, "complete helper bytes unchanged")
    return module


class BoundaryReached(Exception):
    pass


class BoundaryRejected(Exception):
    pass


def invoke(original, c, runtime, proof, contract, row, expected):
    raw = c.canonical(runtime)
    checks = []

    def whole(path, wanted=None):
        if path == Path(row["journal"]) / "runtime.json":
            return raw, dict(path=str(path), identity=identity(raw))
        need(path == Path(row["journal"]) / "session/transport.json",
             "fixture stops at the first original post-boundary transport read")
        raise BoundaryReached()

    def predicate(condition, message):
        checks.append(dict(message=message, passed=bool(condition)))
        if not condition:
            raise BoundaryRejected(message)

    def journal(root, received, support):
        need(root == Path(row["journal"]) and received == c.decode(raw),
             "only the explicit journal fixture is substituted")
        return {}, []

    globals_copy = dict(original.__globals__, read_request_journal=journal)
    selected = FunctionType(original.__code__, globals_copy, original.__name__,
                            original.__defaults__, original.__closure__)
    support = SimpleNamespace(whole=whole, decode=c.decode, canonical=c.canonical, need=predicate)
    try:
        selected(row, support, contract, proof)
    except BoundaryReached:
        result = "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE"
    except BoundaryRejected:
        result = "REJECTED_COMPLETE_BOUNDARY_FIXTURE"
    else:
        raise ValueError("boundary fixture continued beyond its exact stopping point")
    need(result == expected and len(checks) == 1, "one exact actual reader boundary result")
    need(checks[0]["passed"] == (expected == "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE"),
         "the real boundary predicate determines the fixture outcome")
    return dict(result=result, complete_predicate_checks=checks,
                complete_fixture_runtime=identity(raw),
                complete_fixture_live_proof=identity(c.canonical(proof)),
                original_function_code_used=True, original_journal_fixture_substituted=True,
                stopped_before_transport_or_native_read=True)


def leaves(value, path=()):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from leaves(value[key], path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, path + (index,))
    else:
        yield path, value


def changed(value):
    if type(value) is bool:
        return not value
    if type(value) is int:
        return value + 1
    if type(value) is str:
        return value + ":changed"
    raise ValueError("unexpected fixture leaf type")


def set_leaf(value, path, replacement):
    current = value
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = replacement


def check():
    need(__debug__ and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated checked CPython3.12")
    records, source_bindings = [], []
    controls_source = HERE / "check.py"
    controls_raw = controls_source.read_bytes()
    for profile, readers, runtime_schema in PROFILES:
        common_path = ROOT / "tests" / profile / "common.py"
        c = load_common(common_path, "proof_boundary_common_" + profile)
        contract, inputs = c.sources()
        current_path = "tools/" + profile + "/package/heptatorch/_tensor_sources/runtime_cli/current.py"
        current = c.module(ROOT / current_path, "proof_boundary_current_" + profile,
                           contract["production_files"][current_path])
        control_raw, fact_a = current.read_file(controls_source)
        common_raw, fact_b = current.read_file(common_path)
        need(control_raw == controls_raw and common_raw == common_path.read_bytes(),
             "the original CLI reads both complete real source fixtures")
        need(type(fact_a["physical"]) is tuple and type(fact_b["physical"]) is tuple
             and len(fact_a["physical"]) == len(fact_b["physical"]) == 7,
             "the unchanged original CLI produces actual seven-field tuples")
        live_proof = dict(schema="non-native-JSON-proof-boundary-fixture.v1",
            image_physical_facts=dict(a=fact_a, b=fact_b),
            complete_ordered_fixture=[1, 2, 3], nested=dict(flag=True))
        persisted_proof = c.decode(c.canonical(live_proof))
        need(type(persisted_proof["image_physical_facts"]["a"]["physical"]) is list
             and persisted_proof != live_proof
             and c.canonical(persisted_proof) == c.canonical(live_proof),
             "the original serializer preserves every value and changes tuple representation")
        row = dict(journal=str(ROOT / "NON_NATIVE_PROOF_BOUNDARY_FIXTURE"),
                   pid=73, side="a", native_exit_code=0)
        runtime = dict(schema=runtime_schema, status="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO",
            child_pid=73, side="a", native_exit_code=0,
            source=contract["source"], native=contract["native"],
            complete_original_build_readback=persisted_proof,
            closed=True, broken_transport=False, pending_release_count=0,
            tracked_public_handles=[], errors=[], numerical_kernels_in_HIA=True,
            Python_numerical_kernels=False, original_session_source_unchanged=True,
            original_input_and_response_body_bytes=1048576,
            original_read_deadline_seconds=120, original_close_deadline_seconds=5,
            explicit_Owner_close_probe_executed=False, full_frontend_qualified=False,
            complete_source_and_image_inputs=[])
        negative_runtime_fields = {
            "schema": runtime_schema + ":changed",
            "status": "OPEN",
            "child_pid": 74,
            "side": "b",
            "native_exit_code": 1,
            "source": dict(contract["source"], bytes=contract["source"]["bytes"] + 1),
            "native": dict(contract["native"], bytes=contract["native"]["bytes"] + 1),
            "closed": False,
            "broken_transport": True,
            "pending_release_count": 1,
            "tracked_public_handles": [1],
            "errors": ["fixture"],
            "numerical_kernels_in_HIA": False,
            "Python_numerical_kernels": True,
            "original_session_source_unchanged": False,
            "original_input_and_response_body_bytes": 1048577,
            "original_read_deadline_seconds": 121,
            "original_close_deadline_seconds": 6,
            "explicit_Owner_close_probe_executed": True,
            "full_frontend_qualified": True,
        }
        for filename, function_name in readers:
            relative = "tests/" + profile + "/" + filename
            module = c.module(ROOT / relative, "proof_boundary_reader_" + profile + "_" + function_name,
                              contract["production_files"][relative])
            original = getattr(module, function_name)
            reader_raw, reader_fact = c.whole(ROOT / relative, contract["production_files"][relative])
            source = reader_raw.decode("utf-8")
            need(source.count(NEW) == 1 and OLD not in source, "exact whole proof comparison")
            old_source = source.replace(NEW, OLD)
            old_namespace = dict(__name__="proof_boundary_old_fixture", __file__=str(ROOT / relative))
            exec(compile(old_source, str(ROOT / relative), "exec", dont_inherit=True, optimize=0),
                 old_namespace)
            old_record = invoke(old_namespace[function_name], c, runtime, live_proof, contract, row,
                                "REJECTED_COMPLETE_BOUNDARY_FIXTURE")
            positive = []
            for label, proof in (
                ("live-original-tuples", live_proof),
                ("already-serialized-lists", persisted_proof),
                ("complete-key-order-changed", dict(reversed(list(live_proof.items())))),
            ):
                positive.append(dict(name=label, **invoke(original, c, runtime, proof, contract, row,
                    "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE")))
            negative = []
            for path, value in leaves(persisted_proof):
                mutated = copy.deepcopy(runtime)
                set_leaf(mutated["complete_original_build_readback"], path, changed(value))
                negative.append(dict(name="proof-leaf:" + repr(path),
                    **invoke(original, c, mutated, live_proof, contract, row,
                        "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            for name in ("extra-proof-field", "missing-proof-field", "reordered-proof-sequence"):
                mutated = copy.deepcopy(runtime)
                proof = mutated["complete_original_build_readback"]
                if name == "extra-proof-field":
                    proof["extra"] = True
                elif name == "missing-proof-field":
                    del proof["schema"]
                else:
                    proof["complete_ordered_fixture"].reverse()
                negative.append(dict(name=name, **invoke(original, c, mutated, live_proof, contract, row,
                    "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            for name, value in negative_runtime_fields.items():
                mutated = copy.deepcopy(runtime)
                mutated[name] = value
                negative.append(dict(name="runtime-field:" + name,
                    **invoke(original, c, mutated, live_proof, contract, row,
                        "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            need(len({entry["name"] for entry in negative}) == len(negative),
                 "all distinct original predicate and nested proof controls")
            records.append(dict(profile=profile, reader=relative, function=function_name,
                source=reader_fact, old_direct_comparison=old_record,
                complete_positive_controls=positive, complete_negative_controls=negative,
                positive_count=len(positive), negative_count=len(negative)))
        c.recheck(inputs)
        source_bindings.append(dict(profile=profile, complete_inputs=inputs,
                                    all_complete_sources_rechecked=True))
    need(controls_source.read_bytes() == controls_raw, "complete control source unchanged")
    return dict(schema="heptatorch.public.tensor.JSON-proof-boundary-controls.v1",
        status="PASS_THREE_ORIGINAL_READER_JSON_BOUNDARIES_AND_COMPLETE_REFUSALS",
        actual_CPython_controls_executed=True, control_source=identity(controls_raw),
        original_readers=len(records), old_direct_comparison_rejections=len(records),
        actual_positive_controls=sum(row["positive_count"] for row in records),
        actual_negative_controls=sum(row["negative_count"] for row in records),
        complete_records=records, complete_profile_source_bindings=source_bindings,
        actual_native_processes=0, numerical_kernels_executed=False,
        actual_application_archives_received=False, Tensor_or_autograd_application_qualified=False,
        full_PyTorch_rewrite_qualified=False, source_only_fixtures=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = check()
    except BaseException:
        result = dict(status="FAIL_JSON_PROOF_BOUNDARY_CONTROLS", error=traceback.format_exc(),
                      actual_native_processes=0, source_only_fixtures=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n",
                               encoding="utf-8")
        raise
    args.output.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with args.output.open("xb") as stream:
        stream.write(raw)
    need(args.output.read_bytes() == raw, "complete control report readback")
    text = raw.decode("ascii")
    count = (len(text) + 8191) // 8192
    for ordinal in range(count):
        start = ordinal * 8192
        part = text[start:start + 8192]
        print(json.dumps(dict(status="PUBLIC_TENSOR_PROOF_BOUNDARY_REPORT_CHUNK",
            part=ordinal, parts=count, start=start, complete_report=identity(raw),
            part_identity=identity(part.encode("ascii")), text=part),
            sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(dict(status=result["status"], original_readers=result["original_readers"],
        actual_positive_controls=result["actual_positive_controls"],
        actual_negative_controls=result["actual_negative_controls"],
        old_direct_comparison_rejections=result["old_direct_comparison_rejections"],
        complete_report=identity(raw), actual_native_processes=0, source_only_fixtures=True),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
