#!/usr/bin/env python3
"""Independently review actual expand receipts; never import Torch or execute HIA."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2, 7: 4}
NAMES = {0: "torch.float32", 1: "torch.bool", 2: "torch.int64", 4: "torch.float64",
         5: "torch.float16", 6: "torch.bfloat16", 7: "torch.int32"}
ONES = {0: 0x3F800000, 1: 1, 2: 1, 4: 0x3FF0000000000000, 5: 0x3C00, 6: 0x3F80, 7: 1}
POPULATION = "95fa70a520ea6dae95a5f1782201ef25d191b5c62924d798d4db7aa10d198b35"
COUNTS = {"1": {"success": 2198, "error": 91}, "2": {"success": 1469, "error": 78}}
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def identity(path):
    h, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            h.update(block)
    return dict(bytes=size, sha256=h.hexdigest())


def geometry(old_shape, old_strides, requested):
    if len(requested) < len(old_shape):
        return None
    shift = len(requested) - len(old_shape)
    shape, strides = [None] * len(requested), [None] * len(requested)
    for axis, size in enumerate(requested):
        old_axis = axis - shift
        if size == -1:
            if old_axis < 0:
                return None
            size = old_shape[old_axis]
        if size < 0:
            return None
        before = 1 if old_axis < 0 else old_shape[old_axis]
        if before != size and before != 1:
            return None
        shape[axis] = size
        if not old_shape or before != size:
            strides[axis] = 0
        elif old_axis >= 0:
            strides[axis] = old_strides[old_axis]
    for axis in reversed(range(len(shape))):
        if strides[axis] is None:
            need(axis + 1 < len(shape), "prepended singleton requires a successor")
            strides[axis] = shape[axis + 1] * strides[axis + 1]
            need(strides[axis] < 1 << 63, "fixture signed stride boundary")
    return shape, strides


def addresses(shape, strides, offset):
    if not math.prod(shape):
        return
    for coords in itertools.product(*(range(n) for n in shape)):
        yield offset + sum(i * s for i, s in zip(coords, strides))


def expected(row, shape=None, strides=None, physical=None, version=0, alias=False):
    shape = row["shape"] if shape is None else shape
    strides = row["strides"] if strides is None else strides
    physical = bytes.fromhex(row["physical_hex"]) if physical is None else bytes(physical)
    width = WIDTH[row["dtype"]]
    logical = bytearray()
    for index in addresses(shape, strides, row["offset"]):
        at = index * width
        need(0 <= at and at + width <= len(physical), "fixture address outside Storage")
        logical.extend(physical[at:at + width])
    out = dict(dtype=row["dtype"], torch_dtype=NAMES[row["dtype"]], shape=shape, strides=strides,
               offset=row["offset"], numel=math.prod(shape), width=width, storage_bytes=len(physical),
               logical_hex=logical.hex(), physical_hex=physical.hex(), version=version)
    if alias:
        out["shares_storage"] = True
    return out


def recipe_valid(row):
    need(row["dtype"] in WIDTH and row["width"] == WIDTH[row["dtype"]], "fixture dtype")
    need(len(row["shape"]) == len(row["strides"]) <= 64, "fixture rank")
    need(all(type(n) is int and 0 <= n <= 262144 for n in row["shape"]), "fixture extents")
    need(all(type(s) is int and 0 <= s < 1 << 63 for s in row["strides"]), "fixture strides")
    need(math.prod(row["shape"]) <= 16777216 and 0 <= row["offset"] <= row["storage_elements"], "fixture bounds")
    need(len(bytes.fromhex(row["physical_hex"])) == row["storage_elements"] * row["width"], "fixture Storage")
    expected(row)


def filled(physical, recipe, shape, strides, number):
    out, width = bytearray(physical), WIDTH[recipe["dtype"]]
    raw = (0 if number == 0 else ONES[recipe["dtype"]]).to_bytes(width, "little")
    for index in set(addresses(shape, strides, recipe["offset"])):
        out[index * width:(index + 1) * width] = raw
    return bytes(out)


def review_row(row):
    source = row["input"]
    recipe_valid(source)
    need(row["action"] in (1, 2), "known expansion action")
    initial = expected(source)
    need(row["input_before"] == row["input_after"] == initial, "input changed during expansion")
    si = row["input_identity"]
    need(si["version"] == 0 and not si["is_view"] and not si["requires_grad"]
         and si["grad_fn"] is None, "independent no-AD input TensorImpl")
    other_initial = None
    if row["action"] == 2:
        recipe_valid(row["other"])
        requested = row["other"]["shape"]
        other_initial = expected(row["other"])
        need(row["other_before"] == row["other_after"] == other_initial, "other changed during expand_as")
    else:
        requested = row["sizes"]
        need(all(type(n) is int for n in requested), "signed integer expansion dimensions")
    derived = geometry(source["shape"], source["strides"], requested)
    outcome = row["outcome"]
    if derived is None:
        need(outcome["status"] == "error" and outcome["exception_type"] == "RuntimeError"
             and outcome["exception_module"] == "builtins" and bool(outcome["message"]),
             "invalid geometry not rejected by actual Torch")
        need("mutations" not in row and "lifetime" not in row, "error unexpectedly produced a view")
        return "error"
    need(outcome["status"] == "success", "admitted geometry failed in actual Torch")
    shape, strides = derived
    need(outcome["result"] == expected(source, shape, strides, alias=True), "actual view geometry/raw bits")
    ri = outcome["identity"]
    need(ri["tensor_impl"] != si["tensor_impl"] and ri["storage_impl"] == si["storage_impl"]
         and ri["storage_data_ptr"] == si["storage_data_ptr"], "fresh TensorImpl with exact original Storage")
    need(ri["is_view"] and ri["base_is_input"] and ri["version"] == 0
         and not ri["requires_grad"] and ri["grad_fn"] is None, "view/base/Version identity")
    physical = bytes.fromhex(source["physical_hex"])
    need(len(row["mutations"]) == 2, "both alias mutation observations")
    for version, (m, on, number) in enumerate(zip(row["mutations"], ("input", "result"), (0, 1)), 1):
        need(m["target"] == on and m["value"] == number, "mutation order")
        target_shape, target_strides = (source["shape"], source["strides"]) if on == "input" else derived
        physical = filled(physical, source, target_shape, target_strides, number)
        need(m["input"] == expected(source, physical=physical, version=version)
             and m["result"] == expected(source, shape, strides, physical, version, True),
             "mutation bytes and shared single Version increment")
        need(m["external_input_hex"] == physical.hex(), "external backing alias")
        if other_initial is not None:
            need(m["other"] == other_initial and m["external_other_hex"] == row["other"]["physical_hex"],
                 "expand_as other was mutated")
    lifetime = row["lifetime"]
    need(lifetime["base_tensor_impl_after_input_release"] == si["tensor_impl"],
         "view failed to retain original C++ base TensorImpl")
    need(lifetime["result_after_input_release"] == expected(source, shape, strides, physical, 2),
         "view data invalid after caller input release")
    need(type(lifetime["input_retained_by_view"]) is bool
         and type(lifetime["input_released_after_view_release"]) is bool, "actual Python weak-reference facts")
    return "success"


def self_test():
    examples = [
        ([], [], [], ([], [])), ([], [], [2, 1, 3], ([2, 1, 3], [0, 0, 0])),
        ([0], [7], [1, 0], ([1, 0], [0, 7])),
        ([1, 1], [7, 9], [1, 3, 1], ([1, 3, 1], [0, 0, 9])),
        ([1, 2], [99, 3], [1, 1, 2], ([1, 1, 2], [99, 99, 3])),
        ([1, 2], [99, 3], [1, 3, 2], ([1, 3, 2], [0, 0, 3])),
        ([2, 1], [5, 11], [-1, 3], ([2, 3], [5, 0])),
        ([1], [7], [0], ([0], [0])), ([0], [7], [-1], ([0], [7])),
        ([1], [(1 << 63) - 1], [1, 1], ([1, 1], [(1 << 63) - 1] * 2)),
        ([1], [7], [-1, 1], None), ([], [], [-1], None), ([2, 1], [1, 7], [2], None),
        ([2], [1], [0], None), ([0], [1], [1], None), ([1], [7], [-2], None),
    ]
    for shape, strides, target, want in examples:
        need(geometry(shape, strides, target) == want, "source-rule edge self-test")
    scalar = dict(dtype=5, shape=[], strides=[], offset=1, physical_hex="0080357e003c")
    need(expected(scalar, [3], [0])["logical_hex"] == "357e" * 3, "raw NaN repetition")
    need(filled(bytes.fromhex(scalar["physical_hex"]), scalar, [3], [0], 1).hex() == "0080003c003c",
         "overlapping fill touches only addressed Storage")
    return dict(status="PASS_SOURCE_RULE_SELF_TEST", examples=18, torch_executed=False, native_executed=False)



def review(path):
    path = path.resolve(strict=True)
    report = json.loads(path.with_name("report.json").read_bytes())
    need(report["schema"] == "heptatorch.rankn-expand225.reference.v1"
         and report["status"] == "PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE"
         and report["torch_executed"] is True and report["native_executed"] is False, "completed actual reference receipt")
    need(identity(path) == report["observations"], "whole observation identity")
    need(report["wheel_before"] == report["wheel_after"] == WHEEL, "original official wheel")
    need(report["sources_before"] == report["sources_after"], "source bindings unchanged")
    repository = Path(__file__).resolve().parents[2]
    sources = {"tests/capacity2409_retained_triangle_v1/expand_reference.py", "tests/capacity2409_retained_triangle_v1/expand_review.py",
               "tools/current_runtime/rankn_clone_common_v1/upstream/ExpandUtils.cpp",
               "compatibility/pytorch-oracle-lock.json", "compatibility/pytorch-official-wheel-members.json"}
    need(set(report["sources_before"]) == sources, "complete source binding population")
    for name, expected_identity in report["sources_before"].items():
        need(identity(repository / name) == expected_identity, "actual source binding: " + name)
    process = report["process"]
    need(process["torch_version"] == "2.15.0+cpu"
         and process["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed Torch build")
    need(process["python_version"].startswith("3.12.")
         and process["script"] == report["sources_before"]["tests/capacity2409_retained_triangle_v1/expand_reference.py"],
         "actual interpreter/script")
    need(process["platform"] == dict(system="linux", machine="x86_64")
         and process["flags"] == dict(isolated=1, ignore_environment=1, no_user_site=1, dont_write_bytecode=1, optimize=0),
         "isolated reference process")
    names = {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"}
    need(set(report["artifacts"]) == names, "complete custody artifacts")
    for name, recorded in report["artifacts"].items():
        need(identity(path.with_name(name)) == recorded, "whole custody artifact")
    before = json.loads(path.with_name("installed-before.json").read_bytes())
    after = json.loads(path.with_name("installed-after.json").read_bytes())
    need(before == after and before["count"] == len(before["members"]) == report["immutable_installed_members"] == 12567,
         "unchanged complete immutable installation")
    anchor_path = repository / "compatibility/pytorch-official-wheel-members.json"
    need(identity(anchor_path)["sha256"] == ANCHOR, "independent fixed member anchor")
    anchor = json.loads(anchor_path.read_bytes())
    members = {name: {k: row[k] for k in ("bytes", "sha256")} for name, row in anchor["members"].items()
               if row["kind"] == "file" and name != anchor["captured_core_members"]["original-wheel-RECORD"]}
    need(before["members"] == members, "every installed immutable member equals original wheel")
    for name in ("maps-before.txt", "maps-after.txt"):
        need(str(Path(before["root"]) / "torch/lib/libtorch_cpu.so") in path.with_name(name).read_text(),
             "actual pinned shared library mapping")
    counts = {"1": {"success": 0, "error": 0}, "2": {"success": 0, "error": 0}}
    recipes, ids, dtypes, ranks = [], set(), set(), set()
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            need(row["id"] not in ids, "unique case id")
            ids.add(row["id"])
            try:
                outcome = review_row(row)
            except Exception as exc:
                raise ValueError(row["id"] + ": " + str(exc)) from exc
            counts[str(row["action"])][outcome] += 1
            dtypes.add(row["input"]["dtype"])
            ranks.add(len(row["input"]["shape"]))
            recipes.append({k: row[k] for k in ("id", "input", "action", "other" if row["action"] == 2 else "sizes")})
    need(len(recipes) == report["count"] == report["planned_count"] == 3836
         and digest(recipes) == report["population_sha256"] == POPULATION, "complete frozen population")
    need(counts == report["counts"] == COUNTS and dtypes == set(WIDTH) and ranks == set(range(65)), "coverage census")
    return dict(status="PASS_EXPAND_REFERENCE_GEOMETRY_REVIEW", count=len(recipes), counts=counts,
                population_sha256=POPULATION, ranks=sorted(ranks), dtypes=sorted(dtypes),
                actual_reference_torch_executed=True, reviewer_torch_executed=False, native_executed=False,
                reviewed="geometry/raw bits/Storage alias/shared Version/C++ base retention/full immutable installation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--reference", type=Path)
    group.add_argument("--self-test", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = self_test() if args.self_test else review(args.reference)
    raw = json.dumps(result, sort_keys=True, separators=(",", ":"))
    if args.output is not None:
        with args.output.open("x") as stream:
            stream.write(raw + "\n")
    print(raw)


if __name__ == "__main__":
    main()

