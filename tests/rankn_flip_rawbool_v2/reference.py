#!/usr/bin/env python3
"""Collect actual Torch flip snapshots in a separate reference process."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("flip_cases", HERE / "cases.py")
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def snapshot(tensor):
    physical = bytes(tensor.untyped_storage())
    width = tensor.element_size()
    shape,strides = list(tensor.shape),list(tensor.stride())
    logical = bytearray()
    for coordinate in itertools.product(*(range(n) for n in shape)):
        element = tensor.storage_offset()+sum(i*s for i,s in zip(coordinate,strides))
        logical.extend(physical[element*width:(element+1)*width])
    return dict(dtype=str(tensor.dtype), shape=list(tensor.shape), strides=list(tensor.stride()),
        offset=tensor.storage_offset(), numel=tensor.numel(), width=tensor.element_size(),
        storage_bytes=len(physical), physical_hex=physical.hex(), logical_hex=bytes(logical).hex(),
        version=tensor._version, is_view=tensor._is_view())


def execute(torch, sample):
    row = sample["input"]
    dtype = getattr(torch, fixtures.DTYPES[row["dtype"]][0].split(".")[1])
    raw = bytes.fromhex(row["physical_hex"])
    backing = torch.frombuffer(bytearray(raw), dtype=dtype) if raw else torch.empty((0,), dtype=dtype)
    source = torch.as_strided(backing, row["shape"], row["strides"], row["offset"])
    if sample["retained_view"]:
        source = source.transpose(0,max(0,len(row["shape"])-1))
    before = snapshot(source)
    result = dict(input=sample, input_sha256=fixtures.digest(sample), source=before)
    try:
        output = torch.flip(source,sample["dims"])
        result.update(status="success", output=snapshot(output),
                      storage_independent=output.untyped_storage()._cdata != source.untyped_storage()._cdata)
        assert result["storage_independent"] and not output.requires_grad
    except (IndexError, RuntimeError) as error:
        result.update(status="error", exception_type=type(error).__name__, message=str(error))
    assert before == snapshot(source), "Torch input changed"
    result["input_unchanged"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--expected-version",default="2.15.0+cpu")
    args = parser.parse_args()
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != args.expected_version:
        raise ValueError(("unexpected actual reference version",torch.__version__,args.expected_version))
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    rows = fixtures.cases()
    args.output.mkdir(parents=True,exist_ok=False)
    source_files = {p.name:sha(p.read_bytes()) for p in (Path(__file__).resolve(),HERE/"cases.py",HERE/"base_cases.py")}
    success = errors = 0
    with gzip.open(args.output/"observations.jsonl.gz","wt") as stream:
        for sample in rows:
            result = execute(torch,sample)
            stream.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
            success += result["status"] == "success"
            errors += result["status"] == "error"
    report = dict(schema="heptatorch.rankn-flip-rawbool.reference.v2",status="PASS_ACTUAL_TORCH_FINITE_REFERENCE",
        coverage=fixtures.coverage(rows),population_sha256=fixtures.digest(rows),cases=len(rows),
        successes=success,errors=errors,torch_version=torch.__version__,torch_git=torch.version.git_version,
        executable=sys.executable,python_version=sys.version,torch_package_path=torch.__file__,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(),source_files=source_files,
        observations_sha256=sha((args.output/"observations.jsonl.gz").read_bytes()),
        reference_scope="Finite actual-Torch raw-byte differential corpus; this collector does not establish full wheel custody.",
        native_executed=False,whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
