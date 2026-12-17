#!/usr/bin/env python3
"""Actual CloneBackward after source data mutation through a no-AD alias."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings

HERE=Path(__file__).resolve().parent
import importlib.util
spec=importlib.util.spec_from_file_location("clone_mutation_reference_helpers",HERE/"reference.py")
common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
cases=common.module(HERE/"cases.py","clone_mutation_fixed_cases")

def selected():
    names=[]
    for rank in (5,64):
        for source in (f"direct-r{rank:02d}",f"view-r{rank:02d}-d1-transpose",f"view-r{rank:02d}-d8-transpose"):
            names.extend(source+f"-m{mode}" for mode in (0,1))
    rows={r["id"]:r for r in cases.cases()}
    return [rows[name] for name in names]

def inventory():
    return dict(main=common.inventory(),mutation_source_sha256=common.file_hash(Path(__file__)))

def observe(torch,custody,row):
    leaf,raw=custody.make_tensor(torch,row["leaf"])
    alias=leaf.detach()
    leaf.requires_grad_(True)
    seed,seed_raw=custody.make_tensor(torch,row["seeds"][0]);views=[]
    for geometry in row["views"]:
        parent=views[-1] if views else leaf
        views.append(parent.as_strided(geometry["shape"],geometry["strides"],geometry["offset"]))
    source=views[-1] if views else leaf
    copied=source.clone(memory_format=torch.preserve_format if row["format"]==0 else torch.contiguous_format)
    def tensor(value):
        if value is None:return None
        result=custody.snapshot(value,0,leaf);result["identity"]=custody.identity(value,leaf)
        result["identity"].update(is_leaf=value.is_leaf,retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result
    def state():
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            grads=[v.grad for v in views];cg=copied.grad;lg=leaf.grad
        return dict(leaf=tensor(leaf),views=[tensor(v) for v in views],copy=tensor(copied),
            leaf_gradient=tensor(lg),view_gradients=[tensor(g) for g in grads],copy_gradient=tensor(cg),seed=tensor(seed),
            observation_warnings=[dict(category=w.category.__name__,message=str(w.message)) for w in captured])
    before=state();alias.fill_(9);del alias
    mutated=state();copied.backward(seed,retain_graph=False,create_graph=False);after=state()
    common.need(mutated["copy"]==before["copy"]==after["copy"],"actual independent copy survives source mutation")
    common.need(mutated["leaf"]["version"]==before["leaf"]["version"]+1
        and mutated["leaf"]["physical_hex"]!=before["leaf"]["physical_hex"],"actual source data and shared Version changed")
    common.need(mutated["leaf"]==after["leaf"] and mutated["seed"]==after["seed"],"actual backward preserves source/seed")
    return dict(id=row["id"],recipe_sha256=cases.digest(row),actual_torch_executed=True,fill_value=9,
        before=before,mutated=mutated,after=after,calls=3+len(views))

def collect(output):
    common.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,"isolated actual interpreter")
    before=inventory();pin=common.module(HERE.parent/"rankn_float_unary_v1/reference_identity.py","clone_mutation_identity")
    custody=common.module(HERE.parent/"rankn_expand_v1/reference.py","clone_mutation_storage")
    with (common.ROOT/"build/strict-oracle.lock").open("a+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1);torch.set_num_interop_threads(1)
        members=dict(members={name:dict(bytes=size,sha256=digest) for name,(size,digest) in pin.MEMBERS.items()})
        loaded=pin.loaded_members(torch,members)
        observations=[observe(torch,custody,row) for row in selected()]
        common.need(pin.loaded_members(torch,members)==loaded and inventory()==before,"all actual code and Torch members stable")
        (output/"observations.json").write_bytes(cases.canonical(observations)+b"\n")
        report=dict(status="PASS_ACTUAL_TORCH_CLONE_AFTER_SOURCE_MUTATION",cases=len(observations),
            calls=sum(row["calls"] for row in observations),source_files=before,loaded_members=loaded,
            torch_version=str(torch.__version__),torch_git=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),
            observations_sha256=common.file_hash(output/"observations.json"),actual_torch_executed=True,native_executed=False)
        (output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")

def read(path):
    report=json.loads((path/"report.json").read_bytes());process=json.loads((path/"process.json").read_bytes())
    common.need(report["status"]=="PASS_ACTUAL_TORCH_CLONE_AFTER_SOURCE_MUTATION" and report["cases"]==12
        and report["source_files"]==inventory() and report["torch_version"]=="2.15.0+cpu" and report["cpu_capability"]=="AVX2",
        "complete actual mutation population and producer identity")
    common.need(process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"],"complete actual mutation child")
    for name in ("stdout","stderr"):
        common.need(common.file_hash(path/(name+".txt"))==process[name+"_sha256"],"whole actual mutation process stream")
    common.need(common.file_hash(path/"observations.json")==report["observations_sha256"],"whole actual mutation observations")
    observed=json.loads((path/"observations.json").read_bytes());rows=selected()
    common.need(len(observed)==len(rows)==12 and all(r["id"]==a["id"] and cases.digest(r)==a["recipe_sha256"]
        and a["actual_torch_executed"] for r,a in zip(rows,observed)),"fixed whole actual mutation fixtures")
    return rows,observed,report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--python",type=Path)
    p.add_argument("--child",action="store_true");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    if a.child: collect(a.output);return
    common.need(a.python is not None,"explicit pinned interpreter")
    a.output.mkdir(parents=True,exist_ok=False);before=inventory();environment=dict(os.environ)
    environment.update(ATEN_CPU_CAPABILITY="avx2",MKL_CBWR="COMPATIBLE",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    environment.pop("MKL_ENABLE_INSTRUCTIONS",None)
    command=[str(a.python.absolute()),"-I","-B",str(Path(__file__).resolve()),"--child","--output",str(a.output.resolve())]
    with (a.output/"stdout.txt").open("xb") as stdout,(a.output/"stderr.txt").open("xb") as stderr:
        process=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,env=environment,timeout=300,check=False)
    receipt=dict(command=command,exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,
        source_files_before=before,source_files_after=inventory(),
        stdout_sha256=common.file_hash(a.output/"stdout.txt"),stderr_sha256=common.file_hash(a.output/"stderr.txt"))
    (a.output/"process.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    common.need(process.returncode==0 and before==inventory(),("complete actual mutation execution",process.returncode))
    print(json.dumps({k:v for k,v in read(a.output)[2].items() if k in ("status","cases","calls")}))

if __name__=="__main__":main()
