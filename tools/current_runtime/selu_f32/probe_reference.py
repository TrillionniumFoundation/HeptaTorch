#!/usr/bin/env python3
"""Strict reference-only SELU exploration before any native numerical execution.

The original eleven provenance checks and all 12,567 installed wheel members
are checked before and after. This process produces no native qualification.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"

def load(path, expected, name, sources):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    sources[str(path)] = dict(sha256=expected, bytes=len(raw))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and Path.cwd() == ROOT and "torch" not in sys.modules
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / "NO_BYTECODE_CACHE"
    sys.pycache_prefix = str(cache)
    sources = {str(Path(__file__)):dict(sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())}
    strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                  STRICT, "selu_original_strict_reference", sources)
    custody = load(ROOT / "tests/pinned_reference_custody.py", CUSTODY,
                   "selu_original_wheel_custodian", sources)
    state = dict(custody=custody, sources=sources, cache=cache)
    result = dict(schema="heptatorch.selu-f32.strict-reference-probe.v1",
        status="RUNNING", native_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with args.oracle_lock.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            torch = strict.start_oracle(state, args.output)
            def words(t):
                raw = strict.logical_raw(t)
                return [struct.unpack_from("<I", raw, p)[0] for p in range(0,len(raw),4)]
            inputs = [0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,
                      0x00800000,0x80800000,0x7f7fffff,0xff7fffff,
                      0x7f800000,0xff800000,0x7f800001,0xff800001,0x7fc00042,0xffc000ef]
            for value in (2**-24,2**-12,0.125,0.5,1.0,1.1924312,2.0,4.0,8.0,
                          8.66434,10.0,20.0,32.0,64.0,87.33655,88.72284,103.97208,128.0):
                for sign in (1,-1):
                    center=struct.unpack("<I",struct.pack("<f",sign*value))[0]
                    inputs.extend((center-1,center,center+1))
            inputs.extend((0x7f73a597+delta)^sign for delta in (-1,0,1) for sign in (0,0x80000000))
            inputs=list(dict.fromkeys(inputs))
            alpha=1.6732632423543772848170429916717
            scale=1.0507009873554804934193349852946
            constants=dict(alpha_f64=alpha,scale_f64=scale,
                alpha_f32_word=struct.unpack("<I",struct.pack("<f",alpha))[0],
                scale_f32_word=struct.unpack("<I",struct.pack("<f",scale))[0],
                negative_coefficient_words=words(torch.tensor(alpha,dtype=torch.float32)*
                                                torch.tensor(scale,dtype=torch.float32)))
            numeric=[]
            for extent in (1,7,8,15,16,17,31,32,33):
                for word in inputs:
                    raw=struct.pack("<I",word)*extent
                    x=strict.tensor(torch,raw).requires_grad_()
                    y=torch.nn.functional.selu(x)
                    saved=y.grad_fn._saved_self
                    assert saved is x and words(saved)==[word]*extent
                    for seed_word in (0,0x80000000,0x3f800000,0xbf800000,0x7f800000):
                        seed=strict.tensor(torch,struct.pack("<I",seed_word)*extent)
                        grad,=torch.autograd.grad(y,x,seed,retain_graph=True)
                        z=x.detach()
                        lower=torch.ops.aten.elu.default(z,alpha,scale,1.0)
                        lower_grad=torch.ops.aten.elu_backward.default(seed,alpha,scale,1.0,False,z)
                        assert words(y)==words(lower) and words(grad)==words(lower_grad)
                        composed=torch.nn.functional.elu(z,alpha)*scale
                        numeric.append(dict(extent=extent,input_word=word,seed_word=seed_word,
                            output_words=words(y),gradient_words=words(grad),
                            alpha_only_elu_then_scale_words=words(composed),
                            saved_alpha=y.grad_fn._saved_alpha,
                            saved_scale=y.grad_fn._saved_scale,
                            saved_input_scale=y.grad_fn._saved_input_scale,
                            saved_field_names=sorted(name for name in dir(y.grad_fn) if name.startswith("_saved_"))))
            strict.dump(args.output/"numeric.json", numeric)
            mixed=[]
            pattern=[0x3f800000,0xbf800000,0,0x80000000,0x7f800000,0xff800000,0x7fc00042,0xff800001]
            seed_pattern=[0x3f800000,0xbf800000,0,0x80000000,0x7f800000,0xff800000,0x7fc00042]
            for extent in (1,7,8,15,16,17,31,32,33,65):
                for offset in range(len(pattern)):
                    xwords=[pattern[(i+offset)%len(pattern)] for i in range(extent)]
                    gwords=[seed_pattern[(i+offset)%len(seed_pattern)] for i in range(extent)]
                    x=strict.tensor(torch,b"".join(struct.pack("<I",v) for v in xwords)).requires_grad_()
                    seed=strict.tensor(torch,b"".join(struct.pack("<I",v) for v in gwords))
                    y=torch.nn.functional.selu(x)
                    grad,=torch.autograd.grad(y,x,seed,retain_graph=True)
                    mixed.append(dict(extent=extent,offset=offset,input_words=xwords,seed_words=gwords,
                        output_words=words(y),gradient_words=words(grad)))
            strict.dump(args.output/"mixed.json",mixed)
            geometries=[
                ("direct-scalar",(),(),1,True),
                ("direct-empty",(0,),(1,),0,True),
                ("direct-tail17",(17,),(1,),17,True),
                ("dense-singleton",(2,1,3),(1,100,2),6,False),
                ("overlap",(33,3),(0,1),3,False),
                ("gapped",(3,4),(8,2),23,False),
                ("empty-view",(2,0),(1,2),4,False),
                ("channels-last",(2,3,2,2),(12,1,6,3),24,False)]
            geometry=[]
            for label,shape,stride,extent,direct in geometries:
                root=torch.full((extent,),0.5,dtype=torch.float32)
                if direct:root=root.reshape(shape)
                root.requires_grad_()
                x=root if direct else torch.as_strided(root,shape,stride,0)
                x.retain_grad()
                seed=torch.empty_strided(shape,stride,dtype=torch.float32).fill_(2)
                y=torch.nn.functional.selu(x)
                saved=y.grad_fn._saved_self
                row=dict(name=label,input=strict.snapshot(x),seed=strict.snapshot(seed),
                    output=strict.snapshot(y),saved=strict.snapshot(saved),
                    saved_aliases_input_storage=saved.untyped_storage()._cdata==x.untyped_storage()._cdata,
                    grad_fn=type(y.grad_fn).__name__,rounds=[])
                first_leaf=None
                for number in range(2):
                    y.backward(seed,retain_graph=True)
                    row["rounds"].append(dict(round=number+1,root=strict.snapshot(root.grad),
                        retained=strict.snapshot(x.grad),same_leaf_gradient_object=first_leaf is root.grad))
                    if first_leaf is None:first_leaf=root.grad
                geometry.append(row)
            strict.dump(args.output/"geometry.json", geometry)
            mutations=[]
            for label,shape,stride,extent,direct in geometries:
                for kind in ("input","saved-input","output"):
                    root=torch.full((extent,),0.5,dtype=torch.float32)
                    if direct:root=root.reshape(shape)
                    root.requires_grad_()
                    x=root if direct else torch.as_strided(root,shape,stride,0)
                    y=torch.nn.functional.selu(x)
                    target={"input":root,"saved-input":y.grad_fn._saved_self,"output":y}[kind]
                    before_version=target._version
                    mutation_error=None
                    try:
                        with torch.no_grad():target.add_(1)
                    except RuntimeError as exc:mutation_error=str(exc)
                    error=None
                    try:y.backward(torch.ones_like(y))
                    except RuntimeError as exc:error=str(exc)
                    mutations.append(dict(name=label,kind=kind,error=error,mutation_error=mutation_error,
                        succeeded=error is None,version_before=before_version,version_after=target._version,
                        gradient=None if root.grad is None else strict.snapshot(root.grad)))
            same_view=[]
            for label,shape,stride,extent,direct in geometries:
                for old_first in (False,True):
                    root=torch.full((extent,),0.5,dtype=torch.float32)
                    if direct:root=root.reshape(shape)
                    root.requires_grad_()
                    x=root if direct else torch.as_strided(root,shape,stride,0)
                    old=torch.nn.functional.selu(x)
                    with torch.no_grad():root.add_(1)
                    old_error=None
                    if old_first:
                        try:old.backward(torch.ones_like(old),retain_graph=True)
                        except RuntimeError as exc:old_error=str(exc)
                    new=torch.nn.functional.selu(x)
                    if not old_first:
                        try:old.backward(torch.ones_like(old),retain_graph=True)
                        except RuntimeError as exc:old_error=str(exc)
                    new.backward(torch.ones_like(new),retain_graph=True)
                    same_view.append(dict(name=label,old_first=old_first,old_error=old_error,
                        new_output=strict.snapshot(new),root_gradient=strict.snapshot(root.grad)))
            result.update(status="PASS_STRICT_REFERENCE_ONLY",numeric_cases=len(numeric),
                input_words=inputs,constants=constants,numeric=numeric,mixed=mixed,
                geometry=geometry,mutations=mutations,same_view=same_view,
                torch_version=torch.__version__,torch_build_commit=torch.version.git_version,
                cpu_capability=torch.backends.cpu.get_cpu_capability(),
                reference_custody=strict.finish_oracle(state,args.output))
        except BaseException:
            result.update(status="FAIL_REFERENCE_ONLY",error=traceback.format_exc())
            if "wheel" in state:
                try:result["failure_reference_finalization"]=strict.finish_oracle(state,args.output)
                except BaseException:result["finalization_error"]=traceback.format_exc()
        strict.dump(args.output/"report.json",result)
        strict.dump(args.output/"source-inputs.json",sources)
    print(json.dumps({k:result.get(k) for k in ("status","numeric_cases","error")}),flush=True)
    return 0 if result["status"]=="PASS_STRICT_REFERENCE_ONLY" else 1

if __name__=="__main__":
    raise SystemExit(main())
