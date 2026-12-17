#!/usr/bin/env python3
"""Observe actual Bool bitwise_not and logical_not over all 311 frozen Bool inputs."""
import argparse
import fcntl
import gc
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_INPUTS = {
    "tests/rankn_float_unary_v1/reference.py": {
        "bytes": 10635,
        "sha256": "db6498310fad9bb61468efd279a4c25829934007dfd468eb7cadb6945daf97ce"
    },
    "tests/rankn_join/cases.py": {
        "bytes": 9116,
        "sha256": "ca08100c4f63ea4bff1b35f3ab448bcfd4e100a95496e47d2b7c2ce3706f9360"
    },
    "tests/rankn_logical_not_v2/cases.py": {
        "bytes": 5177,
        "sha256": "93ab5fec4621f37b2b62283d19a90f5fe8ecb40ac937fc7f9f309275ea633a55"
    },
    "tests/rankn_minmax_v1/cases.py": {
        "bytes": 8852,
        "sha256": "73704b9e2dbca75d8b4a7711eb44039a3a39a99af897effa4fc2acb1f290e4d9"
    },
    "tests/rankn_mixed_compare_v1/cases.py": {
        "bytes": 3134,
        "sha256": "d224939d842bc5e66ce67d7ea02a1012f5b24bba5f3311e423bf2ef8626c4d33"
    },
    "tests/rankn_to_copy_v1/cases.py": {
        "bytes": 6305,
        "sha256": "7c34832ff411f5de9034bc44580440e7632efc1ba2cd8eb23ae8ae4e1fb2f70d"
    }
}
TORCH_VERSION = "2.15.0+cpu"
TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "complete unchanged identity read")
    return dict(bytes=before.st_size, sha256=digest)


def module(relative, name):
    path = ROOT / relative
    need(identity(path) == ORIGINAL_INPUTS[relative], "entire original fixture or snapshot helper: " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,
         "Python -I -B with assertions enabled")
    need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64", "fixed interpreter and architecture")
    args.output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (args.output / "producer.py").write_bytes(source)
    before_sources = {p: identity(ROOT / p) for p in ORIGINAL_INPUTS}
    need(before_sources == ORIGINAL_INPUTS, "complete six-file inherited input and snapshot closure")
    for relative, pin in before_sources.items():
        destination = args.output / "original-producers" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / relative).read_bytes())
        need(identity(destination) == pin, "whole original producer snapshot")
    fixtures = module("tests/rankn_logical_not_v2/cases.py", "bool_not_original_logical_inputs")
    helper = module("tests/rankn_float_unary_v1/reference.py", "bool_not_original_physical_snapshot")
    pin = types.SimpleNamespace(need=need)
    rows = [row for row in fixtures.cases()
            if "gradient" not in row and all(recipe["dtype"] == 1 for recipe in row["tensors"])]
    need(len(rows) == len({row["id"] for row in rows}) == 311, "all original Bool cases")
    (args.output / "cases.json").write_text(json.dumps(rows, sort_keys=True, indent=2) + "\n")
    lock = (ROOT / "build/strict-oracle.lock").open("a+b")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(torch.__version__ == TORCH_VERSION and torch.version.git_version == TORCH_GIT, "actual pinned Torch")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    members = [Path(torch.__file__), Path(torch._C.__file__), Path(torch.__file__).parent / "lib/libtorch_cpu.so"]
    loaded_before = {str(path): identity(path) for path in members}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    observed, differences, elements = 0, [], 0
    try:
        with gzip.open(args.output / "observations.jsonl.gz", "wt", encoding="utf-8") as stream:
            for sample in rows:
                recipe = sample["tensors"][0]
                need(sample.get("same_input") and recipe == sample["tensors"][1], "one actual unary input")
                backing = bytearray.fromhex(recipe["physical_hex"])
                base = torch.frombuffer(backing, dtype=torch.bool)
                value = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
                initial, initial_identity = helper.snapshot(value, pin), helper.identity(value)
                need(initial == fixtures.snapshot(recipe), "entire original physical input")
                bitwise = torch.bitwise_not(value)
                logical = torch.logical_not(value)
                bitwise_snapshot, logical_snapshot = helper.snapshot(bitwise, pin), helper.snapshot(logical, pin)
                bitwise_identity, logical_identity = helper.identity(bitwise), helper.identity(logical)
                need(helper.snapshot(value, pin) == initial and helper.identity(value) == initial_identity and
                     bytes(backing).hex() == recipe["physical_hex"], "complete input unchanged after both actual calls")
                need(len({initial_identity["storage_impl"], bitwise_identity["storage_impl"],
                          logical_identity["storage_impl"]}) == 3, "independent result Storage identities")
                need(not bitwise_identity["requires_grad"] and bitwise_identity["grad_fn"] is None and
                     not logical_identity["requires_grad"] and logical_identity["grad_fn"] is None,
                     "both actual Bool outputs are independent noAD values")
                equal = bitwise_snapshot == logical_snapshot
                if not equal:
                    differences.append(sample["id"])
                del value, base, backing
                gc.collect()
                need(helper.snapshot(bitwise, pin) == bitwise_snapshot and
                     helper.snapshot(logical, pin) == logical_snapshot, "both outputs survive complete input release")
                record = dict(id=sample["id"], group=sample["group"], original_recipe=recipe,
                    input=initial, input_identity=initial_identity,
                    bitwise_not=bitwise_snapshot, bitwise_identity=bitwise_identity,
                    logical_not=logical_snapshot, logical_identity=logical_identity,
                    whole_result_equal=equal, input_unchanged=True, outputs_survive_input=True)
                stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
                observed += 1
                elements += bitwise_snapshot["numel"]
        loaded_after = {str(path): identity(path) for path in members}
        need(loaded_before == loaded_after and Path(__file__).read_bytes() == source and
             before_sources == {p: identity(ROOT / p) for p in ORIGINAL_INPUTS}, "all loaded members and producers unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        with gzip.open(args.output / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
            full_readback = [json.loads(line) for line in stream]
        need(len(full_readback) == 311 and [r["id"] for r in full_readback] == [r["id"] for r in rows],
             "entire observation stream including gzip EOF")
        report = dict(schema="heptatorch.bool-bitwise-not.actual-discovery.v1",
            status="PASS_311_ACTUAL_BOOL_BITWISE_NOT_LOGICAL_NOT_EQUIVALENCE" if not differences else "FAIL_ACTUAL_BOOL_EQUIVALENCE",
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), python=sys.version, interpreter=sys.executable,
            recipes=observed, actual_Torch_calls=2 * observed, compared_elements=elements,
            complete_outputs_equal=not differences, differing_cases=differences,
            original_inputs=before_sources, loaded_members_before=loaded_before, loaded_members_after=loaded_after,
            outputs={p.name: identity(p) for p in args.output.iterdir() if p.is_file()},
            whole_installed_wheel_custody_checked=False, native_executed=False, runtime_qualified=False,
            full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(not differences, "all actual Bool bitwise_not/logical_not bytes and geometry agree")
        print(json.dumps({k: report[k] for k in ("status", "recipes", "actual_Torch_calls", "compared_elements")}, sort_keys=True))
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(observed=observed, differing_cases=differences,
            traceback=traceback.format_exc()), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()

