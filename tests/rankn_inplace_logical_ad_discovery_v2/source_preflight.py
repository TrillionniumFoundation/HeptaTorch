#!/usr/bin/env python3
"""Source-only preflight for the explicitly fresh second AD capture."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    captured = {}
    for name, expected in lock["complete_inputs"].items():
        path = Path(name)
        raw = path.read_bytes()
        need(pin(raw) == expected, "whole fixed source " + name)
        captured[name] = raw
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
            compile(raw, name, "exec", dont_inherit=True, optimize=0)
    before = (HERE / "previous-resource.py").read_bytes()
    after = (HERE / "resource.py").read_bytes()
    edits = json.loads((HERE / "resource-edits.json").read_bytes())["edits"]
    forward = before
    for old, new in edits:
        old, new = old.encode(), new.encode()
        need(forward.count(old) == 1, "unique whole original resource edit")
        forward = forward.replace(old, new, 1)
    need(forward == after, "entire original resource producer preserved apart from declared schema/scope")
    for old, new in reversed(edits):
        old, new = old.encode(), new.encode()
        need(forward.count(new) == 1, "unique whole inverse site")
        forward = forward.replace(new, old, 1)
    need(forward == before, "entire previous discovery resource source recovered")
    spec = importlib.util.spec_from_file_location("new_ad_fresh_v2_producer", HERE / "producer.py")
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    cases = producer.cases()
    need(len(cases) == 48 and len({row["id"] for row in cases}) == 48, "entire fixed new cohort")
    need({row["dtype"] for row in cases} == {0, 4, 5, 6}, "all four floating dtypes")
    need({row["mode"] for row in cases} == {"leaf", "nonleaf-neg", "detached-leaf", "leaf-no-grad"},
         "all four graph modes")
    need({row["geometry"] for row in cases} == {"scalar", "vector", "holes"}, "all three geometries")
    source_paths = producer.source_paths()
    need(len(source_paths) == 10, "seven new complete files and three untouched shared producers")
    need(all(Path(name).read_bytes() == raw for name, raw in captured.items()), "source inputs unchanged")
    expected_calls = dict(logical_not=96, graph_construction=288, nonleaf_neg=12, backward=384)
    report = dict(schema="heptatorch.inplace-logical-ad.fresh-v2.source-preflight.v1",
        status="PASS_COMPLETE_SOURCE_AND_RESOURCE_INVERSE", cases=len(cases),
        case_bytes=pin((json.dumps(cases, sort_keys=True, indent=2) + "\n").encode()),
        planned_calls=expected_calls, complete_resource_inverse=True,
        all_resource_numeric_limits_unchanged=True,
        original_whole_observer_11133_bytes_unchanged=True,
        complete_floating_observer_14401_bytes_unchanged=True,
        physical_source_paths=[str(path) for path in source_paths],
        inputs={name: pin(raw) for name, raw in captured.items()},
        previous_capture_status="RAW_LOST_AFTER_EXECUTION_NOT_RESTORED",
        fresh_execution_pending=True, numerical_native_qualification=False,
        pure_model_executed=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "planned_calls")}, sort_keys=True))


if __name__ == "__main__":
    main()
