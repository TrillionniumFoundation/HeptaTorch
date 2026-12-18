#!/usr/bin/env python3
"""Construct literal broadcast inputs and provenance only; no tensor computation."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path

PARENT = {"bytes": 816121, "sha256": "4fdfd2ee008014525414472d6f43958475af6abc7dee9529368f7c4a20b61397"}
PARENT_BLOB = "472619b2ffe90e8642bf14fbb3611cc2b5d0abde"
SCOPE = "positive_rank4_broadcast_distinct_leaf"
OPS = ("add", "sub", "mul", "div")
FLAGS = ((True, False), (False, True), (True, True))
LEFT_BITS = ("000000000000f03f", "00000000000000c0", "0000000000000840",
             "0000000000000080", "000000000000e03f", "00000000000010c0")
RIGHT_BITS = ("00000000000000c0", "000000000000f83f", "0000000000000040",
              "000000000000e0bf", "0000000000001440")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode()

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def tensor(shape, strides, count, right=False, offset=0):
    pattern = RIGHT_BITS if right else LEFT_BITS
    return {"dtype": 4, "shape": list(shape), "strides": list(strides),
            "offset": offset, "physical_hex": "".join(pattern[i % len(pattern)] for i in range(count))}

def broadcast_shape(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + left, [1] * (rank - len(right)) + right
    need(all(x == y or x == 1 or y == 1 for x, y in zip(a, b)), "literal compatible broadcast geometry")
    return [max(x, y) for x, y in zip(a, b)]

def build(parent_raw):
    need(pin(parent_raw) == PARENT, "whole immutable46 parent capsule")
    parent = json.loads(parent_raw)
    need(len(parent["files"]) == 46, "all46 original files retained as input")
    for name, record in parent["files"].items():
        need(pin(record["text"].encode()) == record["pin"], "complete parent file " + name)
    old96_raw = parent["files"]["basis-cases96.json"]["text"].encode()
    old96 = json.loads(old96_raw)
    old80_raw = parent["files"]["cases.json"]["text"].encode()
    old80 = json.loads(old80_raw)
    need(len(old96) == 96 and len(old80) == 80, "complete original literal populations")
    need([r["id"] for r in old96] == list(range(96)) and [r["id"] for r in old80] == list(range(80)),
         "complete original IDs")
    geometries = [
        ("original_row_column", copy.deepcopy(old96[84]["tensors"])),
        ("original_vector_scalar", copy.deepcopy(old96[85]["tensors"])),
        ("leading_one", [tensor([1,1,3], [3,3,1], 3), tensor([2,3], [3,1], 6, True)]),
        ("rank3_cross", [tensor([2,1,3], [3,3,1], 6), tensor([1,4,1], [4,1,1], 4, True)]),
        ("rank4_cross", [tensor([2,1,2,1], [2,2,1,1], 4), tensor([1,3,1,4], [12,4,4,1], 12, True)]),
        ("transpose", [tensor([3,2], [1,3], 6), tensor([1,2], [2,1], 2, True)]),
        ("gapped", [tensor([2,3], [7,2], 13, offset=1), tensor([3], [2], 6, True, offset=1)]),
        ("zero_stride", [tensor([2,1], [0,1], 1), tensor([1,3], [3,1], 3, True)]),
        ("scalar_vector", [tensor([], [], 1), tensor([4], [1], 4, True)]),
        ("output256", [tensor([16,1], [1,1], 16), tensor([1,16], [16,1], 16, True)]),
    ]
    rows, provenance = [], []
    original_four = {(0, "add"): 84, (1, "add"): 85, (0, "mul"): 90, (1, "mul"): 91}
    for geometry_index, (geometry, tensors) in enumerate(geometries):
        for op_index, operation in enumerate(OPS, 1):
            for flag_index, flags in enumerate(FLAGS):
                case_id = len(rows)
                retained = geometry_index in (2, 3, 4, 5, 9)
                label = ("left_grad", "right_grad", "both_grad")[flag_index]
                row = {"id": case_id, "name": "%s/broadcast/%s/%s/%s/ordinary" %
                       (operation, geometry, label, "retained" if retained else "leaf-grad"),
                       "operation": operation, "operation_selector": op_index,
                       "tensors": copy.deepcopy(tensors), "requires_grad": list(flags),
                       "shared_parent": False, "retained": retained, "scenario": "ordinary",
                       "scope": SCOPE, "actions": ["backward_0", "backward_1", "backward_2"], "error_events": 0}
                prior_id = original_four.get((geometry_index, operation)) if flag_index == 2 else None
                origin = {"id": case_id, "kind": "geometry", "geometry": geometry,
                          "geometry_index": geometry_index, "flags": list(flags),
                          "original96_full_row": None, "source_only_fields_changed": []}
                if prior_id is not None:
                    prior = copy.deepcopy(old96[prior_id])
                    need(prior["tensors"] == tensors and prior["operation"] == operation and
                         prior["requires_grad"] == [True, True] and prior["retained"] is False and
                         prior["actions"] == ["backward_0", "backward_1", "backward_2"] and
                         prior["error_events"] == 0, "whole four original broadcast inputs/actions")
                    row = copy.deepcopy(prior)
                    row.update(id=case_id, scope=SCOPE)
                    origin["original96_full_row"] = prior
                    origin["source_only_fields_changed"] = ["id", "scope"]
                if geometry_index == 1 and operation == "mul" and flags == (True, False):
                    origin["coverage_classification"] = "existing vector-by-scalar left-gradient route regression"
                rows.append(row)
                provenance.append(origin)
    need(len(rows) == 120, "10 geometries x4 operations x3 gradient flags")
    release_templates = {action: next(r for r in old80 if r["scenario"] == action)
                         for action in ("release_left", "release_right", "release_both")}
    mutation_templates = {
        "mutate_left/saved": old80[57], "mutate_left/unsaved": old80[56],
        "mutate_right/saved": old80[58], "mutate_right/unsaved": old80[59],
    }
    for op_index, operation in enumerate(OPS, 1):
        for flag_index, flags in enumerate(FLAGS):
            label = ("left_grad", "right_grad", "both_grad")[flag_index]
            saved = {"left": flags[1] and operation in ("mul", "div"),
                     "right": operation == "div" or (operation == "mul" and flags[0])}
            for scenario in ("release", "mutate_left", "mutate_right", "freed_graph"):
                origin = {"id": len(rows), "kind": "lifecycle", "geometry": "original_row_column",
                          "flags": list(flags), "declared_saved_dependency": saved.copy()}
                errors = 0
                if scenario == "release":
                    action = "release_right" if flags == (True, False) else "release_left" if flags == (False, True) else "release_both"
                    actions = copy.deepcopy(release_templates[action]["actions"])
                    need(actions == [action, "backward_0", "backward_1", "backward_2"], "complete original four-action release recipe")
                    origin.update(original80_full_action_source=release_templates[action],
                                  action_source_projection_unchanged=True)
                    case_scenario = action
                elif scenario.startswith("mutate_"):
                    side = scenario.split("_")[1]
                    errors = int(saved[side])
                    template = mutation_templates[scenario + ("/saved" if errors else "/unsaved")]
                    actions = copy.deepcopy(template["actions"])
                    need(actions == [scenario, "backward_saved_error" if errors else "backward_after_unsaved_mutation"],
                         "complete original mutation and seed1/retainFalse action")
                    origin.update(original80_full_action_source=template,
                                  action_source_projection_unchanged=True)
                    case_scenario = ("saved_" if errors else "unsaved_") + side
                else:
                    errors = int(operation in ("mul", "div"))
                    actions = ["backward_free", "backward_freed_error" if errors else "backward_without_saved"]
                    origin.update(original80_full_action_source=old80[66],
                                  action_source_projection_unchanged=bool(errors),
                                  explicit_success_action=not bool(errors),
                                  success_action_seed_index=1, success_action_retain_graph=False)
                    case_scenario = scenario
                rows.append({"id": len(rows), "name": "%s/broadcast/lifecycle/%s/%s" % (operation, label, case_scenario),
                             "operation": operation, "operation_selector": op_index,
                             "tensors": copy.deepcopy(geometries[0][1]), "requires_grad": list(flags),
                             "shared_parent": False, "retained": False, "scenario": case_scenario,
                             "scope": SCOPE, "actions": actions, "error_events": errors})
                provenance.append(origin)
    need([r["id"] for r in rows] == list(range(168)) and len({r["name"] for r in rows}) == 168, "complete unique168")
    census = {"cases": len(rows), "events": sum(len(r["actions"]) for r in rows),
              "backwards": sum(a.startswith("backward_") for r in rows for a in r["actions"]),
              "errors": sum(r["error_events"] for r in rows),
              "mutations": sum(a.startswith("mutate_") for r in rows for a in r["actions"]),
              "releases": sum(a.startswith("release_") for r in rows for a in r["actions"])}
    need(census == {"cases":168, "events":480, "backwards":444, "errors":15, "mutations":24, "releases":12},
         "full original-action census, including all three post-release backwards")
    shape_rows = []
    for row in rows:
        for t in row["tensors"]:
            need(t["dtype"] == 4 and len(t["shape"]) == len(t["strides"]) <= 4 and
                 all(type(x) is int and x > 0 for x in t["shape"]) and
                 all(type(x) is int and x >= 0 for x in t["strides"]) and
                 type(t["offset"]) is int and t["offset"] >= 0 and
                 1 <= math.prod(t["shape"]) <= 256, "entire positive bounded input geometry")
            raw = bytes.fromhex(t["physical_hex"])
            need(len(raw) % 8 == 0 and t["offset"] + sum((n-1)*s for n,s in zip(t["shape"],t["strides"])) < len(raw)//8,
                 "all literal input addresses within original physical bytes")
        output = broadcast_shape(row["tensors"][0]["shape"], row["tensors"][1]["shape"])
        need(len(output) <= 4 and 1 <= math.prod(output) <= 256, "complete bounded broadcast output")
        need(row["tensors"][0]["shape"] != row["tensors"][1]["shape"], "all new cases have distinct broadcast shapes")
        shape_rows.append({"id": row["id"], "output_shape": output, "output_numel": math.prod(output)})
    origin = {"schema": "heptatorch.broadcast168.literal-input-origin.r158.v1",
              "parent_packet": {"blob": PARENT_BLOB, **PARENT}, "parent96": pin(old96_raw),
              "parent80": pin(old80_raw), "geometry_classes": [g[0] for g in geometries],
              "geometry_cases":120, "lifecycle_cases":48, "census":census,
              "original_four_ids":[84,85,90,91], "rows":provenance, "shape_rows":shape_rows,
              "complete_fixture": pin(encoded(rows)), "population_sha256":digest(rows),
              "numeric_expected_values_generated":False, "Torch_executed":False, "native_executed":False}
    return rows, origin

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.parent.read_bytes()
    rows, origin = build(raw)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"cases.json").write_bytes(encoded(rows))
    (args.output/"population-origin.json").write_bytes(encoded(origin))
    need(args.parent.read_bytes() == raw, "complete parent unchanged")
    print(json.dumps({"status":"PASS_LITERAL_SOURCE_INPUT_CONSTRUCTION_ONLY", "census":origin["census"],
                      "cases":pin(encoded(rows)), "origin":pin(encoded(origin)),
                      "reference_or_native_executed":False}, sort_keys=True))

if __name__ == "__main__":
    main()
