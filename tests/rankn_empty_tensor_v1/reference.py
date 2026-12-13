#!/usr/bin/env python3
"""Collect actual pinned Torch construction and the original six unary results."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("wheel", "lock", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    cases = load(HERE / "cases.py", "empty_constructor_reference_cases")
    pin = load(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "empty_reference_identity")
    original = load(HERE.parent / "rankn_float_unary_v1/reference.py", "empty_original_reference")
    fixture, _ = pin.load_cases()
    rows = cases.cases()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sources = {str(p.relative_to(ROOT)): pin.file_identity(p) for p in
               (HERE / "cases.py", HERE / "reference.py", HERE.parent / "rankn_float_unary_v1/reference.py",
                HERE.parent / "rankn_float_unary_v1/reference_identity.py", HERE.parent / "rankn_float_unary_v1/cases.py")}
    with args.lock.resolve(strict=True).open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        wheel_before = pin.wheel_members(args.wheel)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        loaded_before = pin.loaded_members(torch, wheel_before)
        completed = []
        try:
            for row in rows:
                recipe = row["input"]
                dtype = getattr(torch, cases.DTYPES[recipe["dtype"]][0].removeprefix("torch."))
                backing = bytearray.fromhex(recipe["physical_hex"])
                base = torch.frombuffer(backing, dtype=dtype)
                record = dict(id=row["id"], input_sha256=cases.digest(row), category=row["category"])
                try:
                    tensor = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
                except (RuntimeError, OverflowError, TypeError) as error:
                    record.update(status="REFUSED", exception=type(error).__name__, message=str(error))
                    pin.need(row["status"] == 2, "valid empty constructor must be accepted")
                else:
                    pin.need(not row.get("upstream_refusal", False), "signed geometry failure must also be refused by Torch")
                    record["status"] = "ACCEPTED"
                    if row["status"] == 0:
                        record["snapshot"] = original.snapshot(tensor, pin)
                        pin.need(tensor.numel() == 0, "successful boundary fixture is an empty tensor")
                        view = torch.as_strided(tensor, recipe["shape"], recipe["strides"], recipe["offset"])
                        record["view_snapshot"] = original.snapshot(view, pin)
                        pin.need(record["view_snapshot"]["is_view"] is True, "reference view retains a root")
                        del tensor
                        record["view_after_root_release"] = original.snapshot(view, pin)
                        pin.need(record["view_after_root_release"] == record["view_snapshot"], "view survives root release")
                        del view
                    else:
                        # These deliberate inherited native resource limits are
                        # recorded as scope differences, not upstream rejections.
                        record["metadata"] = dict(shape=list(tensor.shape), strides=list(tensor.stride()),
                                                   numel=tensor.numel(), offset=tensor.storage_offset())
                        del tensor
                    if "original_unary" in row:
                        unary = original.collect_case(torch, pin, fixture, row["original_unary"])
                        record["unary"] = {str(call["action"]): call["snapshot"] for call in unary["calls"]}
                        record["complete_unary_lifetime"] = unary["complete_lifetime"]
                completed.append(record)
            wheel_after = pin.wheel_members(args.wheel)
            loaded_after = pin.loaded_members(torch, wheel_after)
            pin.need(wheel_before == wheel_after and loaded_before == loaded_after, "fixed package unchanged")
            for relative, identity in sources.items():
                pin.need(pin.file_identity(ROOT / relative) == identity, "reference source unchanged")
            (output / "observations.json").write_text(json.dumps(completed, sort_keys=True, indent=2) + "\n")
            report = dict(schema="heptatorch.rankn-empty-tensor.reference.v1", status="PASS_PINNED_TORCH_EMPTY_REFERENCE",
                cases=len(rows), cases_sha256=cases.digest(rows), observations_sha256=pin.file_identity(output / "observations.json")["sha256"],
                torch_version=str(torch.__version__), torch_git=torch.version.git_version, cpu_capability="AVX2",
                threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
                official_wheel=wheel_before, loaded_members=loaded_before, source_files=sources,
                accepted=sum(row["status"] == "ACCEPTED" for row in completed),
                refused=sum(row["status"] == "REFUSED" for row in completed), original_unary_calls=18,
                full_pytorch_rewrite_complete=False)
            (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
            print(json.dumps({k: v for k, v in report.items() if k not in ("official_wheel", "loaded_members", "source_files")}, sort_keys=True))
        except BaseException:
            (output / "failure.json").write_text(json.dumps(dict(completed=len(completed), traceback=traceback.format_exc()), indent=2) + "\n")
            raise


if __name__ == "__main__":
    main()
