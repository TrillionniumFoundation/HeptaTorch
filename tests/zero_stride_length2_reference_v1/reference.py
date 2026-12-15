#!/usr/bin/env python3
"""Observe fixed Half/BFloat16 zero-stride length-two VJPs, with no native claims."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import time

HERE=Path(__file__).resolve().parent
CASES_SHA="9353465725a3e46ef0327d22859aa033ba47197997e62b92718aa8b804d2c52b"


def need(value,message):
    if not value:
        raise AssertionError(message)


def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary private producer input")
    raw=path.read_bytes()
    after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in
        ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input")
    return raw


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(path.stat().st_mode))


def save(path,value):
    with path.open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")


def geometry(layout):
    g,z,offset=layout["groups"],layout["zero_axis"],layout["offset"]
    shape=[1,1,1,g,2] if z==4 else [1,1,1,2,g]
    stride=[g,g,g,1,0] if z==4 else [g,g,g,0,1]
    return [1,1,1,1,2*g+offset],shape,stride,offset


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    prefix=args.prefix.resolve(strict=True)
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__,"isolated private Python3.12")
    need(Path(sys.executable).resolve(strict=True)==prefix/"bin/python3.12"
         and Path(sys.prefix).resolve(strict=True)==prefix and Path(sys.base_prefix).resolve(strict=True)==prefix
         and all(Path(p).resolve().is_relative_to(prefix) for p in sys.path),"complete private interpreter confinement")
    need(os.environ.get("ATEN_CPU_CAPABILITY")=="avx2","explicit AVX2 backend")
    sources={name:identity(HERE/name) for name in ("cases.json","reference.py")}
    raw_cases=read(HERE/"cases.json")
    need(hashlib.sha256(raw_cases).hexdigest()==CASES_SHA,"fixed whole raw-word corpus")
    cases=json.loads(raw_cases)
    need(cases["pair_count"]==2720 and cases["observation_count"]==29920
         and len(cases["layouts"])==11 and [x["dtype"] for x in cases["dtypes"]]==["Half","BFloat16"],"fixed boundary population")
    import torch
    torch.set_num_threads(1)
    need(torch.__version__=="2.15.0+cpu" and torch._C._get_cpu_capability()=="AVX2"
         and torch.get_num_threads()==1,"actual fixed Torch CPU and thread profile")
    args.output.mkdir(parents=True,exist_ok=False)
    observed=0
    begin=time.monotonic()

    def raw(tensor):
        return bytes(tensor.detach().contiguous().view(torch.uint8).reshape(-1).tolist()).hex()

    def snapshot(tensor):
        return dict(dtype=str(tensor.dtype),shape=list(tensor.shape),stride=list(tensor.stride()),
            storage_offset=tensor.storage_offset(),numel=tensor.numel(),logical_raw=raw(tensor),
            storage_raw=bytes(tensor.untyped_storage()).hex(),storage_nbytes=tensor.untyped_storage().nbytes(),
            version=tensor._version,requires_grad=tensor.requires_grad,is_leaf=tensor.is_leaf,
            has_base=tensor._base is not None,
            grad_fn=None if tensor.grad_fn is None else type(tensor.grad_fn).__name__)

    with (args.output/"observations.jsonl").open("x") as stream, (args.output/"progress.jsonl").open("x") as progress:
        for dtype_spec in cases["dtypes"]:
            dtype_name=dtype_spec["dtype"]
            dtype=torch.float16 if dtype_name=="Half" else torch.bfloat16
            for layout in cases["layouts"]:
                g,z=layout["groups"],layout["zero_axis"]
                base_shape,shape,view_stride,offset=geometry(layout)
                base=torch.zeros(base_shape,dtype=dtype,requires_grad=True)
                view=base.as_strided(shape,view_stride,offset)
                base_before=snapshot(base)
                view_before=snapshot(view)
                need(base.is_leaf and base._base is None and view._base is base
                     and base.numel()>=view.numel()>0 and base.grad is None,"actual admitted leaf and zero-stride view")
                for pair in dtype_spec["pairs"]:
                    a,b=int(pair["a"],16),int(pair["b"],16)
                    logical=[a,b]*g if z==4 else [a]*g+[b]*g
                    if layout["seed"]=="broadcast":
                        physical=[a,b]
                    elif layout["seed"]=="step2":
                        physical=[v for word in logical for v in (word,0x3555)]
                    else:
                        physical=logical
                    seed_storage=torch.frombuffer(bytearray(struct.pack("<"+"H"*len(physical),*physical)),dtype=dtype).clone()
                    if layout["seed"]=="broadcast":
                        seed_stride=[0,0,0,0,1] if z==4 else [0,0,0,1,0]
                    else:
                        seed_stride=[]
                        stride=1
                        for count in reversed(shape):
                            seed_stride.append(stride)
                            stride*=count
                        seed_stride=list(reversed(seed_stride))
                        if layout["seed"]=="step2":
                            seed_stride=[2*x for x in seed_stride]
                    seed=seed_storage.as_strided(shape,seed_stride,0)
                    seed_before=snapshot(seed)
                    need(seed_before["logical_raw"]==struct.pack("<"+"H"*len(logical),*logical).hex()
                         and seed_before["storage_raw"]==struct.pack("<"+"H"*len(physical),*physical).hex(),"all literal seed bits preserved")
                    need(not seed.requires_grad and seed.grad_fn is None
                         and seed.untyped_storage().data_ptr()!=base.untyped_storage().data_ptr(),"strict independent noAD seed")
                    gradient,=torch.autograd.grad(view,base,grad_outputs=seed,retain_graph=True,create_graph=False)
                    widened=seed.to(torch.float32)
                    aa,bb=widened.select(z,0),widened.select(z,1)
                    zero=torch.zeros_like(aa)
                    typed_sum=seed.sum(dim=z)
                    typed_keepdim=seed.sum(dim=z,keepdim=True)
                    sum_dtype32=seed.sum(dim=z,dtype=torch.float32)
                    widened_sum=widened.sum(dim=z)
                    add=aa+bb
                    zero_add=(zero+aa)+bb
                    zero_add_zero=zero_add+zero
                    reverse_zero_add=(zero+bb)+aa
                    reverse_zero_add_zero=reverse_zero_add+zero
                    outputs=dict(gradient=snapshot(gradient),typed_sum=snapshot(typed_sum),
                        typed_keepdim=snapshot(typed_keepdim),widened_seed=raw(widened))
                    for name,value in (("sum_dtype32",sum_dtype32),("widened_sum",widened_sum),
                        ("add",add),("zero_add",zero_add),("zero_add_zero",zero_add_zero),
                        ("reverse_zero_add",reverse_zero_add),("reverse_zero_add_zero",reverse_zero_add_zero)):
                        outputs[name]=raw(value)
                        outputs[name+"_cast16"]=raw(value.to(dtype))
                    after=dict(base=snapshot(base),view=snapshot(view),seed=snapshot(seed))
                    before=dict(base=base_before,view=view_before,seed=seed_before)
                    need(after==before and base.grad is None,"all original input bytes, metadata and versions unchanged")
                    need(gradient.shape==base.shape and gradient.dtype==dtype and not gradient.requires_grad
                         and gradient.grad_fn is None and gradient.untyped_storage().data_ptr()
                         not in (base.untyped_storage().data_ptr(),seed.untyped_storage().data_ptr()),"new independent noAD whole-base gradient")
                    row=dict(index=observed,dtype=dtype_name,pair=pair,layout=layout,
                             inputs_before=before,inputs_after=after,outputs=outputs,
                             seed_storage_distinct_from_base=True,gradient_storage_distinct_from_inputs=True,
                             base_grad_is_none=True)
                    stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
                    observed+=1
                stream.flush()
                progress.write(json.dumps(dict(dtype=dtype_name,layout=layout["id"],observations=observed,
                    elapsed_seconds=time.monotonic()-begin),sort_keys=True)+"\n")
                progress.flush()
    need(observed==cases["observation_count"] and all(identity(HERE/name)==pin for name,pin in sources.items()),"complete immutable corpus execution")
    report=dict(schema="heptatorch.zero-stride-length2.reference.v1",status="PASS_FRESH_LENGTH2_BOUNDARY_REFERENCE_ONLY",
        observations=identity(args.output/"observations.jsonl"),progress=identity(args.output/"progress.jsonl"),
        cases=sources["cases.json"],sources=sources,pid=os.getpid(),python=sys.executable,
        prefix=sys.prefix,base_prefix=sys.base_prefix,paths=sys.path,python_version=sys.version,
        isolated=bool(sys.flags.isolated),no_bytecode=bool(sys.dont_write_bytecode),
        torch_version=torch.__version__,torch_file=str(Path(torch.__file__).resolve()),
        torch_git_version=torch.version.git_version,cpu_capability=torch._C._get_cpu_capability(),
        threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        torch_build_config=torch.__config__.show(),pair_count=2720,layouts=11,observations_count=observed,
        all_input_bytes_metadata_versions_unchanged=True,base_grad_never_written=True,
        raw_nan_payloads_and_zero_signs_recorded=True,denormal_mode_modified=False,
        formula_equivalence_assumed=False,original24_modified=False,native_executed=False,
        full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-begin)
    save(args.output/"report.json",report)
    print(json.dumps(dict(status=report["status"],observations=observed,
        observations_sha256=report["observations"]["sha256"]),sort_keys=True),flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
