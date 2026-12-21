#!/usr/bin/env python3
"""Compile and finitely check the new view5 SOURCE; never launch a native or Torch process."""
import argparse
import ast
import copy
import hashlib
import json
import math
import stat
import traceback
import types
from pathlib import Path

ENTRY=json.loads("{\"path\":\"tests/public_tensor_mse_scalar_broadcast_cases_v1/entry.py\",\"blob_sha\":\"f0e2b8f0a5739b5c411028ee5e85d13d99a48f3b\",\"bytes\":11555,\"sha256\":\"1988e0cf0178829585a0036505f2ad38fb89ec06af23d9f692109fd6cf2a996c\"}")
FILES=json.loads("{\"diagnostic\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/diagnostic.py\",\"blob_sha\":\"b66bca4319147f60b60f1120c3ff6e0153dc8cf0\",\"bytes\":31323,\"sha256\":\"6b280f127dfe36ce957fc7bb64fb4bf046cd90018f905fb249f4df1095ece3c0\"},\"reference_profile\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/reference_profile.py\",\"blob_sha\":\"a0aea65d91b60d8109b7e0f89420b50015b1a7e8\",\"bytes\":5745,\"sha256\":\"71dd31d052965241e1592a181482ac631d7950be0b7ab145a7ca6e1315a0205e\"},\"population\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/cases.json\",\"blob_sha\":\"69f0e6ca370135b441bfb29fc0111f5fa5cf96e3\",\"bytes\":6907,\"sha256\":\"3591cf7c0868951c7f2f9e308cf779c5912cd58a43518804075390cb313d8427\"},\"view_component\":{\"path\":\"tools/current_runtime/main3908_f64_view44_v1/function-component-inline.json\",\"blob_sha\":\"e092e560ae71b3f69c3926116b01edfa9c4dbcd7\",\"bytes\":48869,\"sha256\":\"ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767\"},\"view_body\":{\"path\":\"tools/current_runtime/main3908_f64_view44_v1/view.hepta\",\"blob_sha\":\"1118dfea1a06e5b870b406ad3b4dc35070f50b06\",\"bytes\":5525,\"sha256\":\"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330\"},\"worker\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/view_worker.py\",\"blob_sha\":\"71f6b6ef0bae1207fede09e5b822935c824162c4\",\"bytes\":23583,\"sha256\":\"4ec662e1a199f78ab72d356ca7f9a3c1ed6675c61f496d111c4d38b7d17b29f8\"},\"supervisor\":{\"path\":\"tests/public_tensor_f64_view_numerics_v1/view_run.py\",\"blob_sha\":\"5a9e16331e5b65db7114a3a639807df5eb3d7689\",\"bytes\":39208,\"sha256\":\"dd397af44089e3200459b2c245e866868d8818bb9c2b510d59d86b5307c64cc9\"}}")


def need(value,message):
    if not value:
        raise ValueError(message)


def error_record(error):
    return dict(type_module=type(error).__module__,type_name=type(error).__qualname__,
                message=str(error),repr=repr(error),notes=list(getattr(error,"__notes__",[])),
                complete_traceback="".join(traceback.format_exception(type(error),error,error.__traceback__)))


def check(repository,report):
    root=Path(repository).resolve(strict=True)
    path=root/ENTRY["path"]
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_size==ENTRY["bytes"],
         "fixed original complete scalar SOURCE entry")
    with path.open("rb") as stream:
        raw=stream.read(ENTRY["bytes"]+1)
        need(stream.read(1)==b"","complete entry EOF")
    need(len(raw)==ENTRY["bytes"] and hashlib.sha256(raw).hexdigest()==ENTRY["sha256"],
         "complete fixed original entry digest")
    entry=types.ModuleType("view5_original_entry");entry.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),entry.__dict__)
    need(entry.whole(entry.relative(root,ENTRY["path"]),ENTRY)==raw,"all original entry identity checks")
    bodies={}
    checks=report["complete_checks"]
    for role,pin in FILES.items():
        body=entry.whole(entry.relative(root,pin["path"]),pin)
        bodies[role]=body
        report["complete_inputs"][pin["path"]]=entry.identity(body)
        if pin["path"].endswith(".py"):
            compile(body,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)
        checks.append(dict(label="whole SOURCE "+role,passed=True))
    module=types.ModuleType("view5_source_diagnostic")
    module.__file__=str(root/FILES["diagnostic"]["path"])
    exec(compile(bodies["diagnostic"],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    population=json.loads(bodies["population"])
    result=module.check_population(population)
    report["complete_original_population_check_return"]=result
    need(result==population["cases"] and len(result)==5,"five complete separate inputs")
    checks.append(dict(label="actual complete population function",passed=True))
    for case in result:
        need(math.prod(case["root"]["shape"])==math.prod(case["view_shape"])
             ==len(case["root"]["words"]),"view preserves full input element count")
        for name in ("root","input","target","seed"):
            value=case[name]
            need(type(value["shape"]) is list and len(value["shape"])<=4
                 and all(type(x) is int and x>=0 for x in value["shape"])
                 and math.prod(value["shape"])==len(value["words"])
                 and type(value["requires_grad"]) is bool
                 and all(type(w) is str and len(w)==16
                         and all(c in "0123456789abcdef" for c in w) for w in value["words"]),
                 "full original binary64 input lexemes and shape")
    checks.append(dict(label="all exact shapes and input words; no numeric expectation",passed=True))
    report["complete_expected_SOURCE_refusals"]=[]
    for label,modify in (
        ("missing-case",lambda p:p["cases"].pop()),
        ("changed-view-shape",lambda p:p["cases"][0].update(view_shape=[])),
        ("changed-nonzero-seed",lambda p:p["cases"][1]["seed"]["words"].__setitem__(0,"0000000000000000"))):
        altered=copy.deepcopy(population);modify(altered)
        try:
            module.check_population(altered)
        except ValueError as error:
            report["complete_expected_SOURCE_refusals"].append(dict(label=label,complete_error=error_record(error)))
        else:
            raise ValueError("missing exact population refusal: "+label)
        checks.append(dict(label=label,passed=True,NON_NATIVE=True))
    component=json.loads(bodies["view_component"])
    need(component["replacements"][0]["name"]=="view"
         and component["replacements"][0]["after"].encode("utf-8")==bodies["view_body"]
         and len(component["replacements"])==1 and component["additions"]==[],
         "the fixed inline whole view body and complete SOURCE component")
    checks.append(dict(label="exact whole inline view body",passed=True))
    # Execute only the real declaration rejection function with a declared one-read
    # fake input. No scalar execution loader, Owner, process or Torch import runs.
    PENDING=dict(schema="heptatorch.f64-view.nonzero-five.execution-source.v1",
        status="SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING",
        numeric_qualified=False,full_PyTorch_qualified=False,included_in_core61=False,
        old_populations_replaced=False,old_image_qualification_transferred=False,process_seconds=600,
        counts=population["counts"],production_files=dict(worker=None,supervisor=None),
        basis_files={key:None for key in ("diagnostic","reference_profile","population","view_component",
            "view_body","view_source_contract","view_unit","native_template")},
        candidate_source=None,native_contract=None,public_installation_contract=None,
        runtime_profile=None,parent_scalar_execution=None)
    pending=json.dumps(PENDING,sort_keys=True,separators=(",",":")).encode("utf-8")
    actual_functions=[]
    for role in ("worker","supervisor"):
        tree=ast.parse(bodies[role])
        functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="diagnostic_inputs"]
        need(len(functions)==1,"one actual exact diagnostic declaration checker")
        actual_functions.append(ast.dump(functions[0],include_attributes=False))
        calls=[]
        class Inputs:
            def read(self,path,*args):
                calls.append(str(path))
                need(len(calls)==1,"pending declaration never reads another role")
                return pending
        helpers=types.SimpleNamespace(need=need,identity=entry.identity,decode=json.loads)
        scope=dict(C=helpers,ROOT=root,hashlib=hashlib)
        selected=ast.Module(body=functions,type_ignores=[])
        exec(compile(ast.fix_missing_locations(selected),str(root/FILES[role]["path"]),"exec",
                     dont_inherit=True,optimize=0),scope)
        try:
            scope["diagnostic_inputs"]({},Inputs(),{},hashlib.sha256(pending).hexdigest())
        except ValueError as error:
            need(str(error)=="pending null image declarations cannot execute",
                 "the exact null-image refusal, not an unrelated failure")
            report["complete_expected_SOURCE_refusals"].append(
                dict(label=role+"-pending-image",complete_error=error_record(error),complete_reads=calls))
        else:
            raise ValueError("pending view image was accepted")
        need(len(calls)==1,"one complete pending declaration read and no loader execution")
        checks.append(dict(label=role+" pending image actual function",passed=True,NON_NATIVE=True))
    need(actual_functions[0]==actual_functions[1],"worker and supervisor use the entire same declaration function")
    checks.append(dict(label="whole actual declaration checker AST equality",passed=True))
    for role,pin in FILES.items():
        need(entry.whole(entry.relative(root,pin["path"]),pin)==bodies[role],
             "all full SOURCE inputs unchanged after finite controls")
    report.update(status="PASS_FINITE_VIEW5_SOURCE_ONLY",case_count=5,planned_comparisons=10,
                  checks=len(checks),actual_CPython=True,actual_native=False,actual_Torch=False,
                  numeric_qualified=False,full_PyTorch_qualified=False,original_populations_changed=False)
    return report


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    report=dict(schema="heptatorch.f64-view.nonzero-five.source-controls.v1",status="FAIL",
                complete_checks=[],complete_inputs={},actual_native=False,actual_Torch=False,
                numeric_qualified=False,full_PyTorch_qualified=False)
    primary=None
    try:
        check(args.repository,report)
    except BaseException as error:
        primary=error
        report["complete_primary"]=error_record(error)
        raise
    finally:
        try:
            args.report.parent.mkdir(parents=True,exist_ok=True)
            with args.report.open("x",encoding="utf-8") as stream:
                json.dump(report,stream,sort_keys=True,indent=2)
                stream.write("\n")
        except BaseException as persistence:
            if primary is not None:
                primary.add_note("complete view SOURCE report persistence also failed: "+repr(persistence))
            else:
                raise
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
