#!/usr/bin/env python3
"""Capture actual pinned CPU Torch; no HIA function or model is imported."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
        raise RuntimeError("use the private CPython3.12 -I -B interpreter")
    custody = load(ROOT/"tests/unified_owned_sgd_v1/gate_support.py","axis231_custody")
    inputs = custody.Inputs()
    for path in (Path(__file__).resolve(),ROOT/"tests/unified_owned_sgd_v1/gate_support.py",
                 ROOT/"tests/rankn_logical_reduce230_v1/cases.py"):
        inputs.read(path)
    recipes = custody.module(HERE/"cases.py","axis231_recipes",inputs)
    for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[name]="1"
    args.output.mkdir(parents=True,exist_ok=False)
    started = time.monotonic()
    torch,helper,anchor,installed_before = custody.actual_torch(inputs,args.wheel.absolute())
    custody.dump(args.output/"installed-before.json",installed_before)
    dtype_ids = {getattr(torch,name):dtype for dtype,name in recipes.NAMES.items()}

    def snapshot(value):
        # Observe storage directly. clone()/to() would normalize noncanonical
        # Bool input bytes and could hide the actual output representation.
        physical = bytes(value.untyped_storage())
        shape,strides,offset,width = list(value.shape),list(value.stride()),value.storage_offset(),value.element_size()
        raw = bytearray()
        for coordinate in itertools.product(*(range(size) for size in shape)):
            at = width*(offset+sum(index*stride for index,stride in zip(coordinate,strides)))
            custody.need(0<=at<=len(physical)-width,"observed logical address stays in actual Storage")
            raw.extend(physical[at:at+width])
        custody.need(len(raw)==value.numel()*width,"complete raw logical observation extent")
        return dict(dtype=dtype_ids[value.dtype],shape=shape,strides=strides,
            offset=offset,numel=value.numel(),width=width,logical_hex=raw.hex(),storage_bytes=len(physical),
            requires_grad=value.requires_grad,is_view=bool(value._is_view()),version=value._version)

    def operate(value,config):
        axes = config["dim"]
        dim = None if axes is None else axes[0] if config["form"]=="int" else tuple(axes)
        if config["action"]==3:
            return torch.count_nonzero(value,dim=dim)
        return getattr(torch,config["name"])(value,dim=dim,keepdim=config["keepdim"])

    def observe_result(result,source,config):
        seen = snapshot(result)
        custody.need(seen["dtype"]==(2 if config["action"]==3 else 1)
                     and not seen["requires_grad"] and not seen["is_view"]
                     and result.grad_fn is None and seen["version"]==0,
                     "actual fresh nondifferentiable output")
        custody.need(result.untyped_storage()._cdata!=source.untyped_storage()._cdata,
                     "output has independent actual Storage")
        return seen

    rows,observations = recipes.cases(),[]
    numerical_calls = 0
    for index,row in enumerate(rows):
        original = bytes.fromhex(row["physical_hex"])
        backing = bytearray(original)
        root = torch.frombuffer(backing,dtype=getattr(torch,recipes.NAMES[row["dtype"]]))
        value = torch.as_strided(root,row["shape"],row["strides"],row["offset"]).detach()
        ar = recipes.alias_recipe(row)
        alias = torch.as_strided(value,ar["shape"],ar["strides"],ar["offset"]).detach()
        before,alias_before = snapshot(value),snapshot(alias)
        outputs = []
        for config in recipes.reductions(row):
            result,alias_result = operate(value,config),operate(alias,config)
            outputs.append(dict(config,result=observe_result(result,value,config),
                                alias_result=observe_result(alias_result,alias,config)))
            numerical_calls += 2
        custody.need(before==snapshot(value) and alias_before==snapshot(alias),"input metadata unchanged")
        custody.need(bytes(backing)==original==bytes(value.untyped_storage())==bytes(alias.untyped_storage()),
                     "every raw input byte unchanged")
        observations.append(dict(input=row,source=before,alias=alias_before,reductions=outputs))
        if (index+1)%50==0:
            print(json.dumps(dict(stage="actual-axis-Torch",completed=index+1,cases=len(rows))),flush=True)

    grad_observations,grad_calls = [],0
    for row in recipes.grad_input_cases():
        original = bytes.fromhex(row["physical_hex"])
        backing = bytearray(original)
        root = torch.frombuffer(backing,dtype=getattr(torch,recipes.NAMES[row["dtype"]]))
        leaf = torch.as_strided(root,row["shape"],row["strides"],row["offset"]).detach().requires_grad_(True)
        view = torch.as_strided(leaf,row["view_shape"],row["view_strides"],row["offset"])
        before = [snapshot(leaf),snapshot(view)]
        node_kind = type(view.grad_fn).__name__
        targets = []
        for name,value in (("leaf",leaf),("view",view)):
            outputs = []
            for config in recipes.reductions(row):
                outputs.append(dict(config,result=observe_result(operate(value,config),value,config)))
                grad_calls += 1
            targets.append(dict(target=name,reductions=outputs))
        custody.need([snapshot(leaf),snapshot(view)]==before and leaf.grad is None
                     and type(view.grad_fn).__name__==node_kind and bytes(backing)==original,
                     "leaf/view graph kind, gradients, versions and physical bytes preserved")
        grad_observations.append(dict(input=row,source=before[0],view=before[1],targets=targets,
                                      view_grad_fn=node_kind,leaf_grad_none=True))

    refused = []
    for config in recipes.invalid_axes():
        row = recipes.base.recipe(0,config["rank"],"dense","mixed")
        backing = bytearray.fromhex(row["physical_hex"])
        root = torch.frombuffer(backing,dtype=torch.float32)
        value = torch.as_strided(root,row["shape"],row["strides"],row["offset"])
        before = snapshot(value)
        try:
            operate(value,config)
        except (IndexError,RuntimeError) as error:
            refused.append(dict(input=config,error_type=type(error).__name__,error=str(error)))
        else:
            raise AssertionError("actual Torch must reject invalid/duplicate normalized axes")
        custody.need(snapshot(value)==before,"failed actual reduction leaves input unchanged")

    packed_rows = b"".join((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode() for row in observations)
    packed = gzip.compress(packed_rows,compresslevel=9,mtime=0)
    grad_raw = (json.dumps(grad_observations,sort_keys=True,allow_nan=False)+"\n").encode()
    refused_raw = (json.dumps(refused,sort_keys=True,allow_nan=False)+"\n").encode()
    (args.output/"observations.jsonl.gz").write_bytes(packed)
    (args.output/"grad-observations.json").write_bytes(grad_raw)
    (args.output/"refused-observations.json").write_bytes(refused_raw)
    installed_after = helper.installed_members(torch,anchor)
    custody.need(installed_before==installed_after,"all installed official Torch members unchanged")
    custody.dump(args.output/"installed-after.json",installed_after)
    inputs.recheck()
    report = dict(schema="heptatorch.rankn-logical231.reference.v1",status="PASS_PINNED_TORCH_REFERENCE",
        cases=len(rows),reduction_calls=numerical_calls,cases_sha256=recipes.digest(rows),
        native_reduction_population=sum(len(row["reductions"]) for row in observations),
        grad_input_cases=len(grad_observations),grad_input_reduction_calls=grad_calls,
        grad_observations=custody.identity(grad_raw),grad_cases_sha256=recipes.digest(recipes.grad_input_cases()),
        refused_cases=len(refused),refused_observations=custody.identity(refused_raw),
        observations=custody.identity(packed_rows),observations_archive=custody.identity(packed),
        logical_snapshot_method="direct actual Storage bytes and metadata; no cloning/casting",
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        official_wheel=custody.WHEEL,installed_members=installed_before["count"],
        complete_installed_members_unchanged=True,cpu_capability=torch.backends.cpu.get_cpu_capability(),
        process_id=os.getpid(),executable=sys.executable,python_version=sys.version,inputs=inputs.records,
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,
        elapsed_seconds=time.monotonic()-started)
    custody.dump(args.output/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
