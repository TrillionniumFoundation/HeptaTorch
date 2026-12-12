#!/usr/bin/env python3
"""Capture actual fixed CPU PyTorch I64 multi-dimension observations."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time

HERE=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if (not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize
            or sys.version_info[:2] != (3,12) or platform.machine() != "x86_64"
            or sys.platform != "linux"):
        raise RuntimeError("Linux x86-64 CPython3.12 -I -B with assertions required")
    spec=importlib.util.spec_from_file_location("multi_physical_inputs",HERE/"cases.py")
    inputs=importlib.util.module_from_spec(spec);spec.loader.exec_module(inputs)
    for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[key]="1"
    os.environ["ATEN_CPU_CAPABILITY"]="avx2"
    import torch
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert all(getattr(torch.version,k,None) is None for k in ("cuda","hip","xpu"))
    torch.set_num_threads(1)
    args.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();rows=inputs.cases();successes=errors=invalid_errors=0

    def snapshot(value):
        logical=value.clone(memory_format=torch.contiguous_format)
        raw=bytes(logical.untyped_storage())
        assert len(raw) == value.numel()*8 and logical.storage_offset() == 0
        return dict(shape=list(value.shape),strides=list(value.stride()),offset=value.storage_offset(),
                    numel=value.numel(),dtype=str(value.dtype),width=value.element_size(),
                    logical_hex=raw.hex(),physical_hex=bytes(value.untyped_storage()).hex(),
                    storage_bytes=len(bytes(value.untyped_storage())),requires_grad=value.requires_grad,
                    is_view=bool(value._is_view()),version=value._version)

    with (args.output/"observations.jsonl").open("x") as stream:
        for row in rows:
            original=bytes.fromhex(row["physical_hex"]);backing=bytearray(original)
            root=torch.frombuffer(backing,dtype=torch.int64)
            value=torch.as_strided(root,row["shape"],row["strides"],row["offset"]).detach()
            source=snapshot(value);observations=[];invalid=[]
            for request in inputs.requests(row)+inputs.invalid_requests(row):
                is_invalid=request in inputs.invalid_requests(row)
                observation=dict(request)
                try:
                    result=getattr(torch,request["name"])(value,dim=tuple(request["dims"]),keepdim=request["keepdim"])
                except (RuntimeError,IndexError) as error:
                    observation.update(status="error",exception_type=type(error).__name__,message=str(error))
                    if is_invalid:
                        invalid_errors+=1
                    else:
                        assert request["action"] in (3,4) and value.numel() == 0
                        errors+=1
                else:
                    assert not is_invalid
                    assert result.dtype == torch.int64 and not result.requires_grad
                    assert result.untyped_storage()._cdata != value.untyped_storage()._cdata
                    observed=snapshot(result)
                    assert observed["offset"] == 0 and not observed["is_view"]
                    observation.update(status="success",result=observed)
                    successes+=1
                (invalid if is_invalid else observations).append(observation)
            assert snapshot(value) == source and bytes(value.untyped_storage()) == original == bytes(backing)
            stream.write(json.dumps(dict(input=row,source=source,reductions=observations,
                                         invalid_axes=invalid,readonly_operand=True),sort_keys=True)+"\n")
    raw=(args.output/"observations.jsonl").read_bytes()
    report=dict(status="PASS_RANKN_I64_MULTI_PINNED_TORCH_REFERENCE",cases=len(rows),
                reduction_calls=successes+errors,successes=successes,empty_axis_errors=errors,
                invalid_axis_errors=invalid_errors,cases_sha256=inputs.digest(rows),
                observations_sha256=hashlib.sha256(raw).hexdigest(),
                sources={name:sha(HERE/name) for name in ("base_cases.py","cases.py","reference.py")},
                torch_version=torch.__version__,torch_git=torch.version.git_version,
                python_version=sys.version,executable=sys.executable,process_id=os.getpid(),
                cpu_capability=torch.backends.cpu.get_cpu_capability(),native_executed=False,
                model_execution_used=False,elapsed_seconds=time.monotonic()-started)
    (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
