#!/usr/bin/env python3
"""Original Torch huge-empty behavior, with no clone or layout conversion."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time

CASES = [
    ("A-byte-2pow62", [0,262144,262144,32768,256], [5,1,2,3,4]),
    ("B-byte-2pow63", [0,262144,262144,65536,256], [5,1,2,3,4]),
    ("C-byte-2pow64", [0,262144,262144,131072,256], [5,1,2,3,4]),
    ("D-zero-before-products", [0,262144,262144,262144,262144], [1,2,3,4,5]),
    ("E-leading-zero-reverse", [0,262144,262144,262144,262144], [0,0,0,0,0]),
    ("F-trailing-zero-reverse", [262144,262144,262144,262144,0], [0,0,0,0,0]),
]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
        raise RuntimeError("requires Python -I -B without -O")
    if sys.version_info[:2] != (3,12) or platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("requires Linux x86-64 CPython 3.12")
    for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[key]="1"
    os.environ["ATEN_CPU_CAPABILITY"]="avx2"
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("fixed official CPU Torch required")
    if any(getattr(torch.version,k,None) is not None for k in ("cuda","hip","xpu")):
        raise RuntimeError("CPU build required")
    torch.set_num_threads(1)
    args.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()

    def original(x):
        return dict(shape=list(x.shape),strides=list(x.stride()),offset=x.storage_offset(),
                    numel=x.numel(),dtype=str(x.dtype),width=x.element_size(),
                    physical_hex=bytes(x.untyped_storage()).hex(),storage_bytes=len(bytes(x.untyped_storage())),
                    version=x._version,requires_grad=x.requires_grad,is_view=bool(x._is_view()),
                    is_contiguous=x.is_contiguous())

    results=[]
    calls=successes=failures=construction_failures=0
    for name,shape,strides in CASES:
        row=dict(id=name,input=dict(dtype=7,shape=shape,strides=strides,offset=0,storage_elements=0,physical_hex=""),results=[])
        root=torch.empty(0,dtype=torch.int32)
        right=torch.tensor(3,dtype=torch.int32)
        try:
            left=torch.as_strided(root,shape,strides,0).detach()
        except (RuntimeError,OverflowError,ValueError) as error:
            row.update(construction_status="error",exception_type=type(error).__name__,message=str(error))
            construction_failures+=1
            results.append(row)
            continue
        row.update(construction_status="success",left=original(left),right=original(right))
        before_left,before_right=original(left),original(right)
        for action,name_op in enumerate(("add","sub","mul"),1):
            calls+=1
            try:
                value=getattr(torch,name_op)(left,right)
            except (RuntimeError,OverflowError,ValueError) as error:
                row["results"].append(dict(action=action,name=name_op,status="error",exception_type=type(error).__name__,message=str(error)))
                failures+=1
            else:
                row["results"].append(dict(action=action,name=name_op,status="success",original=original(value)))
                successes+=1
        assert original(left)==before_left and original(right)==before_right
        results.append(row)
    raw=b"".join((json.dumps(row,sort_keys=True)+"\n").encode() for row in results)
    (args.output/"observations.jsonl").write_bytes(raw)
    report=dict(status="PASS_RANKN_INT32_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE",cases=len(results),calls=calls,
                successes=successes,operation_errors=failures,construction_errors=construction_failures,
                observations_sha256=hashlib.sha256(raw).hexdigest(),
                sources={Path(__file__).name:hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
                torch_version=torch.__version__,torch_git=torch.version.git_version,
                python_version=sys.version,executable=sys.executable,process_id=os.getpid(),
                cpu_capability=torch.backends.cpu.get_cpu_capability(),layout_conversion_used=False,
                native_executed=False,elapsed_seconds=time.monotonic()-started)
    (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
