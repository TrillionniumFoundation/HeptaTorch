#!/usr/bin/env python3
"""Independent repeat/tile observations or explicitly labelled analytic development data."""
import argparse
import gc
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("repeat_inputs", HERE / "cases.py")
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def image(dtype, shape, strides, offset, raw, version=0, is_view=False):
    width = fixtures.DTYPES[dtype][1]
    logical = bytearray()
    for coordinates in itertools.product(*(range(n) for n in shape)):
        at = width * (offset + sum(i * step for i,step in zip(coordinates,strides)))
        need(0 <= at <= len(raw)-width, "each observed logical address is in its physical storage")
        logical.extend(raw[at:at+width])
    return dict(dtype=fixtures.DTYPES[dtype][0],shape=list(shape),strides=list(strides),
        offset=offset,numel=math.prod(shape),width=width,storage_bytes=len(raw),
        physical_hex=raw.hex(),logical_hex=logical.hex(),version=version,is_view=is_view)


def snapshot(tensor, torch):
    dtype = next(code for code,value in fixtures.DTYPES.items() if value[0] == str(tensor.dtype))
    return image(dtype,list(tensor.shape),list(tensor.stride()),tensor.storage_offset(),
                 bytes(tensor.untyped_storage()),tensor._version,tensor._is_view())


def analytic(sample):
    """Independent coordinate enumeration, never an actual Torch comparison."""
    item = sample["input"]
    shape,strides = list(item["shape"]),list(item["strides"])
    if sample["retained_view"]:
        shape[0],shape[-1] = shape[-1],shape[0]
        strides[0],strides[-1] = strides[-1],strides[0]
    physical = bytes.fromhex(item["physical_hex"])
    source = image(item["dtype"],shape,strides,item["offset"],physical,is_view=sample["retained_view"])
    result = dict(input=sample,input_sha256=fixtures.digest(sample),source=source,
                  input_unchanged=True,torch_executed=False)
    factors = list(sample["factors"])
    invalid = sample["action"] == 1 and len(factors) < len(shape)
    rank=max(len(shape),len(factors))
    expanded_shape=[1]*(rank-len(shape))+shape
    expanded_strides=[0]*(rank-len(strides))+strides
    factors=[1]*(rank-len(factors))+factors
    target=[size*factor for size,factor in zip(expanded_shape,factors)]
    invalid = invalid or any(n<0 for n in target)
    if invalid:
        result.update(status="error",exception_type="RuntimeError",message="invalid repeat dimensions")
    else:
        need(rank<=64 and math.prod(target)<=16777216, "finite analytic corpus stays within declared native domain")
        width=item["width"]
        copied=bytearray()
        for coordinates in itertools.product(*(range(n) for n in target)):
            at=width*(item["offset"]+sum((i%n)*step for i,n,step in
                                            zip(coordinates,expanded_shape,expanded_strides)))
            copied.extend(physical[at:at+width])
        output=image(item["dtype"],target,fixtures.contiguous(target),0,bytes(copied))
        result.update(status="success",output=output,storage_independent=True,
            output_survives_source_mutation=True,output_survives_source_release=True,
            source_mutated_version=source["version"]+1)
    return result


def actual(torch, sample):
    item=sample["input"]
    dtype=getattr(torch,fixtures.DTYPES[item["dtype"]][0].split(".")[1])
    physical=bytearray.fromhex(item["physical_hex"])
    backing=torch.frombuffer(physical,dtype=dtype) if physical else torch.empty((0,),dtype=dtype)
    source=torch.as_strided(backing,item["shape"],item["strides"],item["offset"])
    if sample["retained_view"]:
        source=source.transpose(0,len(item["shape"])-1)
    before=snapshot(source,torch)
    result=dict(input=sample,input_sha256=fixtures.digest(sample),source=before,torch_executed=True)
    try:
        output=source.repeat(tuple(sample["factors"])) if sample["action"]==1 else torch.tile(source,tuple(sample["factors"]))
    except (IndexError,RuntimeError,OverflowError) as error:
        result.update(status="error",exception_type=type(error).__name__,message=str(error))
        need(snapshot(source,torch)==before,"actual rejection preserves entire source and Version")
        result["input_unchanged"]=True
        return result
    value=snapshot(output,torch)
    independent=output.untyped_storage()._cdata != source.untyped_storage()._cdata
    need(independent and not output.requires_grad and not output._is_view() and output._version==0,
         "actual repeat/tile returns a fresh independent nonview with Version zero")
    need(snapshot(source,torch)==before,"actual successful operation preserves entire source and Version")
    result.update(status="success",output=value,storage_independent=independent,input_unchanged=True)
    with torch.no_grad():
        source.fill_(0)
    need(source._version==before["version"]+1 and snapshot(output,torch)==value,
         "source mutation changes only its Version/storage and preserves returned copy")
    result.update(output_survives_source_mutation=True,source_mutated_version=source._version)
    del source,backing,physical
    gc.collect()
    need(snapshot(output,torch)==value,"independent actual result survives source release")
    result["output_survives_source_release"]=True
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--model-only",action="store_true")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "run the reference with isolated -I -B Python and enabled assertions")
    rows=fixtures.cases()
    need(fixtures.digest(rows)==fixtures.FROZEN_POPULATION_SHA256,"new complete frozen input population")
    sources=(Path(__file__).resolve(),HERE/"cases.py")
    source_files={p.name:sha(p.read_bytes()) for p in sources}
    torch=None
    if not args.model_only:
        lock=json.loads((ROOT/"compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
        os.environ["ATEN_CPU_CAPABILITY"]="avx2"
        for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
            os.environ[name]="1"
        import torch
        need(str(torch.__version__)==lock["version"]=="2.15.0+cpu"
             and torch.version.git_version==lock["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "actual fixed CPU Torch version and source build commit")
        need(all(getattr(torch.version,name,None) is None for name in ("cuda","hip","xpu")),
             "the actual reference is CPU only")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability()=="AVX2","actual fixed AVX2 dispatch")
    args.output.mkdir(parents=True,exist_ok=False)
    successes=errors=0
    with gzip.open(args.output/"observations.jsonl.gz","wt") as stream:
        for sample in rows:
            result=analytic(sample) if args.model_only else actual(torch,sample)
            stream.write(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
            successes+=result["status"]=="success"
            errors+=result["status"]=="error"
    need(source_files=={p.name:sha(p.read_bytes()) for p in sources},"entire reference source unchanged")
    report=dict(schema="heptatorch.rankn-repeat.reference.v1",
        status="MODEL_EXPECTATIONS_ONLY" if args.model_only else "PASS_ACTUAL_TORCH_FINITE_REFERENCE",
        cases=len(rows),successes=successes,errors=errors,population_sha256=fixtures.digest(rows),
        population_revision=fixtures.POPULATION_REVISION,previous_lost_population_identity_reused=False,
        coverage=fixtures.coverage(rows),source_files=source_files,
        observations_sha256=sha((args.output/"observations.jsonl.gz").read_bytes()),
        torch_executed=not args.model_only,torch_version=None if args.model_only else str(torch.__version__),
        torch_git=None if args.model_only else torch.version.git_version,executable=sys.executable,
        reference_scope="Analytic expectations only; no Torch executed." if args.model_only else
            "Actual fixed-version CPU Torch finite reference; complete wheel custody is a separate gate.",
        whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))


if __name__=="__main__":
    main()
