#!/usr/bin/env python3
"""Run original eleven provenance expressions and actual matmul observations in the same private Python."""
import sys
AUDIT=dict(process_attempts=0)
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("the actual matmul reference cannot start any process")
sys.addaudithook(audit)
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import traceback
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete source")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
    return raw
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def source():
    raw=read(HERE/"source-index.json");index=json.loads(raw)
    need(index["schema"]=="heptatorch.f64-matmul-unary-input216.reference-source.v1","fixed reference source contract")
    need(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"exact complete reference package")
    rows={}
    for name,wanted in index["files"].items():
        p=HERE/name;actual=pin(read(p));need(actual==wanted,"full reference source "+name);rows[str(p)]=actual
    rows[str(HERE/"source-index.json")]=pin(raw)
    return pin(raw),rows
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--environment",type=Path,required=True);p.add_argument("--environment-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    original_argv=list(sys.orig_argv);entry_argv=list(sys.argv)
    need(__debug__ and {k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}
         ==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"real ordinary -B private Torch child")
    need("torch" not in sys.modules,"original eleven observation precedes any Torch import")
    manifest,inputs=source()
    raw=read(a.environment);need(pin(raw)["sha256"]==a.environment_sha256,"whole actual environment")
    environment=json.loads(raw);package=Path(environment["root"]).parent/"fixed_torch_ci_v2"
    original=read(package/"observe.py")
    need(pin(original)==dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),"whole unchanged original eleven collector")
    observe=load(package/"observe.py","unchanged_matmul_original_eleven")
    # The original parser accepts precisely these same three arguments. sys.argv
    # and sys.orig_argv remain the actual worker command; no script identity is fabricated.
    code=observe.main()
    need(code==0,"actual original eleven predicates")
    original_report_raw=read(a.output/"report.json");original_report=json.loads(original_report_raw)
    need(original_report["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and original_report["actual_process"]["pid"]==os.getpid()
         and original_report["actual_process"]["argv"]==original_argv,"same actual process for original provenance and matmul")
    torch=sys.modules["torch"]
    result=dict(schema="heptatorch.f64-matmul-unary-input216.actual-fixed-Torch.v1",status="FAIL",error=None,
        actual_process=dict(pid=os.getpid(),argv=original_argv,entry_argv=entry_argv,cwd=str(Path.cwd().resolve()),
         flags={k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}),
        original_eleven_report=pin(original_report_raw),source_manifest=manifest,
        Torch_executed=True,native_executed=False,host_expected_numeric_values_computed=False,
        native_qualified=False,rows=[])
    try:
        cases_raw=read(HERE/"cases.json")
        need(pin(cases_raw)["sha256"]=="ebb2fd49c205ecaa2d6b942b59a053744acb9997562b480a5a7cb09cc66f79cd","whole literal input plan")
        plan=json.loads(cases_raw);need(len(plan["cases"])==216,"all216 literal cases")
        def tensor(shape,values,requires):
            backing=torch.tensor(values,dtype=torch.float64,device="cpu")
            value=backing.reshape(tuple(shape)).clone(memory_format=torch.contiguous_format)
            value.requires_grad_(bool(requires))
            return value
        def observed(t):
            logical=t.detach().contiguous().reshape(-1).view(torch.uint8).numpy().tobytes()
            return dict(dtype=4,element_size=t.element_size(),
                shape=list(t.shape),strides=list(t.stride()),numel=t.numel(),
                storage_bytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),
                version=t._version,requires_grad=t.requires_grad,is_leaf=t.is_leaf,is_view=t._is_view(),
                retains_grad=t.retains_grad,logical_hex=logical.hex(),storage_hex=bytes(t.untyped_storage()).hex())
        rng_before=bytes(torch.get_rng_state().tolist())
        for index,spec in enumerate(plan["cases"]):
            left=tensor(spec["a"],spec["av"],spec["ra"])
            right=left if spec["shared"] else tensor(spec["b"],spec["bv"],spec["rb"])
            before_left,before_right=observed(left),observed(right)
            row=dict(index=index,name=spec["name"],spec=spec,before=[before_left,before_right],
                actual_pid=os.getpid(),result=None,exception=None,cycles=[])
            try:
                input_nodes=[];row["input_nodes"]=[]
                def clone_input(parent,role,depth,requires):
                    node=parent
                    for layer in range(depth):
                        node={12:torch.exp,13:torch.log,14:torch.sigmoid,15:torch.tanh}[spec["input_unary"]](node) if layer==0 and (node is left or node is right) else node.clone()
                        name="input_"+role+"_"+str(layer)
                        if requires:node.retain_grad()
                        row["input_nodes"].append(dict(name=name,snapshot=observed(node)))
                        input_nodes.append((name,node,requires))
                    return node
                if spec["shared"] and spec["clone_fork"]=="none":
                    operand_left=clone_input(left,"shared",spec["input_clone_depth"],1);operand_right=operand_left
                elif spec["shared"] and spec["clone_fork"]=="clone":
                    common=clone_input(left,"shared",1,1)
                    operand_left=clone_input(common,"a",1,1);operand_right=clone_input(common,"b",1,1)
                else:
                    operand_left=clone_input(left,"a",spec["input_clone_depth"],spec["ra"])
                    operand_right=clone_input(right,"b",spec["input_clone_depth"],spec["rb"])
                y=torch.matmul(operand_left,operand_right);row["matmul_before_tail"]=observed(y);row["tail_outputs"]=[]
                for _ in range(spec["tail_clones"]):
                    y=y.clone();row["tail_outputs"].append(observed(y))
                row["result"]=observed(y)
                row["output_before_retain"]=observed(y);y.retain_grad();row["output_after_retain"]=observed(y)
                seed=None if spec["implicit"] else tensor(list(y.shape),spec["seed"],0)
                targets=[("a",left,spec["ra"]),("b",right,spec["rb"]),("y",y,1)]
                if spec["shared"]:targets=[targets[0],targets[2]]
                targets.extend(input_nodes)
                live={};held=[]
                for cycle in range(3):
                    y.backward(seed,retain_graph=cycle<2)
                    group=[]
                    for name,target,requires in targets:
                        if cycle and spec["early_release"] and name in ("a","b") and requires:
                            gradient=live[name]
                        elif cycle and spec["early_release"] and name in ("a","b") and not requires:continue
                        else:gradient=target.grad
                        need((gradient is not None)==bool(requires),"actual gradient binding")
                        if gradient is None:group.append(dict(name=name,absent=True));continue
                        group.append(dict(name=name,gradient=observed(gradient)));live[name]=gradient
                    row["cycles"].append(group)
                    if cycle==0 and spec["clear"] and not spec["early_release"]:
                        for name,target,requires in targets:
                            if requires and not name.startswith("input_"):held.append((name,live[name]));target.grad=None
                row["held_cleared_gradients"]=[dict(name=name,gradient=observed(value)) for name,value in held]
                try:y.backward(seed,retain_graph=False);row["freed_backward_exception"]=None
                except (RuntimeError,ValueError,TypeError) as error:
                    row["freed_backward_exception"]=dict(type=type(error).__name__,message=str(error))
            except (RuntimeError,ValueError,TypeError) as error:
                row["exception"]=dict(type=type(error).__name__,message=str(error))
            need(observed(left)==before_left and observed(right)==before_right,"whole actual Torch input semantics unchanged")
            result["rows"].append(row)
        rng_after=bytes(torch.get_rng_state().tolist())
        need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU capability and single thread")
        need(AUDIT==observe.AUDIT==dict(process_attempts=0),"both earliest source and original process audits")
        need(source()==(manifest,inputs),"all reference source files unchanged")
        observe.common.unchanged(original_report["inputs"])
        need(list(sys.orig_argv)==original_argv and list(sys.argv)==entry_argv,"actual argv unchanged")
        need(read(a.output/"report.json")==original_report_raw,"entire original provenance report unchanged")
        result.update(status="OBSERVED_ALL216_ACTUAL_FIXED_TORCH_MATMUL",cases=216,
           observed_successes=sum(r["result"] is not None for r in result["rows"]),
           observed_exceptions=sum(r["exception"] is not None for r in result["rows"]),
           rng_before_hex=rng_before.hex(),rng_after_hex=rng_after.hex(),rng_unchanged=True,
           actual_cpu_capability="AVX2",torch_threads=1,all_inputs_unchanged=True,inputs=inputs,
           audit=AUDIT,original_audit=observe.AUDIT)
    except BaseException:result["error"]=traceback.format_exc()
    (a.output/"matmul-report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","observed_successes","observed_exceptions","error")}),flush=True)
    return int(result["status"]!="OBSERVED_ALL216_ACTUAL_FIXED_TORCH_MATMUL")
if __name__=="__main__":raise SystemExit(main())
