#!/usr/bin/env python3
"""Capture actual pinned CPU Torch clone/backward states and process custody."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
import warnings

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def need(ok,message):
    if not ok: raise ValueError(message)


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inventory():
    lock=json.loads((HERE/"inputs-lock.json").read_text())
    names=["tests/rankn_clone_autograd_v1/"+n for n in ("cases.py","reference.py","inputs-lock.json")]
    names+=list(lock["inherited_sources"])
    result={name:file_hash(ROOT/name) for name in names}
    need(all(result[name]==expected for name,expected in lock["inherited_sources"].items()),"unchanged complete inherited helpers")
    need(result["tests/rankn_clone_autograd_v1/cases.py"]==lock["cases_source_sha256"],"entire frozen recipe generator")
    return result


def observe(torch,custody,cases,row):
    leaf,backing=custody.make_tensor(torch,row["leaf"])
    leaf.requires_grad_(True)
    seeds=[custody.make_tensor(torch,recipe) for recipe in row["seeds"]]
    views=[]; copied=None
    def tensor(value):
        if value is None: return None
        result=custody.snapshot(value,0,leaf)
        result["identity"]=custody.identity(value,leaf)
        result["identity"].update(is_leaf=value.is_leaf,retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result
    def warning_rows(captured):
        return [dict(category=w.category.__name__,message=str(w.message),filename=w.filename,lineno=w.lineno) for w in captured]
    def state(index=None):
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            gradient=leaf.grad
            view_gradients=[value.grad for value in views]
            copy_gradient=None if copied is None else copied.grad
        return dict(leaf=tensor(leaf),views=[tensor(value) for value in views],copy=tensor(copied),
            leaf_gradient=tensor(gradient),view_gradients=[tensor(value) for value in view_gradients],
            copy_gradient=tensor(copy_gradient),seed=None if index is None else tensor(seeds[index][0]),
            observation_warnings=warning_rows(captured))
    before=state(); seeds_before=[tensor(seed) for seed,_ in seeds]; constructions=[]
    for geometry in row["views"]:
        source=views[-1] if views else leaf
        views.append(source.as_strided(geometry["shape"],geometry["strides"],geometry["offset"]))
        constructions.append(state())
    source=views[-1] if views else leaf
    copied=source.clone(memory_format=torch.preserve_format if row["format"]==0 else torch.contiguous_format)
    after_construct=state()
    need(not copied._is_view() and copied._base is None and copied.requires_grad and not copied.is_leaf
         and type(copied.grad_fn).__name__=="CloneBackward0","actual independent CloneBackward result")
    need(copied.untyped_storage()._cdata!=source.untyped_storage()._cdata,"actual independent copied Storage, including empty outputs")
    need(after_construct["leaf"]==before["leaf"],"clone preserves all root bytes, Version and identities")
    attempts=[]
    for index,(seed,external) in enumerate(seeds):
        current=dict(index=index,retain_graph=row["retain_graph"][index],before=state(index))
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            try: copied.backward(seed,retain_graph=row["retain_graph"][index],create_graph=False)
            except (RuntimeError,IndexError,ValueError,TypeError,OverflowError) as error:
                current.update(status="error",exception_type=type(error).__name__,message=str(error))
            else: current["status"]="success"
        current["warnings"]=warning_rows(captured); current["after"]=state(index)
        if index==row["clear_after"]:
            leaf.grad=None; current["after_clear"]=state(index)
        attempts.append(current)
    final=state(); seeds_after=[tensor(seed) for seed,_ in seeds]
    need(seeds_before==seeds_after and final["leaf"]==before["leaf"] and final["copy"]==after_construct["copy"]
         and final["views"]==after_construct["views"],"full source, copy, view and seed states unchanged by backward/clear")
    need(bytes(backing).hex()==row["leaf"]["physical_hex"]
         and all(bytes(raw).hex()==recipe["physical_hex"] for (_,raw),recipe in zip(seeds,row["seeds"])),
         "all original external backing bytes retained unchanged")
    return dict(id=row["id"],recipe_sha256=cases.digest(row),actual_torch_executed=True,
        initial=before,constructions=constructions,after_construct=after_construct,backward=attempts,
        final=final,seeds_before=seeds_before,seeds_after=seeds_after,calls=1+len(views)+len(attempts),source_immutable=True)


def collect(output):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,"isolated actual Python -I -B")
    started=time.monotonic(); before=inventory(); fixed=json.loads((HERE/"inputs-lock.json").read_text())
    cases=module(HERE/"cases.py","clone_actual_cases"); rows=cases.cases()
    need(cases.digest(rows)==fixed["cases_sha256"],"entire fixed actual population")
    pin=module(HERE.parent/"rankn_float_unary_v1/reference_identity.py","clone_actual_identity")
    custody=module(HERE.parent/"rankn_expand_v1/reference.py","clone_actual_storage")
    lock_path=ROOT/"build/strict-oracle.lock"; lock_path.parent.mkdir(parents=True,exist_ok=True)
    completed=0
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1); torch.set_num_interop_threads(1)
        members=dict(members={name:dict(bytes=extent,sha256=digest) for name,(extent,digest) in pin.MEMBERS.items()})
        loaded_before=pin.loaded_members(torch,members); calls=success=errors=0
        try:
            with (output/"observations.jsonl.gz").open("xb") as raw,gzip.GzipFile(fileobj=raw,mode="wb",mtime=0) as stream:
                for row in rows:
                    value=observe(torch,custody,cases,row); stream.write(cases.canonical(value)+b"\n")
                    completed+=1; calls+=value["calls"]
                    success+=sum(item["status"]=="success" for item in value["backward"])
                    errors+=sum(item["status"]=="error" for item in value["backward"])
                    if completed%32==0: print(json.dumps(dict(stage="actual-torch-clone",cases=completed,calls=calls)),flush=True)
            loaded_after=pin.loaded_members(torch,members)
            need(loaded_before==loaded_after and inventory()==before,"all reference producers and loaded Torch members unchanged")
            report=dict(schema="heptatorch.rankn-clone-autograd.reference.v1",status="PASS_ACTUAL_PINNED_TORCH_REFERENCE",
                cases=completed,calls=calls,clone_calls=completed,backward_success=success,backward_errors=errors,
                coverage=cases.coverage(rows),cases_sha256=cases.digest(rows),source_files=before,
                observations_sha256=file_hash(output/"observations.jsonl.gz"),torch_version=str(torch.__version__),
                torch_git=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),torch_config=torch.__config__.show(),
                execution_environment={key:os.environ.get(key) for key in ("ATEN_CPU_CAPABILITY","MKL_CBWR","MKL_ENABLE_INSTRUCTIONS","OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS")},
                threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
                loaded_members_before=loaded_before,loaded_members_after=loaded_after,
                process_id=os.getpid(),python=sys.version,interpreter=str(Path(sys.executable).resolve()),
                actual_torch_executed=True,native_executed=False,full_wheel_and_installation_custody=False,
                full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
            (output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
            print(json.dumps({k:report[k] for k in ("status","cases","calls","backward_success","backward_errors")}),flush=True)
        except BaseException:
            (output/"failure.json").write_text(json.dumps(dict(completed=completed,traceback=traceback.format_exc()),indent=2)+"\n")
            raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python",type=Path)
    parser.add_argument("--child",action="store_true")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    if args.child:
        need(args.python is None and args.output.is_dir(),"captured child output directory")
        collect(args.output); return
    need(args.python is not None,"explicit pinned Torch interpreter")
    args.output.mkdir(parents=True,exist_ok=False)
    before=inventory(); environment=dict(os.environ)
    environment.update(ATEN_CPU_CAPABILITY="avx2",MKL_CBWR="COMPATIBLE",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    environment.pop("MKL_ENABLE_INSTRUCTIONS",None)
    # Preserve the supplied virtual-environment entry point. Resolving its
    # interpreter symlink would select the host's different site-packages.
    command=[str(args.python.absolute()),"-I","-B",str(Path(__file__).resolve()),"--child","--output",str(args.output.resolve())]
    started=time.monotonic()
    with (args.output/"stdout.txt").open("xb") as stdout,(args.output/"stderr.txt").open("xb") as stderr:
        process=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,env=environment,check=False,timeout=900)
    receipt=dict(command=command,exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,
        elapsed_seconds=time.monotonic()-started,source_files_before=before,source_files_after=inventory(),
        stdout_sha256=file_hash(args.output/"stdout.txt"),stderr_sha256=file_hash(args.output/"stderr.txt"))
    (args.output/"process.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    need(receipt["source_files_before"]==receipt["source_files_after"],"supervised producer files unchanged")
    need(process.returncode==0,("actual Torch process failed",process.returncode))
    report=json.loads((args.output/"report.json").read_text())
    print(json.dumps({key:report[key] for key in ("status","cases","calls","backward_success","backward_errors")}))


if __name__=="__main__": main()
