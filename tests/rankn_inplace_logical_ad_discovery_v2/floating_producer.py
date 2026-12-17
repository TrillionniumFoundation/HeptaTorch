#!/usr/bin/env python3
"""Fresh four-float in-place observations; no production HIA is changed."""
import argparse
import contextlib
import fcntl
import gc
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

ORIGINAL = Path("/workspace/scratch/d5c0a953b5f8/inplace-not-reference-discovery-v2/producer.py")
ORIGINAL_SHA = "1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd"
original_raw = ORIGINAL.read_bytes()
if hashlib.sha256(original_raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete fixed original observation and physical identity helpers")
old = types.ModuleType("inplace_float_whole_original_observer")
old.__file__ = str(ORIGINAL)
exec(compile(original_raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), old.__dict__)
need, identity, snapshot, tensor_identity = old.need, old.identity, old.snapshot, old.tensor_identity

SPECS = [
    dict(name="f32", dtype=0, width=4, sign=0x80000000, exponent=0x7f800000, mantissa=0x007fffff,
         quiet=0x00400000, minimum_normal=0x00800000, one=0x3f800000, half=0x3f000000),
    dict(name="f64", dtype=4, width=8, sign=0x8000000000000000, exponent=0x7ff0000000000000,
         mantissa=0x000fffffffffffff, quiet=0x0008000000000000, minimum_normal=0x0010000000000000,
         one=0x3ff0000000000000, half=0x3fe0000000000000),
    dict(name="f16", dtype=5, width=2, sign=0x8000, exponent=0x7c00, mantissa=0x03ff,
         quiet=0x0200, minimum_normal=0x0400, one=0x3c00, half=0x3800),
    dict(name="bf16", dtype=6, width=2, sign=0x8000, exponent=0x7f80, mantissa=0x007f,
         quiet=0x0040, minimum_normal=0x0080, one=0x3f80, half=0x3f00),
]


def words(spec):
    s, e, m, q, n, one, half = [spec[k] for k in
        ("sign", "exponent", "mantissa", "quiet", "minimum_normal", "one", "half")]
    values = [0, s, 1, s | 1, m, s | m, n, s | n, one, s | one, half, s | half,
              e - 1, s | (e - 1), e, s | e, e | q, s | e | q, e | 1, s | e | 1]
    if spec["width"] >= 4:
        values += [e | m, s | e | m, one + 1, one - 1, q, s | q]
    return values


def recipe(spec, label, shape, strides, offset, physical, mode="noad", bitwise=False):
    return dict(id=spec["name"] + "-" + label, dtype=spec["dtype"], width=spec["width"],
                shape=shape, strides=strides, offset=offset,
                physical_hex=b"".join(word.to_bytes(spec["width"], "little") for word in physical).hex(),
                mode=mode, operators=["logical_not_", "bitwise_not_"] if bitwise else ["logical_not_"])


def cases():
    geometries = [
        ("transpose", [2, 3], [1, 2], 4),
        ("holes", [3, 2], [5, 2], 1),
        ("equal-stride-overlap", [3, 3], [1, 1], 2),
        ("unequal-stride-overlap", [3, 3], [1, 2], 2),
        ("expanded", [2, 3], [0, 1], 2),
        ("all-zero-stride", [2, 3], [0, 0], 2),
        ("singleton-zero-stride", [1, 3, 1], [0, 1, 0], 2),
        ("empty", [2, 0, 3], [0, 93, 2], 3),
        ("channels-last", [2, 2, 2, 3], [12, 1, 6, 2], 1),
        ("rank16", [1] * 15 + [3], [0] * 15 + [2], 2),
        ("rank64", [1] * 63 + [3], [0] * 63 + [2], 2),
    ]
    output = []
    for spec in SPECS:
        special = words(spec)
        for index, word in enumerate(special):
            physical = [spec["one"], 0, spec["exponent"], word, spec["sign"], 1, spec["half"], spec["one"]]
            output.append(recipe(spec, f"scalar-{index:02}", [], [], 3, physical, bitwise=index == 0))
        for count in (0, 1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65):
            physical = [special[i % len(special)] for i in range(count + 6)]
            output.append(recipe(spec, f"vector-{count}", [count], [1], 3, physical, bitwise=count == 65))
        for name, shape, strides, offset in geometries:
            physical = [special[i % len(special)] for i in range(256)]
            output.append(recipe(spec, "layout-" + name, shape, strides, offset, physical, bitwise=name == "empty"))
        if spec["width"] == 2:
            output.append(recipe(spec, "all-65536-bit-patterns", [65536], [1], 3,
                                 [spec["one"], spec["sign"], spec["exponent"], *range(65536),
                                  spec["half"], 0, spec["one"]]))
        for mode in ("leaf", "nonleaf-neg", "detached-leaf", "leaf-no-grad"):
            for label, shape, strides in (("scalar", [], []), ("holes", [2, 3], [4, 1])):
                physical = [special[i % len(special)] for i in range(64)]
                output.append(recipe(spec, mode + "-" + label, shape, strides, 3, physical, mode=mode))
    need(len(output) == len({row["id"] for row in output}) == 226, "all fixed floating discovery recipes")
    need(sum(len(row["operators"]) for row in output) == 238, "complete operator-row population")
    need(sum(row["mode"] == "noad" for row in output) == 194, "complete noAD population")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated Python with assertions")
    need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64", "fixed interpreter family and machine")
    args.output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (args.output / "producer.py").write_bytes(source)
    (args.output / "original-producer.py").write_bytes(original_raw)
    need(ORIGINAL.read_bytes() == original_raw, "complete original physical observer unchanged")
    recipes = cases()
    (args.output / "cases.json").write_text(json.dumps(recipes, sort_keys=True, indent=2) + "\n")
    args.oracle_lock.parent.mkdir(parents=True, exist_ok=True)
    lock = args.oracle_lock.open("a+b")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(torch.__version__ == old.TORCH_VERSION and torch.version.git_version == old.TORCH_GIT,
         "actual fixed original Torch version and complete git identity")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    dtype_map = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}
    members = [Path(torch.__file__), Path(torch._C.__file__), Path(torch.__file__).parent / "lib/libtorch_cpu.so"]
    loaded_before = {str(path): identity(path) for path in members}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    rows, calls, successes, failures = [], 0, 0, 0
    try:
        with gzip.open(args.output / "observations.jsonl.gz", "wt", encoding="utf-8") as stream:
            for item in recipes:
                for operation in item["operators"]:
                    backing = bytearray.fromhex(item["physical_hex"])
                    base = torch.frombuffer(backing, dtype=dtype_map[item["dtype"]])
                    leaf = None
                    value = torch.as_strided(base, item["shape"], item["strides"], item["offset"])
                    if item["mode"] != "noad":
                        leaf = value.requires_grad_(True)
                        if item["mode"] == "nonleaf-neg":
                            value = leaf.neg()
                        elif item["mode"] == "detached-leaf":
                            value = leaf.detach()
                    alias = value.detach()
                    initial = snapshot(value)
                    initial_identity = tensor_identity(value)
                    alias_identity = tensor_identity(alias)
                    base_identity = tensor_identity(base)
                    initial_leaf = None if leaf is None else snapshot(leaf)
                    leaf_identity = None if leaf is None else tensor_identity(leaf)
                    events = []
                    for iteration in (1, 2):
                        before, alias_before = snapshot(value), snapshot(alias)
                        leaf_before = None if leaf is None else snapshot(leaf)
                        context = torch.no_grad() if item["mode"] == "leaf-no-grad" else contextlib.nullcontext()
                        with context:
                            enabled = torch.is_grad_enabled()
                            calls += 1
                            try:
                                result = getattr(value, operation)()
                            except Exception as error:
                                failures += 1
                                events.append(dict(iteration=iteration, status="error", error_type=type(error).__name__,
                                    message=str(error), before=before, after=snapshot(value),
                                    alias_before=alias_before, alias_after=snapshot(alias),
                                    same_input_identity=tensor_identity(value) == initial_identity,
                                    same_alias_identity=tensor_identity(alias) == alias_identity,
                                    same_base_identity=tensor_identity(base) == base_identity,
                                    grad_enabled_during_call=enabled,
                                    leaf_before=leaf_before, leaf_after=None if leaf is None else snapshot(leaf),
                                    same_leaf_identity=None if leaf is None else tensor_identity(leaf) == leaf_identity))
                            else:
                                successes += 1
                                events.append(dict(iteration=iteration, status="success", before=before,
                                    after=snapshot(value), result=snapshot(result), return_is_self=result is value,
                                    result_identity=tensor_identity(result), alias_before=alias_before,
                                    alias_after=snapshot(alias), same_input_identity=tensor_identity(value) == initial_identity,
                                    same_alias_identity=tensor_identity(alias) == alias_identity,
                                    same_base_identity=tensor_identity(base) == base_identity,
                                    grad_enabled_during_call=enabled,
                                    leaf_before=leaf_before, leaf_after=None if leaf is None else snapshot(leaf),
                                    same_leaf_identity=None if leaf is None else tensor_identity(leaf) == leaf_identity))
                                del result
                    before_release = snapshot(alias)
                    leaf_final = None if leaf is None else snapshot(leaf)
                    del value, base, backing, leaf
                    gc.collect()
                    after_release = snapshot(alias)
                    row = dict(id=item["id"], operator=operation, original_recipe=item, initial=initial,
                        initial_identity=initial_identity, alias_identity=alias_identity, base_identity=base_identity,
                        initial_leaf=initial_leaf, leaf_identity=leaf_identity, leaf_final=leaf_final,
                        events=events, alias_before_parent_release=before_release, alias_after_parent_release=after_release)
                    stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                    rows.append(row)
                    del alias
        loaded_after = {str(path): identity(path) for path in members}
        need(loaded_before == loaded_after and Path(__file__).read_bytes() == source and ORIGINAL.read_bytes() == original_raw,
             "all original physical source and three complete loaded Torch members unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        with gzip.open(args.output / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
            readback = [json.loads(line) for line in stream]
        need(readback == rows and calls == 476 and len(rows) == 238, "every actual operation and complete gzip EOF")
        categories = {}
        for row in rows:
            key = str(row["original_recipe"]["dtype"]) + ":" + row["original_recipe"]["mode"] + ":" + row["operator"]
            counts = categories.setdefault(key, dict(rows=0, successful_calls=0, failed_calls=0))
            counts["rows"] += 1
            for event in row["events"]:
                counts["successful_calls" if event["status"] == "success" else "failed_calls"] += 1
        report = dict(schema="heptatorch.inplace-float-not.actual-discovery.v1",
            status="PASS_COMPLETE_ACTUAL_FLOATING_DISCOVERY_CAPTURE", cases=len(recipes), noad_cases=194,
            observation_rows=len(rows), actual_inplace_Torch_calls=calls, successful_calls=successes, failed_calls=failures,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), python=sys.version, interpreter=sys.executable,
            loaded_members_before=loaded_before, loaded_members_after=loaded_after, categories=categories,
            original_helpers_sha256=ORIGINAL_SHA, outputs={p.name: identity(p) for p in args.output.iterdir() if p.is_file()},
            native_executed=False, production_modified=False, numerical_native_qualification=False,
            full_pytorch_rewrite_complete=False,
            scope="Four floating dtypes, raw special values and every16bit pattern; exact alias/Version/layout/noAD and separate requires_grad boundary observations.")
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "noad_cases", "observation_rows",
              "actual_inplace_Torch_calls", "successful_calls", "failed_calls")}, sort_keys=True))
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(captured_rows=len(rows), actual_calls=calls,
            successful_calls=successes, failed_calls=failures, traceback=traceback.format_exc()), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()

