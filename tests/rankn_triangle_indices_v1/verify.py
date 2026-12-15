#!/usr/bin/env python3
"""Execute native coordinate factories or completely replay their retained bytes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9"
SOURCE = "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


replay = load(HERE.parent / "rankn_triangle_v1/replay.py", "triidx_complete_replay")
native = replay.native
s = native.s
cases = load(HERE / "cases.py", "triidx_frozen_cases")
reader = load(HERE / "reference_rows.py", "triidx_original_reference")


def command(row):
    return (60012, 1, row["action"], row["rows"] & native.MASK,
            row["columns"] & native.MASK, row["diagonal"] & native.MASK, 2, 0)


def bind(binary, build_report):
    value = native.bind(binary, build_report)
    s.need(value["functions"] == 2313 and value["native_sha256"] == NATIVE
           and value["source_sha256"] == SOURCE, "exact complete new indices image")
    return value


def prepare(run):
    # First prove pre-allocation refusals preserve the exact initial Owner.
    run.call([(60012, 1, 1, native.MASK, 0, 0, 2, 0)],
             "bootstrap:negative-dimension-before-allocation", status=2)
    # Descriptor pages are lazy. Allocate and release a real empty tensor before
    # using the existing full table decoder on subsequent reclaimed states.
    handle = run.call([(60012, 1, 1, 0, 0, 0, 2, 0)], "bootstrap:empty")[0]["value"]
    run.memory("bootstrap:live").population([handle], [handle])
    run.call([(147, 1, 5, handle)], "bootstrap:release")
    run.memory("bootstrap:reclaimed").population([], [])


def execute(run, row, observed=None):
    label = row["id"]
    expected = cases.expected(row)
    if observed is not None:
        outcome = observed["outcome"]
        s.need((outcome["status"] == "success") == (expected["status"] == 0),
               "actual Torch and declared bounded constructor outcome")
        if not expected["status"]:
            expected = dict(status=0, result=outcome["result"])
    if expected["status"]:
        run.call([command(row)], label + ":refuse", status=expected["status"])
        run.memory(label + ":empty").population([], [])
        return dict(id=label, status="PASS", outcome="error", complete_owner_rollback=True)
    first = run.call([command(row), (147, 1, 2, s.wire.reference(1)),
                      (147, 1, 3, s.wire.reference(1))], label + ":first")
    handle = first[0]["value"]
    mem = run.memory(label + ":first-owner")
    mem.population([handle], [handle])
    initial = native.check_output(mem, handle, expected["result"], first[1], first[2])
    second = run.call([command(row), (147, 1, 2, s.wire.reference(1)),
                       (147, 1, 3, s.wire.reference(1))], label + ":second")
    other = second[0]["value"]
    mem2 = run.memory(label + ":second-owner")
    mem2.population([handle, other], [handle, other])
    duplicate = native.check_output(mem2, other, expected["result"], second[1], second[2])
    s.need(handle != other and first[0]["payload"] == second[0]["payload"] == b""
           and initial["storage"] != duplicate["storage"]
           and initial["version_handle"] != duplicate["version_handle"],
           "fresh independent Tensor, Storage and Version, including empty results")
    run.call([(204, 1, 2, handle, 2, 9, 0, 0)], label + ":mutate-first")
    mutated = run.memory(label + ":mutated")
    s.need(mutated.tensor(other) == duplicate and mutated.tensor(handle)["version"] == 1,
           "real mutation preserves every byte and identity of second output")
    remaining = run.call([(147, 1, 5, handle), (147, 1, 2, other), (147, 1, 3, other)],
                         label + ":release-first")
    mem3 = run.memory(label + ":remaining")
    mem3.population([other], [other])
    native.check_output(mem3, other, expected["result"], remaining[1], remaining[2])
    run.call([(147, 1, 5, other)], label + ":release-second")
    run.memory(label + ":reclaimed").population([], [])
    run.call([(147, 1, 2, other)], label + ":stale", status=1)
    return dict(id=label, status="PASS", outcome="success", pairs=initial["shape"][1],
                fresh_independent_outputs=True, survives_mutation_and_release=True,
                complete_released_handle_rollback=True, all_owners_reclaimed=True)


def controls(run):
    row = dict(action=1, rows=3, columns=4, diagonal=0)
    valid = command(row)
    requests = [("version", (60012, 2, 1, 3, 4, 0, 2, 0)),
                ("action0", (60012, 1, 0, 3, 4, 0, 2, 0)),
                ("action3", (60012, 1, 3, 3, 4, 0, 2, 0)),
                ("dtype", (*valid[:6], 0, 0)),
                ("reserved", (*valid[:7], 1)),
                ("header-before-negative-size", (60012, 2, 1, native.MASK, 4, 0, 2, 0))]
    for label, request in requests:
        run.call([request], "control:" + label, status=7)
    run.call([valid, requests[2][1]], "control:successful-prefix", status=7)
    value = run.call([valid], "control:seed")[0]["value"]
    before = run.memory("control:prior").tensor(value)
    run.call([(204, 1, 2, value, 2, 9, 0, 0), requests[2][1]],
             "control:mutating-prefix", status=7)
    s.need(run.memory("control:after").tensor(value) == before, "exact original seed restored")
    run.call([(147, 1, 5, value)], "control:release")
    run.memory("control:reclaimed").population([], [])
    return dict(protocol_refusals=len(requests), successful_prefix_rollbacks=1,
                mutating_prefix_rollbacks=1)


def producer_paths():
    return sorted(set(native.producer_paths()) | {HERE / name for name in
                  ("cases.py", "verify.py", "reference.py", "reference_rows.py")})
