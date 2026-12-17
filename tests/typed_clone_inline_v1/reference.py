#!/usr/bin/env python3
"""Fresh pinned Torch observations for scalar and rank 1..4 typed clone lifecycle."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def cases():
    result = []
    for dtype in (5, 6):
        for rank in range(5):
            for depth in (1, 2, 3):
                for hidden in (False, True):
                    result.append(dict(id=f"d{dtype}-r{rank}-depth{depth}-hidden{int(hidden)}",
                        dtype=dtype, rank=rank, depth=depth, hide_ancestors=hidden,
                        mode=int(hidden), shape=[] if rank == 0 else [4] if rank == 1 else [1] * (rank - 2) + [2, 2]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    lock = ROOT / "build/strict-oracle.lock"
    lock.parent.mkdir(exist_ok=True)
    with lock.open("a+b") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        path = ROOT / "tests/rankn_float_unary_v1/reference_identity.py"
        spec = importlib.util.spec_from_file_location("inline60_fixed_torch_identity", path)
        fixed = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fixed)
        wheel = {"members": {name: {"bytes": size, "sha256": sha}
                            for name, (size, sha) in fixed.MEMBERS.items()}}
        before = fixed.loaded_members(torch, wheel)
        def raw(tensor):
            return bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
        def gradients(leaf, clones):
            return dict(leaf=None if leaf.grad is None else value(leaf.grad),
                        clones=[None if tensor.grad is None else value(tensor.grad) for tensor in clones])
        def value(tensor):
            return dict(hex=raw(tensor), version=int(tensor._version))
        observations = []
        for row in cases():
            dtype = {5: torch.float16, 6: torch.bfloat16}[row["dtype"]]
            leaf = torch.tensor([1, -2, 3.5, 0.25][:1 if row["rank"] == 0 else 4], dtype=dtype).reshape(row["shape"]).clone().requires_grad_()
            seeds = [torch.tensor(values[:1 if row["rank"] == 0 else 4], dtype=dtype).reshape(row["shape"]) for values in (
                [0.333251953125, -2.03125, 16.125, 2.0 ** -14],
                [0.66650390625, 2.125, -16.0, -(2.0 ** -15)],
                [-1.0, 0.001953125, 0.03125, 2.0 ** -16])]
            seed_before = [raw(tensor) for tensor in seeds]
            clones = []
            current = leaf
            for unused in range(row["depth"]):
                current = current.clone(memory_format=torch.contiguous_format if row["mode"] else torch.preserve_format)
                current.retain_grad()
                clones.append(current)
            item = dict(case=row, leaf=raw(leaf), seeds=seed_before, steps=[])
            published_clone = published_leaf = None
            for index, seed in enumerate(seeds):
                current.backward(seed, retain_graph=index != 1)
                item["steps"].append(gradients(leaf, clones))
                if index == 0:
                    published_clone = clones[-1].grad
                    if not row["hide_ancestors"]:
                        published_leaf = leaf.grad
                if index == 1:
                    item["old_clone_after_second"] = value(published_clone)
                    item["old_leaf_after_second"] = None if published_leaf is None else value(published_leaf)
                    clones[-1].grad = None
                    if not row["hide_ancestors"]:
                        leaf.grad = None
                    item["after_clear"] = gradients(leaf, clones)
            item["old_clone_final"] = value(published_clone)
            item["old_leaf_final"] = None if published_leaf is None else value(published_leaf)
            item["seed_unchanged"] = [raw(tensor) for tensor in seeds] == seed_before
            assert item["seed_unchanged"]
            observations.append(item)
        after = fixed.loaded_members(torch, wheel)
        assert after == before
    report = dict(status="PASS_FRESH_PINNED_TORCH_TYPED_INLINE60", cases=len(observations),
        backward_calls=len(observations) * 3, torch_version=str(torch.__version__),
        torch_git=torch.version.git_version, cpu_capability=torch.backends.cpu.get_cpu_capability(),
        threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
        loaded_members_before=before, loaded_members_after=after, observations=observations,
        actual_Torch_executed=True, native_executed=False,
        pid=os.getpid(), interpreter=str(Path(sys.executable).resolve()),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        released_native_ancestors_retained_as_reference_objects_for_gradient_observation=True,
        original_desktop48_capture_claimed=False)
    assert report["cases"] == 60 and report["threads"] == report["interop_threads"] == 1
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "backward_calls",
                                                  "torch_version", "actual_Torch_executed")}))


if __name__ == "__main__":
    main()

