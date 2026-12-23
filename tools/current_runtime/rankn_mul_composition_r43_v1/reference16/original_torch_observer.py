#!/usr/bin/env python3
"""Measure independent-storage mutation effects without preassigning outcomes on actual Torch."""
import argparse
import fcntl
import gc
import time
import weakref
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import sys
import types

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = encoded(value)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete output readback")
    return pin(raw)


class TorchBackend:
    def __init__(self, torch):
        self.torch = torch
        self.released_parents = []

    def tensor(self, values, shape, tracked):
        return self.torch.tensor(values, dtype=self.torch.float64,
                                 device="cpu").reshape(shape).requires_grad_(tracked)

    def as_strided(self, tensor, shape, strides, offset):
        return tensor.as_strided(shape, strides, offset)

    def multiply(self, left, right):
        return left * right

    def retain_grad(self, tensor):
        tensor.retain_grad()

    def release_parent(self, tensor):
        self.released_parents.append(weakref.ref(tensor))
        return {"operation": "drop Python seed-parent wrapper reference",
                "native_public_handle_release_is_not_a_Torch_API": True}

    def no_grad_fill(self, tensor, value):
        with self.torch.no_grad():
            tensor.fill_(value)

    def clear_grad(self, tensor):
        tensor.grad = None

    def grad(self, tensor):
        return tensor.grad

    def backward(self, tensor, seed, retain):
        tensor.backward(seed, retain_graph=retain)

    def storage_key(self, tensor):
        return None if tensor is None else int(tensor.untyped_storage().data_ptr())

    def describe(self, tensor):
        if tensor is None:
            return None
        logical = tensor.detach().contiguous().reshape(-1).view(self.torch.uint8)
        storage = tensor.untyped_storage()
        physical = self.torch.empty(0, dtype=self.torch.uint8).set_(
            storage, 0, (storage.nbytes(),), (1,))
        return {"logical_hex": bytes(logical.tolist()).hex(),
                "storage_hex": bytes(physical.tolist()).hex(),
                "shape": list(tensor.shape), "strides": list(tensor.stride()),
                "version": int(tensor._version),
                "dtype": str(tensor.dtype).removeprefix("torch."),
                "device": str(tensor.device), "layout": str(tensor.layout),
                "contiguous": bool(tensor.is_contiguous()),
                "requires_grad": bool(tensor.requires_grad),
                "is_leaf": bool(tensor.is_leaf),
                "grad_fn": None if tensor.grad_fn is None else tensor.grad_fn.name(),
                "storage_offset_elements": int(tensor.storage_offset()),
                "storage_offset_bytes": int(tensor.storage_offset() * tensor.element_size()),
                "storage_bytes": int(storage.nbytes())}

    def snapshot(self, tensor):
        if tensor is None:
            return None
        return {**self.describe(tensor), "python_object_id": id(tensor),
                "storage_key": self.storage_key(tensor),
                "tensor_data_ptr": int(tensor.data_ptr()),
                "grad_fn": None if tensor.grad_fn is None else type(tensor.grad_fn).__name__}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site
         and not sys.flags.optimize, "actual isolated site-enabled Torch, -I -B")
    watch = {}

    def read(path, expected=None):
        path = Path(path)
        need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
             "direct absolute input")
        with path.open("rb") as stream:
            first = os.fstat(stream.fileno())
            raw = stream.read()
            last = os.fstat(stream.fileno())
        physical = {key: str(getattr(last, key)) for key in FIELDS}
        need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1
             and {key: str(getattr(first, key)) for key in FIELDS} == physical
             and physical == {key: str(getattr(path.lstat(), key)) for key in FIELDS},
             "stable complete input")
        record = {**pin(raw), "physical": physical}
        if expected is not None:
            need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")},
                 "fixed input bytes")
        if str(path) in watch:
            need(watch[str(path)] == record, "all input bytes and nine fields unchanged")
        watch[str(path)] = record
        return raw

    request = json.loads(read(args.request))
    here = Path(__file__).resolve().parent
    for name, expected in request["sources"].items():
        read(here / name, expected)
    plan = json.loads(read(here / "plan.json", request["sources"]["plan.json"]))
    kinds = ('contiguous-mask01-cold-tracked_self', 'contiguous-mask01-cold-untracked_other', 'contiguous-mask01-warm-tracked_self', 'contiguous-mask01-warm-untracked_other', 'contiguous-mask10-cold-tracked_self', 'contiguous-mask10-cold-untracked_other', 'contiguous-mask10-warm-tracked_self', 'contiguous-mask10-warm-untracked_other', 'permuted-mask01-cold-tracked_self', 'permuted-mask01-cold-untracked_other', 'permuted-mask01-warm-tracked_self', 'permuted-mask01-warm-untracked_other', 'permuted-mask10-cold-tracked_self', 'permuted-mask10-cold-untracked_other', 'permuted-mask10-warm-tracked_self', 'permuted-mask10-warm-untracked_other')
    need(len(plan) == 32 and {(row["rank"],row["kind"]) for row in plan} ==
         {(rank,kind) for rank in (5,64) for kind in kinds},
         "complete independent SavedVariable-versus-gradient-edge32 population")
    observer = types.ModuleType("mixed_value_edge32_observer")
    observer.__file__ = str(here / "observe.py")
    exec(compile(read(here / "observe.py", request["sources"]["observe.py"]),
                 observer.__file__, "exec"), observer.__dict__)
    for expected in request["modules"].values():
        read(expected["path"], expected)
    lock_path = Path(request["oracle_lock"])
    read(lock_path)
    lock_stream = lock_path.open("rb")
    lock_start = time.monotonic()
    fcntl.flock(lock_stream.fileno(), fcntl.LOCK_EX)
    lock_wait = time.monotonic() - lock_start
    torch = importlib.import_module("torch")
    need(str(Path(torch.__file__).resolve()) == request["modules"]["torch"]["path"]
         and str(Path(torch._C.__file__).resolve()) == request["modules"]["torch_C"]["path"],
         "pinned actual Torch imports")
    need(torch.__version__ == request["torch_version"]
         and torch.version.git_version == request["torch_git_version"], "pinned actual Torch build")
    output = args.output
    need(output.is_absolute() and not output.exists() and output.parent.is_dir(),
         "fresh absolute output")
    output.mkdir(mode=0o700)
    save(output / "request.json", request)
    save(output / "plan.json", plan)
    save(output / "inputs-before.json", watch)
    backend = TorchBackend(torch)
    rows = []
    for case in plan:
        row = {"id": case["id"], "case": case, "status": "FAIL"}
        try:
            observation, details = observer.observe_case(backend, case)
            row.update(observation=observation, details=details)
            need(len(observation["attempts"]) == 2 and len(observation["backwards"]) == int(case["phase"] == "warm"),
                 "complete independent repeated error observation sequence")
            row["status"] = "PASS"
        except BaseException as error:
            row["error"] = observer.full_error(error)
        save(output / "cases" / (case["id"] + ".json"), row)
        rows.append(row)
        observation = row.get("observation", {})
        forward = observation.get("forward", {})
        print(json.dumps({"id":case["id"],"status":row["status"],
                          "backwards":len(observation.get("backwards",[])),
                          "raised_attempts":sum(x["raised"] for x in observation.get("attempts",[]))},
                         sort_keys=True),flush=True)
    fcntl.flock(lock_stream.fileno(), fcntl.LOCK_UN)
    lock_stream.close()
    for path, expected in list(watch.items()):
        read(path, expected)
    inputs = save(output / "inputs-after.json", watch)
    reference = save(output / "case-results.json", rows)
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.mixed-value-edge.actual-torch32.r43.v1",
              "status": "PASS_ACTUAL_TORCH32_OBSERVATIONS" if passed == 32 else "FAILURES_PRESERVED",
              "cases": 32, "passed": passed, "failed": 32 - passed,
               "independent_case_ids": [row["id"] for row in plan],
              "previous_frozen_populations_modified": False,
              "oracle_lock": {"path": str(lock_path), "wait_seconds": lock_wait,
                              "exclusive_held_during_sampling": True,
                              "released": lock_stream.closed},
              "backward_observations": sum(len(row.get("observation", {}).get("backwards", []))
                                           for row in rows),
              "reference": reference, "inputs": inputs,
              "post_mutation_attempts": sum(len(x.get("observation",{}).get("attempts",[])) for x in rows),
              "raised_post_mutation_attempts": sum(y["raised"] for x in rows for y in x.get("observation",{}).get("attempts",[])),
              "torch_version": torch.__version__, "torch_git_version": torch.version.git_version,
              "python": sys.executable, "all_input_bytes_and_nine_fields_unchanged": True,
              "complete_installation_revalidated_this_run": False,
              "layouts_observed_not_predefined": True, "native_was_not_executed": True,
              "semantic_scope": request["semantic_scope"], "full_pytorch_rewrite_complete": False}
    report_pin = save(output / "report.json", report)
    print(json.dumps({"status": report["status"], "reference": reference,
                      "report": report_pin}, sort_keys=True), flush=True)
    raise SystemExit(0 if passed == 32 else 2)


if __name__ == "__main__":
    main()
