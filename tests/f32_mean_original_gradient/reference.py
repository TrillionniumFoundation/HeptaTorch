#!/usr/bin/env python3
"""Strict original mean variant/gradient capture and unchanged comparer."""
import argparse
import ast
import importlib
import inspect
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from common import *
from selection import reference_class,original_location
SUITE=Path(__file__).resolve().parent
ROOT=SUITE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
import pinned_reference_custody as custody

def bind(path, expected=None):
    raw = Path(path).read_bytes()
    if expected is not None:
        require(sha(raw) == expected, "complete reference input")
    return raw

def original_mean_op(torch, np, core, reference_reduction_numpy, floating_and_complex_types_and):
    namespace = {"torch": torch, "np": np, "unittest": unittest,
                 "ReductionOpInfo": core.ReductionOpInfo, "DecorateInfo": core.DecorateInfo,
                 "ErrorInput": core.ErrorInput, "SampleInput": core.SampleInput,
                 "make_tensor": torch.testing.make_tensor,
                 "floating_and_complex_types_and": floating_and_complex_types_and,
                 "reference_reduction_numpy": reference_reduction_numpy}
    error_source = (SUITE / "original/error_inputs_mean.py.txt").read_bytes()
    error_tree = ast.parse(error_source)
    require(len(error_tree.body) == 1 and isinstance(error_tree.body[0], ast.FunctionDef)
            and error_tree.body[0].name == "error_inputs_mean", "exact unused original error generator definition")
    exec(compile(error_tree, str(SUITE / "original/error_inputs_mean.py.txt"), "exec"), namespace)
    expression = ast.parse((SUITE / "original/mean_OpInfo_excerpt.py.txt").read_bytes(), mode="eval")
    value = eval(compile(expression, str(SUITE / "original/mean_OpInfo_excerpt.py.txt"), "eval"), namespace)
    require(type(value) is tuple and len(value) == 1, "original single mean OpInfo expression")
    op = value[0]
    require(type(op) is core.ReductionOpInfo and op.name == "mean" and op.op is torch.mean
            and op.identity is None and op.promotes_int_to_float is True
            and op.supports_multiple_dims is True and op.nan_policy == "propagate",
            "unchanged original mean reduction contract")
    for method in (METHOD,):
        active = [x for x in op.decorators
                  if isinstance(x, core.DecorateInfo)
                  and x.is_active("TestCommon", method, "cpu", torch.float32, {})]
        require(not active, "no original skip or tolerance override applies to the CPU F32 selection")
    return op


def snapshot(torch,v):
    require(isinstance(v,torch.Tensor) and v.device.type=="cpu" and v.dtype==torch.float32
        and v.ndim<=4 and v.numel()<=262144 and all(x<=262144 for x in v.shape),"bounded original CPU F32")
    return {"raw":bytes(v.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex(),
        "shape":list(v.shape),"dtype":str(v.dtype),"requires_grad":bool(v.requires_grad)}

def operand(torch,v):
    return {"tensor":snapshot(torch,v)} if isinstance(v,torch.Tensor) else {"literal":pack(v)}

def restore(torch,row):
    if "literal" in row:
        require(set(row)=={"literal"},"complete literal");return unpack(row["literal"])
    require(set(row)=={"tensor"},"complete actual tensor operand");v=row["tensor"]
    require(v["dtype"]=="torch.float32" and type(v["requires_grad"]) is bool,"captured F32")
    shape=v["shape"];require(isinstance(shape,list) and len(shape)<=4
        and all(type(x) is int and 0<=x<=262144 for x in shape),"actual shape")
    n=1
    for x in shape:n*=x
    raw=bytes.fromhex(v["raw"]);require(n<=262144 and len(raw)==4*n,"complete actual bytes")
    # Numerical comparer input only: never a graph or a fabricated backward value.
    return torch.frombuffer(bytearray(raw),dtype=torch.float32).clone().reshape(shape) if raw else torch.empty(shape,dtype=torch.float32)

def variant_contract(torch,op):
    require(op.op is torch.mean and op.method_variant is torch.Tensor.mean,"original two callables")
    row={"name":op.name,"function":"torch.mean","method":"Tensor.mean",
        "inplace":None if op.inplace_variant is None else repr(op.inplace_variant),
        "operator":None if op.operator_variant is None else repr(op.operator_variant),
        "inplace_operator":None if op.inplace_operator_variant is None else repr(op.inplace_operator_variant),
        "aliases":[x.name for x in op.aliases],"device":"cpu","selected_dtype":"torch.float32",
        "selected_backward_supported":torch.float32 in op.supported_backward_dtypes("cpu"),
        "test_conjugated_samples":bool(op.test_conjugated_samples),
        "supports_inplace_autograd":bool(op.supports_inplace_autograd)}
    validate_variant_contract(row);return row

def observe(torch,cu,cls,op,path,fixed):
    case=cls(METHOD);require(case.precision==0 and case.rel_tol==0 and type(case).assertEqual is cu.TestCase.assertEqual,
        "original TestCase and original precision/tolerance")
    contract=variant_contract(torch,op);ids={};groups={};samples=[];events=[];active={}
    originals=(op.sample_inputs,op.op,op.method_variant)
    assert_code=cu.TestCase.assertEqual.__code__;backward_code=torch.Tensor.backward.__code__
    def sample_inputs(*args,**kwargs):
        require(args==("cpu",torch.float32) and kwargs=={"requires_grad":True,"include_conjugated_inputs":False},
            "unchanged original sample_inputs call")
        for i,s in enumerate(originals[0](*args,**kwargs)):
            require(isinstance(s.input,torch.Tensor) and s.output_process_fn_grad is None and s.broadcasts_input is False,
                "original ordinary sample")
            key=(s.input.untyped_storage().data_ptr(),s.input.untyped_storage().nbytes())
            if key not in groups:groups[key]=len(groups)
            ids[id(s.input)]=i
            samples.append({"index":i,"input":snapshot(torch,s.input),"args":pack(s.args),"kwargs":pack(s.kwargs),
                "storage_group":groups[key],"stride":list(s.input.stride()),"storage_offset":s.input.storage_offset(),
                "output_process_fn_grad_is_none":True,"broadcasts_input":False})
            yield s
    def forward(role,target,v,*args,**kwargs):
        loc=original_location(inspect.currentframe().f_back,path,ids)
        require(loc is not None and ids[id(v)]==loc["sample"],"original dispatch location")
        before=snapshot(torch,v);rng=bytes(torch.get_rng_state().tolist())
        result=target(v,*args,**kwargs)
        require(snapshot(torch,v)==before and bytes(torch.get_rng_state().tolist())==rng,"unchanged input/RNG")
        events.append({"kind":"forward",**loc,"role":role,"args":pack(args),"kwargs":pack(kwargs),
            "input":before,"result":snapshot(torch,result)})
        active.update(role=role,sample=loc["sample"]);return result
    def profile(frame,event,arg):
        if event!="call":return
        if frame.f_code not in (assert_code,backward_code):return
        loc=original_location(frame.f_back,path,ids)
        if loc is None:return
        require(frame.f_back.f_code.co_filename==str(path) and frame.f_back.f_code.co_name=="_test_consistency_helper",
            "observe only direct original assertion/backward calls")
        d=frame.f_locals
        if frame.f_code is assert_code:
            events.append({"kind":"assertEqual",**loc,"x":operand(torch,d["x"]),"y":operand(torch,d["y"]),
                "options":{k:pack(d[k]) for k in ASSERT_DEFAULTS}})
        else:
            require(d.get("inputs") is None,"no original backward inputs override")
            events.append({"kind":"backward",**loc,"role":active["role"],"sum":snapshot(torch,d["self"]),
                "gradient_is_none":d["gradient"] is None,"retain_graph":d["retain_graph"],"create_graph":d["create_graph"]})
    group={"method":METHOD,"status":"RUNNING","variant_contract":contract,"samples":samples,"events":events,
        "profile_observes_original_calls_without_replacing_assertEqual":True}
    setup=False
    try:
        case.setUp();setup=True;require(sys.getprofile() is None,"no prior profile hook")
        op.sample_inputs=sample_inputs
        op.op=lambda v,*a,**k:forward("function",originals[1],v,*a,**k)
        op.method_variant=lambda v,*a,**k:forward("method",originals[2],v,*a,**k)
        sys.setprofile(profile);getattr(case,METHOD)("cpu",torch.float32,op);sys.setprofile(None)
        verify_sample_specs(samples,fixed);check_complete_trace(events)
        group["status"]="PASS_ORIGINAL_TORCH_METHOD"
    except BaseException as e:
        sys.setprofile(None);group.update(status="FAIL_ORIGINAL_TORCH_METHOD",error=error_record(e))
    finally:
        op.sample_inputs,op.op,op.method_variant=originals
        try:
            if setup:case.tearDown()
            require(case.doCleanups(),"original cleanups")
        except BaseException as e:group.update(status="FAIL_ORIGINAL_TORCH_METHOD",cleanup_error=error_record(e))
    return group,case

def compare(torch,case,ref,native):
    require(ref["samples"]==native["samples"] and ref["variant_contract"]==native["variant_contract"],
        "exact captured input and variant metadata")
    require(semantic_projection(ref["events"])==semantic_projection(native["events"]),"all original events in order")
    check_complete_trace(native["events"]);records=[]
    def equal(label,x,y,options=None):
        require(set(x)==set(y),"same operand kind")
        if "tensor" in x:require({k:x["tensor"][k] for k in ("shape","dtype","requires_grad")}==
            {k:y["tensor"][k] for k in ("shape","dtype","requires_grad")},"same actual branch-relevant tensor metadata")
        opts=dict(ASSERT_DEFAULTS if options is None else options)
        case.assertEqual(restore(torch,x),restore(torch,y),**opts)
        records.append({"label":label,"comparer":"original TestCase.assertEqual","options":opts})
    for i,(r,n) in enumerate(zip(ref["events"],native["events"])):
        label="%04d/%s/%s"%(i,r["kind"],r["sample"])
        if r["kind"]=="forward":
            require(r["input"]==n["input"],"native consumes complete original input")
            equal(label+"/forward",{"tensor":r["result"]},{"tensor":n["result"]})
        elif r["kind"]=="backward":equal(label+"/sum",{"tensor":r["sum"]},{"tensor":n["sum"]})
        else:
            case.assertEqual(restore(torch,n["x"]),restore(torch,n["y"]),**n["options"])
            records.append({"label":label+"/original-native-assertion","comparer":"original TestCase.assertEqual",
                "options":n["options"]})
            equal(label+"/x",r["x"],n["x"],r["options"]);equal(label+"/y",r["y"],n["y"],r["options"])
    return {"status":"PASS","original_native_assertions":40,"additional_cross_backend_value_checks":180,
        "original_test_cases":1,"original_sample_specifications":20,"records":records,
        "graph_identity_or_next_functions_qualified":False}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    out = args.output.resolve()
    phase = json.loads(out.with_name(out.name + ".binding.json").read_bytes())
    q = phase["request"]
    fixed, files, source, cold = check_inputs(q, ROOT, SUITE)
    require(phase["phase"] in ("capture", "compare") and Path.cwd().resolve() == ROOT
            and not sys.flags.optimize and sys.flags.dont_write_bytecode,
            "exact reference phase, cwd and -B")
    require(not out.exists(), "fresh reference result")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.fixed-mean-variant-gradient.reference.v1",
              "status": "RUNNING", "phase": phase["phase"], "methods": [], "calls": [],
              "Torch_executed": False, "native_executed": False, "compiler_executed": False,
              "actual_process": {"pid": os.getpid(), "argv": sys.orig_argv,
                                 "python": custody.identity(sys.executable)}}
    capture = None
    try:
        for path in custody.source_files(ROOT):
            files[str(path)] = custody.identity(path)
        for name in ("build/pytorch-install.json", "build/pytorch-reference-support-install.json"):
            p = ROOT / name
            files[str(p)] = custody.identity(p)
        dependency = SUITE / "dependencies/expecttest-0.3.0"
        require("expecttest" not in sys.modules and not os.environ.get("EXPECTTEST_ACCEPT"),
                "real fixed expecttest dependency, without acceptance mode")
        sys.path.insert(0, str(dependency))
        capture = custody.begin(ROOT, out, __file__, False)
        old_argv = sys.argv
        try:
            sys.argv = [str(ROOT / "tests/pytorch_oracle.py"), str(out / "NO_NATIVE_EXECUTION"),
                        str(out / "oracle-provenance.json"), str(ROOT / "compatibility/pytorch-oracle-lock.json")]
            oracle = runpy.run_path(str(ROOT / "tests/pytorch_oracle.py"), run_name="fixed_mean_reference_only")
        finally:
            sys.argv = old_argv
        torch, provenance = oracle["torch"], oracle["PROVENANCE"]
        require(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
                and all(provenance["checks"].values()), "all original strict Torch provenance checks")
        custody.finish_capture(capture)
        report.update(Torch_executed=True, oracle_provenance=provenance,
                      production_oracle_qualified=True)
        report["reference_custody"] = custody.capture(ROOT, out, __file__, torch, provenance, False, capture)
        import expecttest
        import numpy as np
        from torch.testing._internal import common_utils
        from torch.testing._internal.opinfo import core
        from torch.testing._internal.opinfo.utils import reference_reduction_numpy
        from torch.testing._internal.common_dtype import floating_and_complex_types_and
        require(Path(expecttest.__file__).resolve() == dependency / "expecttest/__init__.py"
                and sha(Path(expecttest.__file__).read_bytes()) == fixed["expecttest"]["module_sha256"]
                and expecttest.ACCEPT is None, "actual unchanged fixed expecttest 0.3.0")
        for module_name, expected in fixed["original_Torch_module_files"].items():
            module = importlib.import_module(module_name)
            p = Path(module.__file__).resolve()
            require(pin(p.read_bytes()) == expected, "whole original comparison/argument module: " + module_name)
            files[str(p)] = {"path": str(p), **expected}
        creation = importlib.import_module("torch.testing._creation")
        require(torch.testing.make_tensor is creation.make_tensor, "original make_tensor callable")
        require(common_utils.SEED == 1234 and common_utils.TestCase.__bases__ == (expecttest.TestCase,)
                and torch.backends.cpu.get_cpu_capability() == "AVX2"
                and torch.get_num_threads() == 1, "original setup seed, TestCase base and pinned CPU environment")
        path=SUITE/"original/test_ops.py"
        cls,selection=reference_class(path.read_bytes(),path,torch,common_utils)
        op=original_mean_op(torch,np,core,reference_reduction_numpy,floating_and_complex_types_and)
        observed,case=observe(torch,common_utils,cls,op,path,fixed)
        report.update(selection=selection,original=observed)
        require(observed["status"]=="PASS_ORIGINAL_TORCH_METHOD","complete original Torch method")
        if phase["phase"]=="compare":
            prior=json.loads(read_pin(phase["capture_report"]));native=json.loads(read_pin(phase["native_report"]))
            require(prior["status"]=="OBSERVED_ORIGINAL_MEAN_GRADIENT_REFERENCE" and prior["original"]==observed,
                "exact original inputs and complete reference trace reproduced")
            require(native["status"]=="OBSERVED_NATIVE_MEAN_GRADIENT_METHOD"
                and native["capture_report"]==phase["capture_report"] and native["source"]==q["source"]
                and native["cold"]==q["cold"] and native["native"]==q["native"],"same actual native capture")
            try:report["comparison"]=compare(torch,case,observed,native["original"])
            except BaseException as e:report["comparison"]={"status":"FAIL","error":error_record(e)}
        custody.finish_reference(capture)
        for row in files.values():
            require(pin(Path(row["path"]).read_bytes())==content_identity(row),"all actual inputs unchanged")
        report["inputs"]=files
        report["status"]=("OBSERVED_ORIGINAL_MEAN_GRADIENT_REFERENCE" if phase["phase"]=="capture"
            else "OBSERVED_ORIGINAL_MEAN_GRADIENT_COMPARISON")
        report["graph_identity_or_next_functions_qualified"]=False
        report["prior_qualification_transferred"]=False
    except BaseException as e:
        if capture is not None:custody.finish_capture(capture)
        report.update(status="FAIL",error=error_record(e))
    put(out/"report.json",report)
    print(json.dumps({"status":report["status"],"phase":phase["phase"],
        "original_status":report.get("original",{}).get("status"),
        "comparison_status":report.get("comparison",{}).get("status"),"error":report.get("error")},sort_keys=True),flush=True)
    return 0 if report["status"]!="FAIL" else 1

if __name__=="__main__":raise SystemExit(main())
