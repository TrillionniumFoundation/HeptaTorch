#!/usr/bin/env python3
"""Collect actual pinned CPU Torch rounding and inherited-unary observations."""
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


def collect(torch, pin, helper, cases, sample, view=False):
    recipe = sample["input"]
    backing = bytearray.fromhex(recipe["physical_hex"])
    base = torch.frombuffer(backing, dtype=torch.float32 if recipe["dtype"] == 0 else torch.float64)
    root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
    pin.need(helper.snapshot(root, pin) == cases.snapshot(recipe), "complete actual source recipe")
    source = root.transpose(*sample["transpose"]) if view else root
    initial = helper.snapshot(source, pin)
    source_identity = helper.identity(source)
    outputs, observed = {}, {}
    for action, operation in cases.ACTIONS.items():
        result = getattr(torch, operation)(source)
        value, identity = helper.snapshot(result, pin), helper.identity(result)
        pin.need(value["version"] == 0 and value["is_view"] is False
                 and identity["requires_grad"] is False and identity["grad_fn"] is None,
                 "fresh independent noAD unary output")
        pin.need(identity["storage_impl"] != source_identity["storage_impl"]
                 and all(identity["storage_impl"] != row["identity"]["storage_impl"] for row in observed.values()),
                 "independent output Storage for every action")
        pin.need(helper.snapshot(source, pin) == initial and helper.identity(source) == source_identity,
                 "every input byte and identity unchanged")
        outputs[action] = result
        observed[str(action)] = dict(operation=operation, snapshot=value, identity=identity)
    del result, source, root, base, backing
    gc.collect()
    for action, result in outputs.items():
        pin.need(helper.snapshot(result, pin) == observed[str(action)]["snapshot"],
                 "actual outputs survive release of input references")
    return dict(id=sample["id"], input_sha256=cases.digest(sample), source=initial,
                outputs=observed, calls=len(cases.ACTIONS), retained_view=view,
                inputs_unchanged=True, outputs_survive_inputs=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        parser.error("use an isolated Python with -I -B and assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "rounding_reference_identity")
    helper = module(HERE.parent / "rankn_float_unary_v1/reference.py", "rounding_reference_snapshot")
    cases = module(HERE / "cases.py", "rounding_fixed_cases")
    fixed = json.loads((HERE / "inputs-lock.json").read_text())
    rows, views = cases.cases(), cases.retained_views()
    pin.need(file_hash(HERE / "cases.py") == fixed["cases_source_sha256"]
             and cases.digest(rows) == fixed["cases_sha256"]
             and cases.digest(views) == fixed["retained_views_sha256"], "complete fixed input source/populations")
    source_paths = [HERE / "cases.py", HERE / "reference.py", HERE / "inputs-lock.json",
                    HERE.parent / "rankn_float_unary_v1/reference.py",
                    HERE.parent / "rankn_float_unary_v1/reference_identity.py"]
    before_sources = {str(path.relative_to(ROOT)): file_hash(path) for path in source_paths}
    started, completed, lock = time.monotonic(), 0, None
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
        declared_members = {name: dict(bytes=extent, sha256=digest)
                            for name, (extent, digest) in pin.MEMBERS.items()}
        before_package = pin.loaded_members(torch, dict(members=declared_members))
        (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for is_view, population in ((False, rows), (True, views)):
                for sample in population:
                    observation = collect(torch, pin, helper, cases, sample, is_view)
                    stream.write((json.dumps(observation, sort_keys=True, separators=(",", ":")) + "\n").encode())
                    completed += 1
                    if completed % 32 == 0:
                        print(json.dumps(dict(stage="actual-torch-rounding", completed=completed)), flush=True)
        after_package = pin.loaded_members(torch, dict(members=declared_members))
        pin.need(before_package == after_package and
                 before_sources == {str(path.relative_to(ROOT)): file_hash(path) for path in source_paths},
                 "pinned native members and all reference sources unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        report = dict(schema="heptatorch.rankn-rounding.reference.v1", status="PASS_ACTUAL_PINNED_TORCH_REFERENCE",
            cases=len(rows), retained_views=len(views), calls=completed * len(cases.ACTIONS),
            cases_sha256=cases.digest(rows), retained_views_sha256=cases.digest(views),
            observations_sha256=file_hash(observations), source_files=before_sources,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), process_id=os.getpid(),
            loaded_members_before=before_package, loaded_members_after=after_package,
            full_wheel_and_installation_custody=False,
            custody_scope="Three official SHA-pinned loaded members, exact CPU version/build and source identities.",
            python=sys.version, interpreter=str(Path(sys.executable).resolve()),
            native_executed=False, torch_executed=True, full_pytorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "retained_views", "calls", "cpu_capability")}), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(completed=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
