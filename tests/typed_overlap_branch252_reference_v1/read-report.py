#!/usr/bin/env python3
"""Read all branch252 observations without importing Torch or running native code."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import re
import stat
import sys
import traceback
from pathlib import Path

PRODUCER = (22830, "b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1")
POPULATION = (531885, "2f1c89d91b091cb3502bd69759d23ce38171c588e77f1761f2cde90c8216a016")
WHEEL_SHA = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
TARGETS = ["leaf", "branch0-clone0", "branch0-clone1", "branch1-clone0", "branch1-clone1"]
PRESENCE = [[True, True, True, False, False], [True] * 5, [True, True, True, False, False]]
FINITE = {5: [0x3c00, 0xc000, 0x4300, 0x3400], 6: [0x3f80, 0xc000, 0x4060, 0x3e80]}
PATTERNS = {
    5: {"positive_integers": [0x3c00, 0x4000, 0x4200, 0x4400],
        "mixed_special": [0x7e01, 0xfe02, 0x7c01, 0xfc02, 0x7c00, 0xfc00, 0, 0x8000,
                          1, 0x8001, 0x03ff, 0x83ff, 0x3c00, 0xbc00, 0x3555, 0xb555],
        "signed_zero": [0, 0x8000]},
    6: {"positive_integers": [0x3f80, 0x4000, 0x4040, 0x4080],
        "mixed_special": [0x7fc1, 0xffc2, 0x7f81, 0xff82, 0x7f80, 0xff80, 0, 0x8000,
                          1, 0x8001, 0x007f, 0x807f, 0x3f80, 0xbf80, 0x3eab, 0xbeab],
        "signed_zero": [0, 0x8000]},
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def uint(value):
    return type(value) is int and value >= 0


def stable(path, pin=None):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical input")
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "single regular original")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(a, n) == getattr(b, n) for n in fields), "stable whole input")
    if pin is not None:
        need((a.st_size, digest) == pin, "fixed whole bytes and SHA256")
    return {"bytes": a.st_size, "sha256": digest,
            "physical": {n: getattr(a, n) for n in fields}}


def read_json(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def canonical(shape):
    out, extent = [], 1
    for size in reversed(shape):
        out.insert(0, extent)
        extent *= max(size, 1)
    return out


def addresses(shape, stride, offset):
    return [offset + sum(i * s for i, s in zip(c, stride))
            for c in itertools.product(*(range(n) for n in shape))]


def tensor(value, wanted_shape=None):
    keys = {"shape", "stride", "storage_offset", "storage_bytes", "version", "words", "physical_words"}
    need(type(value) is dict and set(value) == keys, "complete tensor observation fields")
    shape, stride = value["shape"], value["stride"]
    need(type(shape) is list and type(stride) is list and len(shape) == len(stride) <= 64
         and all(uint(n) for n in shape + stride), "whole nonnegative geometry")
    need(wanted_shape is None or shape == wanted_shape, "exact target shape")
    need(uint(value["storage_offset"]) and uint(value["storage_bytes"])
         and value["storage_bytes"] % 2 == 0 and uint(value["version"]), "storage and Version")
    logical, physical = value["words"], value["physical_words"]
    need(type(logical) is list and type(physical) is list
         and len(logical) == math.prod(shape) and len(physical) * 2 == value["storage_bytes"],
         "all logical and physical words")
    need(all(uint(w) and w < 65536 for w in logical + physical), "exact 16-bit words")
    offsets = addresses(shape, stride, value["storage_offset"])
    need(all(0 <= p < len(physical) for p in offsets)
         and logical == [physical[p] for p in offsets], "complete physical to logical mapping")
    return value


def gradient(value, shape):
    tensor(value, shape)
    need(value["stride"] == canonical(shape) and value["storage_offset"] == 0
         and value["storage_bytes"] == 2 * math.prod(shape), "original full gradient layout")


def equivalence(matrix, size, label):
    need(type(matrix) is list and len(matrix) == size
         and all(type(row) is list and len(row) == size
                 and all(type(v) is bool for v in row) for row in matrix), label + " whole matrix")
    for i in range(size):
        need(matrix[i][i], label + " reflexivity")
        for j in range(size):
            need(matrix[i][j] == matrix[j][i], label + " symmetry")
            if matrix[i][j]:
                need(matrix[i] == matrix[j], label + " transitivity")


def identities(values, tensors, pointers, storage, label):
    n = len(values)
    for matrix, name in ((tensors, "Tensor"), (pointers, "data_ptr"), (storage, "StorageImpl")):
        equivalence(matrix, n, label + name)
    for i, value in enumerate(values):
        tensor(value)
        for j, other in enumerate(values):
            if tensors[i][j]:
                need(value == other and storage[i][j], "identical Tensor observation and StorageImpl")
            if storage[i][j]:
                need(pointers[i][j] and value["storage_bytes"] == other["storage_bytes"]
                     and value["physical_words"] == other["physical_words"],
                     "shared StorageImpl has complete identical payload")
            if value["storage_bytes"] and other["storage_bytes"]:
                need(pointers[i][j] == storage[i][j], "live nonempty data_ptr/StorageImpl identities")
    return {"same_tensor_identity": tensors, "same_storage_identity": pointers,
            "same_storage_cdata_identity": storage}


def nullable(values, presence, shapes):
    need(type(values) is list and len(values) == 5
         and [v is not None for v in values] == presence, "all five exact None/present states")
    for value, shape in zip(values, shapes):
        if value is not None:
            gradient(value, shape)


def input_identities(row):
    names = ("input_same_tensor_identity_before", "input_same_tensor_identity_after",
             "input_storage_cdata_identity_before", "input_storage_cdata_identity_after")
    for name in names:
        equivalence(row[name], 7, name)
    t, after_t, s, after_s = (row[name] for name in names)
    need(t == after_t and s == after_s, "all input Tensor/StorageImpl relations unchanged")
    need(t == [[i == j for j in range(7)] for i in range(7)]
         and s == [[(i < 3 and j < 3) or i == j for j in range(7)] for i in range(7)],
         "distinct inputs, two shared views, four independently stored clones")
    return {name: row[name] for name in names}

def check_case(row, plan):
    need(row["id"] == plan["id"] and row["dtype"] == plan["dtype"]
         and row["layout"] == plan["leaf"] and row["pattern"] == plan["pattern"], "exact case")
    need(row["view_pair"] == {"pair_index": plan["pair_index"], "view_indices": plan["view_indices"],
                             "views": plan["views"]}
         and row["route"] == "branched_direct_view", "exact original view pair")
    leaf, relative = plan["leaf"], plan["leaf_relative_addresses"]
    shape, extent, capacity = leaf["shape"], plan["leaf_extent"], plan["original_leaf_capacity_words"]
    need(row["size"] == len(relative) and row["physical_extent"] == extent
         and row["original_leaf_capacity_words"] == capacity
         and row["all_relative_physical_addresses"] == relative
         and row["exact_integer_physical_multiplicities"] == [relative.count(i) for i in range(extent)]
         and row["all_absolute_view_addresses"] == plan["views_absolute_addresses"],
         "full original addresses, physical multiplicities and capacity")
    view_shapes = [v["shape"] for v in plan["views"]]
    view_counts = [math.prod(s) for s in view_shapes]
    need(row["view_sizes"] == view_counts and row["target_names"] == TARGETS
         and row["branch_sequence"] == [0, 1, 0]
         and row["view_metadata_equal"] is plan["view_metadata_equal"], "all view/target roles")
    original_physical = [0x3555] * capacity
    for offset in set(relative):
        original_physical[1 + offset] = FINITE[plan["dtype"]][offset % 4]
    tensor(row["leaf"], shape)
    need(row["leaf"]["stride"] == leaf["stride"] and row["leaf"]["storage_offset"] == 1
         and row["leaf"]["physical_words"] == original_physical, "complete original leaf")
    need(len(row["views"]) == 2 and len(row["clones"]) == 4, "all input views and clones")
    for branch, view in enumerate(plan["views"]):
        observed = tensor(row["views"][branch], view["shape"])
        need(observed["stride"] == view["stride"] and observed["storage_offset"] == view["offset"]
             and observed["physical_words"] == original_physical, "complete shared view storage")
        for clone in row["clones"][2 * branch:2 * branch + 2]:
            tensor(clone, view["shape"])
            offsets = addresses(view["shape"], clone["stride"], 0)
            need(clone["storage_offset"] == 0 and clone["storage_bytes"] == 2 * view_counts[branch]
                 and sorted(offsets) == list(range(view_counts[branch]))
                 and clone["words"] == observed["words"], "full actual preserve-format dense clone")
    input_matrices = input_identities(row)
    shapes = [shape, view_shapes[0], view_shapes[0], view_shapes[1], view_shapes[1]]
    need(len(row["steps"]) == 3 and row["actual_target_hook_counts"] == [3, 2, 2, 1, 1]
         and len(row["actual_incoming_by_target"]) == 5, "all steps and target hooks")
    incoming = row["actual_incoming_by_target"]
    need([len(items) for items in incoming] == [3, 2, 2, 1, 1]
         and row["actual_incoming"] == incoming[0], "all hook sequences preserved")
    for target, items in enumerate(incoming):
        for item in items:
            tensor(item, shapes[target])
    labels, hooks, snapshots, seeds = [], [0] * 5, [], []
    previous = None
    for index, (step, planned) in enumerate(zip(row["steps"], plan["steps"])):
        branch, selected = planned["branch_index"], planned["visited_targets"]
        other = [1 + 2 * (1 - branch), 2 + 2 * (1 - branch)]
        need(step["index"] == index and step["branch_index"] == branch
             and step["visited_targets"] == selected and step["unvisited_targets"] == other
             and step["target_hook_deltas"] == planned["hook_deltas"], "exact selected branch")
        nullable(step["gradients_before"], [False] * 5 if index in (0, 2) else PRESENCE[0], shapes)
        if index == 1:
            need(step["gradients_before"] == previous["gradients"], "all prior gradients before next backward")
        need(step["gradient_presence"] == PRESENCE[index], "actual presence pattern")
        nullable(step["gradients"], PRESENCE[index], shapes)
        need(step["leaf"] == step["gradients"][0] and step["clones"] == step["gradients"][1:],
             "all gradient convenience fields preserved")
        need(step["unvisited_branch_unchanged"] is True
             and all(step["gradients"][i] == step["gradients_before"][i] for i in other),
             "unvisited branch None/data/geometry/Version unchanged")
        pattern = PATTERNS[plan["dtype"]][plan["pattern"]]
        bits = [pattern[(i + planned["rotation"]) % len(pattern)]
                for i in range(math.prod(planned["seed_shape"]))]
        physical = [0x3555] * planned["seed_capacity_words"]
        for offset, word in zip(planned["seed_addresses"], bits):
            physical[offset] = word
        seed = tensor(step["seed"], planned["seed_shape"])
        need(seed["stride"] == planned["seed_stride"] and seed["storage_offset"] == planned["seed_offset"]
             and seed["words"] == bits == step["seed_words"] and seed["physical_words"] == physical,
             "whole original holey seed, rotation and physical canaries")
        seeds.append(seed)
        need(type(step["target_incoming"]) is list and len(step["target_incoming"]) == 5,
             "all five nullable hook observations")
        for target in range(5):
            if target in selected:
                actual = incoming[target][hooks[target]]
                hooks[target] += 1
                need(step["target_incoming"][target] == actual, "all actual incoming observations in order")
            else:
                need(step["target_incoming"][target] is None, "no invented unvisited hook")
        need(step["incoming"] == step["target_incoming"][0], "original leaf incoming preserved")
        for target, value in enumerate(step["gradients"]):
            if value is not None:
                labels.append({"step": index, "target_index": target, "target": TARGETS[target]})
        need(step["held_labels"] == labels and len(step["held"]) == planned["held_observations_so_far"]
             and step["held"][-sum(PRESENCE[index]):] == [v for v in step["gradients"] if v is not None],
             "every actual held gradient and repeated label retained")
        mats = identities(step["held"], step["same_tensor_identity"], step["same_storage_identity"],
                          step["same_storage_cdata_identity"], "step%d" % index)
        if previous is not None:
            n = len(previous["held"])
            need([r[:n] for r in mats["same_tensor_identity"][:n]] == previous["same_tensor_identity"],
                 "previously held Tensor object identities remain the same")
        if index == 1:
            for target in other:
                old = next(i for i, label in enumerate(labels) if label["step"] == 0 and label["target_index"] == target)
                new = next(i for i, label in enumerate(labels) if label["step"] == 1 and label["target_index"] == target)
                need(mats["same_tensor_identity"][old][new], "unvisited existing grad is the exact held Tensor")
            need(step.get("cleared") is True and step["gradients_after_clear"] == [None] * 5
                 and step["held_after_clear"] == step["held"], "clear all5 preserves all held words and Versions")
        else:
            need(all(key not in step for key in ("cleared", "gradients_after_clear", "held_after_clear")),
                 "clear occurs only after step1")
        if index == 2:
            n = len(previous["held_after_clear"])
            need(step["held"][:n] == previous["held_after_clear"], "new grads after clear do not change old holdings")
        snapshots.append({"step": index, "gradient_presence": step["gradient_presence"],
                          "gradients_before_presence": [v is not None for v in step["gradients_before"]],
                          "held_labels": step["held_labels"], "held_versions": [v["version"] for v in step["held"]],
                          "target_hook_deltas": step["target_hook_deltas"],
                          "gradients_after_clear": step.get("gradients_after_clear"), **mats})
        previous = step
    need(hooks == [3, 2, 2, 1, 1] and labels == row["held_labels_final"] and len(labels) == 11,
         "all incoming and all eleven holdings consumed")
    need(row["held_final"] == previous["held"] and row["gradients_final"] == previous["gradients"],
         "final full values, nullable targets and Versions")
    final = identities(row["held_final"], row["held_final_same_tensor_identity"],
                       row["held_final_same_storage_identity"], row["held_final_same_storage_cdata_identity"], "final")
    need(all(final[name] == previous[name] for name in final), "all final identity matrices equal last observations")
    need(row["leaf_after"] == row["leaf"] and row["views_after"] == row["views"]
         and row["clones_after"] == row["clones"] and row["seeds_after"] == seeds
         and row["inputs_unchanged"] is True, "every original physical input and Version unchanged")
    return {"id": row["id"], "dtype": row["dtype"], "pattern": row["pattern"],
            "view_metadata_equal": row["view_metadata_equal"], "inputs": input_matrices, "steps": snapshots,
            "final_held_labels": labels, "final_gradient_presence": [v is not None for v in row["gradients_final"]],
            "final_held_versions": [v["version"] for v in row["held_final"]], "final_identity_matrices": final}

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "source-only reader -I -S -B")
    parser = argparse.ArgumentParser()
    for name in ("report", "producer", "population", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--expected-report-bytes", required=True, type=int)
    parser.add_argument("--expected-report-sha256", required=True)
    args = parser.parse_args()
    need(args.output.is_absolute() and not args.output.exists(), "new independent readback directory")
    need(args.expected_report_bytes > 0
         and re.fullmatch("[0-9a-f]{64}", args.expected_report_sha256),
         "explicit actual whole report pin, no placeholder")
    args.output.mkdir()
    result = {"schema": "heptatorch.branch252.complete-observation-reader.v1", "status": "FAIL",
              "Torch_executed": False, "HIA_executed": False, "native_executed": False,
              "candidate2962_qualified": False, "physical_current_environment_revalidated": False,
              "outer_process_receipt_verified": False, "actual_execution_qualification_granted": False}
    try:
        report_pin = (args.expected_report_bytes, args.expected_report_sha256)
        inputs = {str(args.report): stable(args.report, report_pin),
                  str(args.producer): stable(args.producer, PRODUCER),
                  str(args.population): stable(args.population, POPULATION)}
        report, population = read_json(args.report), read_json(args.population)
        need(report["schema"] == "heptatorch.reference-only.typed-overlap-branch252.v1"
             and report["status"] == "PASS_FIXED_TORCH_TYPED_OVERLAP_BRANCH252_OBSERVATIONS_ONLY"
             and report.get("error") is None, "complete reference report status")
        for key in ("native_HIA_executed", "original_special4_executed", "numerical_qualification_granted",
                    "full_pytorch_rewrite_complete", "entire_reference_environment_qualification_claimed",
                    "original_overlap108_executed", "original_overlap108_replaced", "candidate2954_qualified",
                    "original_viewbounds216_executed", "original_viewbounds216_replaced", "candidate2960_qualified",
                    "original_prefix84_executed", "original_prefix84_replaced", "candidate2962_qualified",
                    "original_dual168_executed", "original_dual168_replaced"):
            need(report[key] is False, "preserve reference-only scope " + key)
        need(report["cases_count"] == 252 and report["backward_calls"] == 756
             and report["casts_count"] == 0 and report["casts"] == []
             and report["shared_leaf_branch_count"] == 2
             and report["backward_branch_sequence"] == [0, 1, 0], "whole planned population")
        ref = report["reference"]
        need(ref["version"] == "2.15.0+cpu"
             and ref["git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and ref["cpu_capability"] == "AVX2" and ref["threads"] == ref["interop_threads"] == 1
             and ref["python"][:2] == [3, 12], "reported fixed Torch/backend/threads/Python")
        need(ref["executable"] == "/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix/bin/python3.12"
             and ref["wheel"]["bytes"] == 209530490 and ref["wheel"]["sha256"] == WHEEL_SHA,
             "reported original interpreter and entire wheel")
        root = ref["torch_root"]
        need(root.startswith("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix/")
             and root.endswith("/torch"), "loaded package in fixed prefix")
        cores = report["selected_complete_core_files"]
        need(type(cores) is dict and len(cores) == 7
             and report["selected_core_files_verified_against_wheel"] is True
             and report["all_recorded_inputs_unchanged"] is True, "all7 original full core members")
        members = set()
        for path, record in cores.items():
            need(path.startswith(root + "/") and record["member"] == "torch/" + path[len(root) + 1:]
                 and re.fullmatch("[0-9a-f]{64}", record["sha256"])
                 and uint(record["bytes"]) and record["bytes"] > 0
                 and uint(record["zip_crc32"]) and type(record["physical"]) is dict,
                 "complete loaded core identity")
            members.add(record["member"])
        fixed_members = {"torch/__init__.py", "torch/_tensor.py", "torch/autograd/__init__.py",
                         "torch/lib/libtorch_cpu.so", "torch/lib/libc10.so", "torch/lib/libtorch_python.so"}
        extension = members - fixed_members
        need(fixed_members <= members and len(extension) == 1
             and re.fullmatch(r"torch/_C\.cpython-312-[A-Za-z0-9_-]+\.so", next(iter(extension))),
             "exact seven core member roles")
        equalities = {"all_actual_seed_leaf_and_clone_storage_unchanged", "all_three_backwards_captured",
                      "all_five_gradient_targets_observed", "all_unvisited_branches_unchanged",
                      "all_branch_hook_counts_exact", "all_eleven_gradient_holdings_captured"}
        need(set(report["equalities"]) == equalities
             and all(v is True for v in report["equalities"].values()), "all producer assertions retained")
        plans, rows = population["cases"], report["cases"]
        need(len(plans) == len(rows) == 252
             and [row["id"] for row in rows] == [plan["id"] for plan in plans]
             and len({row["id"] for row in rows}) == 252, "all252 ordered exact cases")
        census = []
        path = args.output / "complete-identity-observations.jsonl.gz"
        with path.open("xb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as stream:
                for row, plan in zip(rows, plans):
                    observed = check_case(row, plan)
                    encoded = (json.dumps(observed, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
                    stream.write(encoded)
                    census.append({"id": row["id"], "bytes": len(encoded),
                                   "sha256": hashlib.sha256(encoded).hexdigest(),
                                   "backwards": 3, "target_observations": 15, "held_observations": 11,
                                   "hook_counts": row["actual_target_hook_counts"],
                                   "metadata_coincidence": row["view_metadata_equal"]})
        with gzip.open(path, "rb") as stream:
            for expected in census:
                raw = stream.readline()
                need(len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"]
                     and json.loads(raw)["id"] == expected["id"], "all252 whole identity rows read back")
            need(stream.read() == b"", "complete gzip CRC and EOF")
        need(sum(row["metadata_coincidence"] for row in census) == 6 and "torch" not in sys.modules,
             "all6 coincident families retained; no Torch execution")
        for path_string, before in inputs.items():
            need(stable(Path(path_string)) == before, "all original input bytes and physical identities unchanged")
        result.update(status="PASS_ALL252_COMPLETE_REFERENCE_OBSERVATIONS_AND_IDENTITIES_READBACK_ONLY",
                      cases=252,backward_observations=756,nullable_target_observations=3780,
                      held_observations=2772,hook_observations=2268,inputs=inputs,cases_census=census,
                      identity_observations=stable(path),all_original_report_bytes_unchanged=True,
                      all_None_states_and_identity_matrices_preserved=True,original_reference_scope_only=True)
    except BaseException:
        result["error"] = traceback.format_exc()
    encoded = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with (args.output / "report.json").open("xb") as stream:
        stream.write(encoded)
    need((args.output / "report.json").read_bytes() == encoded, "entire reader result")
    print(json.dumps({key: result.get(key) for key in ("status", "cases", "backward_observations", "error")},
                     sort_keys=True), flush=True)
    return 0 if result["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
