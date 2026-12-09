#!/usr/bin/env python3
"""Pinned CPU Torch reference for the unchanged 188 public empty-view fixtures."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import runpy
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FIXTURES="c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7"
CUSTODY="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORACLE="ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
LOCK="ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
WATCHED={}

def need(value,message):
    if not value:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,expected=None):
    p=Path(path).resolve(strict=True)
    raw=p.read_bytes()
    need(expected is None or sha(raw)==expected,"fixed reference input "+str(p))
    return raw

def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")

def module(path,name,expected):
    raw=read(path,expected);WATCHED[Path(path).resolve()]=raw
    s=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m)
    return m

def words(torch,tensor):
    need(tensor.dtype==torch.float32 and tensor.device.type=="cpu","actual CPU F32 values")
    return bytes(tensor.detach().contiguous().untyped_storage()) if tensor.numel() else b""

def geometry(tensor):
    return dict(shape=list(tensor.shape),strides=list(tensor.stride()),
        storage_bytes=tensor.untyped_storage().nbytes(),storage_offset_bytes=tensor.storage_offset()*4,
        version=tensor._version,requires_grad=tensor.requires_grad,numel=tensor.numel())

def case(torch,fixtures,spec):
    root=torch.tensor(struct.unpack("<4f",fixtures.ROOT_RAW),dtype=torch.float32,requires_grad=True)
    result=dict(name=spec["name"],family=spec["family"],rounds=[],backward_successes=0,
                saved_version_refusals=0,nonempty_bounds_refusals=0)
    if spec["family"]=="nonempty_bounds":
        observed=None;error=None
        try:observed=torch.as_strided(root,tuple(spec["shape"]),tuple(spec["strides"]),spec["offset"])
        except RuntimeError as exc:error=str(exc)
        if spec["accepted"]:
            need(error is None and observed is not None and observed.numel()==1
                 and observed.storage_offset()==3,"last legal nonempty Tensor is admitted by fixed Torch")
            raw=observed.detach().clone().view(torch.uint8).numpy().tobytes()
            need(raw==struct.pack("<f",2.0),"exact last legal nonempty value")
            result["accepted_logical_hex"]=raw.hex()
        else:
            need(observed is None and error is not None,"fixed Torch rejects all seven nonempty out-of-storage views")
            result["nonempty_bounds_refusals"]=1;result["exception"]=dict(type="RuntimeError",message=error)
        need(bytes(root.untyped_storage())==fixtures.ROOT_RAW and root._version==0,"nonempty boundary check preserves root")
        return result
    view=torch.as_strided(root,tuple(spec["shape"]),tuple(spec["strides"]),spec["offset"])
    initial=geometry(view)
    need(initial==dict(shape=list(spec["shape"]),strides=list(spec["strides"]),storage_bytes=16,
         storage_offset_bytes=spec["offset"]*4,version=0,requires_grad=True,numel=0),
         "exact fixed-Torch empty-view geometry and original Storage")
    if spec["retain"]:view.retain_grad()
    need(view.retains_grad==spec["retain"],"actual fixed-Torch retain state")
    output=view
    if spec["operation"]!="view":
        slope=0.01 if spec["operation"]=="fixed_leaky" else struct.unpack("<d",struct.pack("<Q",fixtures.ALPHA))[0]
        output=torch.nn.functional.leaky_relu(view,negative_slope=slope,inplace=False)
        got=geometry(output)
        need(got["shape"]==list(spec["shape"]) and got["numel"]==got["storage_bytes"]==got["storage_offset_bytes"]==0
             and got["requires_grad"] and got["version"]==0
             and output.untyped_storage()._cdata!=root.untyped_storage()._cdata,
             "actual fresh differentiable empty activation")
        result["output_geometry"]=got
    alias=None
    if spec["family"]=="saved_version" and spec["root_first"]:
        alias=torch.as_strided(root,(4,),(1,),0)
    if spec["root_first"]:
        del root
        root=None
    seed=torch.empty(tuple(spec["shape"]),dtype=torch.float32)
    need(seed.numel()==0,"exact empty cotangent")
    def backward(number):
        output.backward(seed,retain_graph=True)
        row=dict(round=number,root_gradient_hex=None,retained_gradient=None)
        if not spec["root_first"]:
            raw=root.grad.detach().contiguous().view(torch.uint8).numpy().tobytes()
            need(raw==bytes(16) and bytes(root.untyped_storage())==fixtures.ROOT_RAW
                 and root._version==0,"actual exact positive-zero root gradient and unchanged input")
            row["root_gradient_hex"]=raw.hex()
        if spec["retain"]:
            grad=view.grad
            need(grad is not None and list(grad.shape)==list(spec["shape"]) and grad.numel()==0
                 and grad.storage_offset()==0 and grad.untyped_storage().nbytes()==0
                 and grad._version==0 and not grad.requires_grad,"actual retained empty gradient")
            row["retained_gradient"]=dict(shape=list(grad.shape),strides=list(grad.stride()),
                storage_bytes=grad.untyped_storage().nbytes(),logical_hex="")
        need(geometry(view)==initial,"view metadata survives actual repeated backward")
        result["rounds"].append(row);result["backward_successes"]+=1
    if spec["family"]=="positive":
        for number in (1,2,3):backward(number)
    else:
        if spec["timing"]=="after_first":backward(1)
        target=alias if spec["root_first"] else root
        with torch.no_grad():target.add_(1.0)
        need(bytes(target.untyped_storage())==fixtures.ROOT_AFTER_ADD_ONE
             and target._version==view._version==1,"real in-place public mutation and shared Version")
        errors=[]
        for number in (1,2):
            error=None
            try:output.backward(seed,retain_graph=True)
            except RuntimeError as exc:error=str(exc)
            need(error is not None and "modified by an inplace operation" in error,
                 "actual SavedTensor version mismatch refused on every attempt")
            errors.append(dict(round=number,type="RuntimeError",message=error));result["saved_version_refusals"]+=1
        result["saved_version_exceptions"]=errors
        result["mutated_root_hex"]=fixtures.ROOT_AFTER_ADD_ONE.hex();result["shared_version"]=1
    result["view_geometry"]=geometry(view)
    result["root_first_python_reference_released"]=spec["root_first"]
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    completed=[]
    try:
        need(__debug__ and not sys.flags.optimize,"all reference predicates enabled")
        fixtures=module(HERE/"fixtures.py","empty_saved_reference_fixtures",FIXTURES)
        custody=module(ROOT/"tests/pinned_reference_custody.py","empty_saved_reference_custody",CUSTODY)
        WATCHED[Path(__file__).resolve()]=read(Path(__file__))
        support=ROOT/"tests/pytorch_oracle.py";WATCHED[support]=read(support,ORACLE)
        lock=ROOT/"compatibility/pytorch-oracle-lock.json";WATCHED[lock]=read(lock,LOCK)
        capsule=a.output/"reference-capsule";capsule.mkdir()
        capture=custody.begin_torch_capture(capsule)
        saved_argv=sys.argv
        try:
            need(Path.cwd().resolve()==ROOT,"original repository cwd for unchanged strict oracle")
            sys.argv=[str(support),str(a.output/"NO_NATIVE_EXECUTABLE"),str(a.output/"oracle-error.json"),str(lock)]
            original=runpy.run_path(str(support),run_name="heptatorch_empty_saved_view_original_reference")
        finally:
            sys.argv=saved_argv;custody.finish_torch_capture(capture)
        torch=original["torch"];provenance=original["PROVENANCE"]
        need(provenance["status"]=="PASS" and len(provenance["checks"])==11 and all(provenance["checks"].values()),
             "unchanged original eleven strict provenance predicates")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,
             "original pinned CPU AVX2 and one thread")
        dump(a.output/"oracle-provenance.json",provenance)
        receipt=custody.record_reference(ROOT,capsule,torch,provenance,False)
        need(all(x["bytes"]==0 for x in receipt["import_streams"].values()),
             "both actual Torch import streams are empty")
        installed=custody.capture_wheel_entities(ROOT,capsule,receipt["actual_process"])
        plan=fixtures.cases();dump(a.output/"cases.json",plan)
        handle=(a.output/"case-results.jsonl").open("x")
        for index,spec in enumerate(plan):
            dump(a.output/"current-case.json",dict(index=index,case=spec))
            row=case(torch,fixtures,spec);row["index"]=index
            handle.write(json.dumps(row,sort_keys=True)+"\n");handle.flush();completed.append(row)
            if index%32==0:print(json.dumps(dict(stage="fixed-Torch-empty-view-reference",completed=index+1,total=188)),flush=True)
        handle.close()
        observed=dict(cases=len(completed),positive_cases=sum(x["family"]=="positive" for x in completed),
            version_cases=sum(x["family"]=="saved_version" for x in completed),
            bounds_cases=sum(x["family"]=="nonempty_bounds" for x in completed),
            backward_successes=sum(x["backward_successes"] for x in completed),
            saved_version_refusals=sum(x["saved_version_refusals"] for x in completed),
            nonempty_bounds_refusals=sum(x["nonempty_bounds_refusals"] for x in completed))
        need(observed=={k:v for k,v in fixtures.EXPECTED.items() if k!="stale_handle_refusals"},
             "complete unchanged 188 reference fixture denominator")
        custody.finish_wheel_entities(installed,custody.actual_process(Path(__file__).resolve()))
        snapshot=a.output/"source-inputs";snapshot.mkdir();sources={}
        for path,before in WATCHED.items():
            need(read(path)==before,"reference source input unchanged")
            dest=snapshot/(sha(before)+".bin");dest.write_bytes(before)
            sources[str(path)]=dict(bytes=len(before),sha256=sha(before),snapshot=str(dest.relative_to(a.output)))
        dump(a.output/"source-input-manifest.json",sources)
        result=dict(schema="heptatorch.empty-view-fixed-Torch-reference.v1",
            status="PASS_FIXED_TORCH_EMPTY_VIEW_REFERENCE",counts=observed,
            fixture_source_sha256=FIXTURES,reader_source_sha256=sha(read(Path(__file__))),
            original_oracle_source_sha256=ORACLE,original_eleven_checks_unchanged=True,
            oracle_provenance=provenance,allow_unverified_local=False,
            actual_process=receipt["actual_process"],source_inputs=sources,
            fixed_Torch_executed=True,native_executed=False,case_results_sha256=sha(read(a.output/"case-results.jsonl")),
            cases_sha256=sha(read(a.output/"cases.json")),reference_inputs_sha256=sha(read(capsule/"reference-inputs.json")),
            installed_before_sha256=sha(read(capsule/"installed-before.json")),
            installed_after_sha256=sha(read(capsule/"installed-after.json")),
            full_original_installed_wheel_custody=True,shared_lock_required=True,
            native_stale_handle_commands_not_Torch_comparable=752,
            native_reference_comparison_completed=False,full_pytorch_rewrite_complete=False)
        dump(a.output/"report.json",result)
        print(json.dumps(dict(status=result["status"],counts=observed,report_sha256=sha(read(a.output/"report.json"))),sort_keys=True),flush=True)
    except BaseException as e:
        dump(a.output/"failure.json",dict(status="FAIL",completed_cases=len(completed),
            exception=type(e).__name__,message=str(e),traceback=traceback.format_exc(),
            original_native_pass_reclassified=False))
        raise

if __name__=="__main__":main()
