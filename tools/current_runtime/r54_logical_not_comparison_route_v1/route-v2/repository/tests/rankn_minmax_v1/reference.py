#!/usr/bin/env python3
"""Record actual pinned Torch minimum/maximum and broadcast-domain errors."""
import argparse
import fcntl
import gc
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def collect(torch, pin, helper, cases, sample):
    tensors, roots, bases, backings = [], [], [], []
    views = sample.get("views", [None, None])
    for index, recipe in enumerate(sample["tensors"]):
        if index and sample.get("same_input"):
            pin.need(recipe == sample["tensors"][0] and views == [None, None], "fixed same-input recipe")
            tensors.append(tensors[0])
            continue
        backing = bytearray.fromhex(recipe["physical_hex"])
        base = torch.frombuffer(backing, dtype=getattr(torch, cases.DTYPES[recipe["dtype"]]))
        root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        pin.need(helper.snapshot(root, pin) == cases.snapshot(recipe), "entire actual physical source recipe")
        tensor = root.transpose(*views[index]) if views[index] is not None else root
        roots.append(root); bases.append(base); backings.append(backing); tensors.append(tensor)
    del root, base, backing, tensor
    initial = [helper.snapshot(tensor, pin) for tensor in tensors]
    identities = [helper.identity(tensor) for tensor in tensors]
    common_dtype = str(torch.result_type(tensors[0], tensors[1]))
    results, outputs = [], []
    for action in sample["actions"]:
        operation = cases.ACTIONS[action]
        try:
            value = getattr(torch, operation)(tensors[0], tensors[1])
        except RuntimeError as error:
            results.append(dict(action=action, operation=operation, status="error", exception_type=type(error).__name__,
                                message=str(error), native_status=2))
        else:
            observed, current = helper.snapshot(value, pin), helper.identity(value)
            pin.need(observed["dtype"] == common_dtype and not observed["is_view"] and observed["version"] == 0
                     and not current["requires_grad"] and current["grad_fn"] is None, "fresh independent noAD minimum/maximum")
            pin.need(all(current["storage_impl"] != identity["storage_impl"] for identity in identities)
                     and all(current["storage_impl"] != row["identity"]["storage_impl"] for row in results if row["status"] == "success"),
                     "independent output Storage for each binary result")
            results.append(dict(action=action, operation=operation, status="success", snapshot=observed, identity=current, native_status=0))
            outputs.append(value)
        pin.need([helper.snapshot(tensor, pin) for tensor in tensors] == initial
                 and [helper.identity(tensor) for tensor in tensors] == identities,
                 "both complete input bytes, geometry and identities unchanged")
    tensors.clear(); roots.clear(); bases.clear(); backings.clear()
    gc.collect()
    for value, row in zip(outputs, (row for row in results if row["status"] == "success")):
        pin.need(helper.snapshot(value, pin) == row["snapshot"], "all outputs survive both input releases")
    return dict(id=sample["id"], input_sha256=cases.digest(sample), sources=initial, source_identities=identities,
                common_dtype=common_dtype, results=results, calls=len(results), inputs_unchanged=True,
                outputs_survive_inputs=True, same_input=bool(sample.get("same_input")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        parser.error("use an isolated Python with -I -B and assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "minmax_reference_identity")
    helper = module(HERE.parent / "rankn_float_unary_v1/reference.py", "minmax_reference_snapshot")
    cases = module(HERE / "cases.py", "minmax_fixed_cases")
    fixed = json.loads((HERE / "inputs-lock.json").read_text())
    rows = cases.cases()
    pin.need(fixed["schema"] == "heptatorch.rankn-minmax.input-lock.v1"
             and file_hash(HERE / "cases.py") == fixed["cases_source_sha256"]
             and cases.digest(rows) == fixed["cases_sha256"]
             and len(rows) == fixed["cases"] == 1029
             and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058, "whole fixed population")
    for relative, expected in fixed["inherited_sources"].items():
        pin.need(file_hash(ROOT / relative) == expected, "unchanged inherited helper")
    sources = [HERE / name for name in ("cases.py", "reference.py", "collect_reference.py", "inputs-lock.json")]
    sources += [ROOT / name for name in fixed["inherited_sources"]]
    identities = {str(path.relative_to(ROOT)): file_hash(path) for path in sources}
    for path in sources:
        target = args.output / "producer" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        pin.need(hashlib.sha256(raw).hexdigest() == identities[str(path.relative_to(ROOT))], "complete stable reference producer")
        target.write_bytes(raw)
    lock, completed, calls, errors, started = None, 0, 0, 0, time.monotonic()
    try:
        lock_path = ROOT / "build/strict-oracle.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock = lock_path.open("a+b")
        fcntl.flock(lock, fcntl.LOCK_EX)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        members = dict(members={name: dict(bytes=extent, sha256=digest) for name, (extent, digest) in pin.MEMBERS.items()})
        before = pin.loaded_members(torch, members)
        (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                observation = collect(torch, pin, helper, cases, sample)
                stream.write((json.dumps(observation, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                calls += observation["calls"]
                errors += sum(row["status"] == "error" for row in observation["results"])
                if completed % 32 == 0:
                    print(json.dumps(dict(stage="actual-torch-minmax", cases=completed, calls=calls)), flush=True)
        after = pin.loaded_members(torch, members)
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        pin.need(before == after and identities == {str(path.relative_to(ROOT)): file_hash(path) for path in sources}, "reference inputs unchanged")
        pin.need(completed == fixed["cases"] and calls == fixed["calls"]
                 and errors == fixed["error_calls"] and calls-errors == fixed["success_calls"],
                 "complete fixed success and broadcast-error populations")
        report = dict(schema="heptatorch.rankn-minmax.reference.v1", status="PASS_ACTUAL_PINNED_TORCH_REFERENCE",
            cases=completed, calls=calls, success_calls=calls-errors, error_calls=errors, cases_sha256=cases.digest(rows),
            observations_sha256=file_hash(observations), source_files=identities,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version, cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(), loaded_members_before=before, loaded_members_after=after,
            process_id=os.getpid(), python=sys.version, interpreter=str(Path(sys.executable).resolve()),
            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,
            full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic()-started)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "success_calls", "error_calls")}), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(completed=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
