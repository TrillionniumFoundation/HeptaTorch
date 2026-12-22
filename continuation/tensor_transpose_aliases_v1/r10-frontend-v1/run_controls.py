#!/usr/bin/env python3
"""Whole candidate frontends against fixed Torch; no HIA or Owner execution.

The explicit reference adapter executes real Torch permute for the candidate
frontend. Independent real Torch transpose/swapaxes/swapdims/t are the oracle.
The caller must pass the unchanged original private-reference begin/finish.
"""
import ast
import copy
import hashlib
import json
import math
import operator
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/tensor_transpose_aliases_v1/r10-frontend-v1/"
CANDIDATE = {"path":PREFIX+"candidate-tensors.py","blob_sha":"007b7e9de4b03fae930dd8fcdd036ce08bfd746f",
    "bytes":125145,"sha256":"e9ec721c521feae40151c919fd9f0fc59e9ecd5a9fa51dbc6749b45c225d6d73"}
COMPONENT = {"path":PREFIX+"complete-frontend-component.json","blob_sha":"87c04bf955945bff194cc44be54a33f1e839d9e7",
    "bytes":283716,"sha256":"f2a95c307091e47dbe5a8cfbcc482aa212042abfa669f3c1ec78be7c6be2328a"}
PLAN = {"path":PREFIX+"fixed47-control-plan.json","blob_sha":"b523e670547363c829e1c401ea4a978f1cb1c8a8",
    "bytes":22926,"sha256":"85e7a0afbeca87871e10e2552f6af29df2743fc6c9c37d112f8965b0ff19da9d"}
VALUES = {"path":"heptatorch/values.py","blob_sha":"0954edf609de0cc19dbeb1916ef3ec81ec5d268e",
    "bytes":12122,"sha256":"b68b65a14aaab2ceb6a6d9f5c1c634c21cbd577426756f3d1dc6ed2498bd7b04"}
METHODS = ("transpose","swapaxes","swapdims","t")
PHYSICAL = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

def need(value,message):
    if not value:
        raise ValueError("transpose SOURCE reference control: "+message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest(),
        bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path,"canonical source "+pin["path"])
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink()
        and before.st_size==pin["bytes"] and before.st_size<=2*1024*1024,"complete source bound")
    with path.open("rb") as stream:
        raw=stream.read(pin["bytes"]+1)
    after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in PHYSICAL),"stable source")
    need(identity(raw)=={k:pin[k] for k in ("blob_sha","bytes","sha256")},"whole source identity")
    return raw

def write_json(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    need(not path.exists() and not path.is_symlink(),"new complete observation "+str(path))
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"entire saved observation reread")
    return dict(path=str(path),identity=identity(raw))

def error_record(error):
    return dict(type=type(error).__name__,type_module=type(error).__module__,message=str(error),
        complete_traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))

class PlainInt(int):
    pass

class PoisonInt(int):
    def __int__(self):
        raise AssertionError("retain the original int-subclass PyLong payload")
    def __index__(self):
        raise AssertionError("do not replace the original int-subclass PyLong payload")

class IndexOnly:
    def __init__(self,value):
        self.value=value
    def __index__(self):
        return self.value

def argument(value):
    if type(value) is dict:
        need(set(value)=={"kind","value"},"complete argument descriptor")
        kind,payload=value["kind"],value["value"]
        if kind=="int-subclass":
            return PlainInt(payload)
        if kind=="poison-int-subclass":
            return PoisonInt(payload)
        if kind=="index-only":
            return IndexOnly(payload)
        if kind=="float":
            return float(payload)
        if kind=="integer":
            return int(payload,10)
        raise ValueError("unknown fixed argument kind "+str(kind))
    if type(value) is list:
        return [argument(x) for x in value]
    need(value is None or type(value) in (bool,int,str),"fixed argument value")
    return value

def logical_bytes(torch,value):
    return bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())

def snapshot(torch,value):
    return dict(dtype=str(value.dtype),device=str(value.device),shape=list(value.shape),
        strides=list(value.stride()),storage_offset=value.storage_offset(),
        numel=value.numel(),element_size=value.element_size(),
        storage_numel=value.untyped_storage().nbytes()//value.element_size(),
        requires_grad=bool(value.requires_grad),is_leaf=bool(value.is_leaf),
        version=int(value._version),complete_logical_rawhex=logical_bytes(torch,value).hex())

def base_root(value):
    seen=set()
    while value._base is not None:
        need(id(value) not in seen,"acyclic actual Torch view root")
        seen.add(id(value))
        value=value._base
    return value

def alias_facts(parent,result,root):
    return dict(distinct_result_object=result is not parent,
        result_is_view=bool(result._is_view()),
        same_complete_storage=result.untyped_storage().data_ptr()==parent.untyped_storage().data_ptr(),
        same_original_root=base_root(result) is base_root(parent) and base_root(result) is root,
        same_version=int(result._version)==int(parent._version)==int(root._version),
        actual_parent_storage_pointer=parent.untyped_storage().data_ptr(),
        actual_result_storage_pointer=result.untyped_storage().data_ptr(),
        actual_root_storage_pointer=root.untyped_storage().data_ptr())

def make_input(torch,row):
    dtype={"float32":torch.float32,"float64":torch.float64}[row["dtype"]]
    shape=tuple(row["shape"])
    if row["parent"]=="offset_strided":
        need(shape==(2,3) and not row["requires_grad"],"fixed offset case")
        root=torch.arange(24,dtype=dtype,device="cpu").clone().detach()
        value=root.as_strided((2,3),(4,1),2)
    else:
        root=torch.arange(math.prod(shape),dtype=dtype,device="cpu").reshape(shape).clone().detach()
        root.requires_grad_(row["requires_grad"])
        if row["parent"]=="plain":
            value=root
        elif row["parent"]=="permuted":
            need(shape==(2,3),"fixed prior-permute shape")
            value=root.permute(1,0)
        else:
            raise ValueError("unknown fixed parent")
    need(root.is_leaf and bool(root.requires_grad)==row["requires_grad"],"independent real reference leaf")
    return root,value

class RealTorchPermuteReferenceAdapter:
    """All data and AD here are real Torch, never HIA; only frontend dispatch is under test."""
    def __init__(self,torch,module):
        self.torch,self.module=torch,module
        self._closed=False
        self._pending=[]
        self.values={}
        self.wrappers=[]
        self.metadata_calls=[]
        self.permute_calls=[]
    @property
    def closed(self):
        return self._closed
    def wrap(self,value):
        handle=len(self.values)+1
        self.values[handle]=value
        wrapper=self.module.Tensor(self,handle,key=self.module._KEY)
        self.wrappers.append(wrapper)
        return wrapper
    def underlying(self,value):
        need(type(value) is self.module.Tensor and value._runtime is self
            and value._handle in self.values and not value._closed and not self._closed,
            "one live SOURCE reference-adapter wrapper")
        return self.values[value._handle]
    def _metadata(self,value):
        actual=self.underlying(value)
        fact=snapshot(self.torch,actual)
        self.metadata_calls.append(dict(handle=value._handle,complete_actual_Torch_metadata=fact))
        return {"shape":tuple(actual.shape)}
    def _permute(self,value,axes):
        actual=self.underlying(value)
        need(type(axes) is tuple and all(type(x) is int for x in axes)
            and sorted(axes)==list(range(actual.dim())),"complete normalized unique axes")
        before=snapshot(self.torch,actual)
        result=actual.permute(axes)
        wrapper=self.wrap(result)
        self.permute_calls.append(dict(input_handle=value._handle,output_handle=wrapper._handle,
            complete_axes=list(axes),complete_input=before,complete_output=snapshot(self.torch,result),
            execution="real Torch permute reference adapter",actual_HIA_command=False))
        return wrapper
    def close(self):
        for value in self.wrappers:
            value._closed=True
            value._finalizer.detach()
        self._closed=True
        need(self._pending==[],"no unexpected reference wrapper finalizer escape")

def load_complete_candidate(root,candidate_raw):
    """Load exact whole values/tensors sources; no production Runtime constructor."""
    package_name="_heptatorch_transpose_source_candidate"
    names=(package_name,package_name+".values",package_name+".tensors")
    need(all(name not in sys.modules for name in names),"fresh exact candidate package")
    values_raw=fixed(root,VALUES)
    package=types.ModuleType(package_name)
    package.__path__=[str(root/"heptatorch")]
    package.__package__=package_name
    sys.modules[package_name]=package
    modules={package_name:package}
    try:
        for suffix,raw,path in (("values",values_raw,root/VALUES["path"]),
                                ("tensors",candidate_raw,root/CANDIDATE["path"])):
            name=package_name+"."+suffix
            module=types.ModuleType(name)
            module.__file__=str(path)
            module.__package__=package_name
            sys.modules[name]=module
            modules[name]=module
            exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
            setattr(package,suffix,module)
        tensors=modules[names[2]]
        need(tensors._values is modules[names[1]],"original complete values module imported")
        need(tensors._ACTIVE.get() is None,"no production Runtime activated")
        return tensors,modules
    except BaseException:
        for name in reversed(names):
            if name in modules and sys.modules.get(name) is modules[name]:
                del sys.modules[name]
        raise

def check_component(candidate_raw,component,plan):
    need(component["schema"]=="heptatorch.tensor.transpose-aliases.complete-frontend-component.v1",
         "fixed component schema")
    need(identity(candidate_raw)==component["after"]
         and candidate_raw==component["complete_after"].encode("utf-8"),"entire actual candidate")
    before=component["complete_before"].encode("utf-8")
    need(identity(before)==component["before"],"whole fixed R10 parent")
    edits=component["unique_literal_edits"]
    need(len(edits)==1 and edits[0]["count"]==1,"one explicit source insertion")
    edit=edits[0]
    old,new=edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
    offset=edit["source_byte_offset"]
    need(before.count(old)==1 and before.find(old)==offset,"exact original unique span")
    need(before[:offset]+new+before[offset+len(old):]==candidate_raw,"whole literal forward")
    need(candidate_raw.count(new)==1 and candidate_raw[:offset]+old+candidate_raw[offset+len(new):]==before,
         "whole literal inverse")
    old_tree,new_tree=ast.parse(before),ast.parse(candidate_raw)
    old_classes=[n for n in old_tree.body if isinstance(n,ast.ClassDef) and n.name=="Tensor"]
    new_classes=[n for n in new_tree.body if isinstance(n,ast.ClassDef) and n.name=="Tensor"]
    need(len(old_classes)==len(new_classes)==1,"one whole Tensor class")
    added=[n for n in new_classes[0].body if isinstance(n,ast.FunctionDef) and n.name in METHODS]
    need([n.name for n in added]==list(METHODS),"exact four added methods")
    for expected,node in zip(component["complete_added_methods"],added):
        complete=expected["complete_utf8"].encode("utf-8")
        need(candidate_raw[expected["start"]:expected["end"]]==complete
             and identity(complete)=={k:expected[k] for k in ("blob_sha","bytes","sha256")},
             "complete added method span "+node.name)
    restored=copy.deepcopy(new_tree)
    restored_class=[n for n in restored.body if isinstance(n,ast.ClassDef) and n.name=="Tensor"][0]
    restored_class.body=[n for n in restored_class.body
                         if not (isinstance(n,ast.FunctionDef) and n.name in METHODS)]
    need(ast.dump(restored,include_attributes=False)==ast.dump(old_tree,include_attributes=False),
         "entire original module AST unchanged after removing only four additions")
    need(plan["schema"]=="heptatorch.tensor.transpose-aliases.fixed47.source-and-reference-control-plan.v1"
        and plan["counts"]==dict(cases=47,success=24,expected_refusals=23)
        and len(plan["cases"])==47 and [r["ordinal"] for r in plan["cases"]]==list(range(47)),
        "complete fixed47 population")
    need(component["control_plan"]==PLAN and all(component[k] is False
        for k in ("actual_CPython","actual_Torch","actual_native","numeric_qualification")),
        "source component does not invent prior execution")

def run_case(torch,module,plan_row):
    row=dict(plan=plan_row,status="ENTERED",checks=[],actual_Torch=True,
             actual_frontend_source=True,actual_native=False,numeric_qualification=False)
    adapter=RealTorchPermuteReferenceAdapter(torch,module)
    def check(value,message):
        row["checks"].append(dict(name=message,passed=bool(value)))
        need(value,message)
    try:
        left_root,left_parent=make_input(torch,plan_row)
        right_root,right_parent=make_input(torch,plan_row)
        source=adapter.wrap(left_parent)
        before_left=snapshot(torch,left_parent)
        before_right=snapshot(torch,right_parent)
        row["complete_before"]=dict(candidate_parent=before_left,reference_parent=before_right,
            candidate_root=snapshot(torch,left_root),reference_root=snapshot(torch,right_root))
        check(before_left==before_right and row["complete_before"]["candidate_root"]
              ==row["complete_before"]["reference_root"],"independent equal real Torch inputs")
        method=plan_row["method"]
        call=plan_row["call"]
        left=right=None
        left_error=right_error=None
        try:
            left=getattr(source,method)(*(argument(x) for x in call["args"]),
                **{k:argument(v) for k,v in call["kwargs"].items()})
        except BaseException as error:
            left_error=error
        try:
            right=getattr(right_parent,method)(*(argument(x) for x in call["args"]),
                **{k:argument(v) for k,v in call["kwargs"].items()})
        except BaseException as error:
            right_error=error
        row["complete_call_exceptions"]=dict(
            candidate=None if left_error is None else error_record(left_error),
            reference=None if right_error is None else error_record(right_error))
        if plan_row["expected"]=="refusal":
            cls={"TypeError":TypeError,"ValueError":ValueError,
                 "IndexError":IndexError,"RuntimeError":RuntimeError}[plan_row["expected_error"]]
            check(type(left_error) is cls and type(right_error) is cls,"exact expected exception classes")
            check(left is None and right is None and adapter.permute_calls==[],
                  "refusal precedes every permute reference dispatch")
            if plan_row["exact_error_message"]:
                check(str(left_error)==str(right_error),"complete exact upstream error message")
            row["exact_error_message_required"]=plan_row["exact_error_message"]
            check(snapshot(torch,left_parent)==before_left and snapshot(torch,right_parent)==before_right,
                  "rejected operations leave both actual parents unchanged")
            check(left_root.grad is None and right_root.grad is None,"refusals create no root gradient")
            row["status"]="PASS_EXPECTED_REFUSAL"
        else:
            check(left_error is None and right_error is None,"both real operations returned successfully")
            check(type(left) is module.Tensor and isinstance(right,torch.Tensor),
                  "original candidate Tensor wrapper and actual Torch oracle output")
            output=adapter.underlying(left)
            check(len(adapter.permute_calls)==1,"exactly one complete normalized permute dispatch")
            check(left is not source and left._handle!=source._handle,"distinct frontend wrapper and handle")
            lout,rout=snapshot(torch,output),snapshot(torch,right)
            row["complete_forward"]=dict(candidate=lout,reference=rout,
                candidate_grad_fn=None if output.grad_fn is None else type(output.grad_fn).__name__,
                reference_grad_fn=None if right.grad_fn is None else type(right.grad_fn).__name__)
            check(lout==rout,"whole shape stride offset dtype flags version and logical bytes")
            la,ra=alias_facts(left_parent,output,left_root),alias_facts(right_parent,right,right_root)
            row["complete_alias"]=dict(candidate=la,reference=ra)
            predicates=("distinct_result_object","result_is_view","same_complete_storage",
                        "same_original_root","same_version")
            check(all(la[k] is True and ra[k] is True for k in predicates),
                  "actual view alias preserves original root storage and shared version")
            if plan_row["requires_grad"]:
                seed_left=torch.arange(1,output.numel()+1,dtype=output.dtype,device="cpu").reshape(output.shape)
                seed_right=torch.arange(1,right.numel()+1,dtype=right.dtype,device="cpu").reshape(right.shape)
                row["complete_gradient_seed"]=dict(candidate=snapshot(torch,seed_left),
                                                    reference=snapshot(torch,seed_right))
                check(row["complete_gradient_seed"]["candidate"]==row["complete_gradient_seed"]["reference"],
                      "same complete nonuniform gradient seed")
                output.retain_grad()
                right.retain_grad()
                output.backward(seed_left)
                right.backward(seed_right)
                check(left_root.grad is not None and right_root.grad is not None
                      and output.grad is not None and right.grad is not None,
                      "actual root and retained-view gradients exist")
                row["complete_backward"]=dict(candidate_root=snapshot(torch,left_root.grad),
                    reference_root=snapshot(torch,right_root.grad),
                    candidate_retained=snapshot(torch,output.grad),
                    reference_retained=snapshot(torch,right.grad))
                check(row["complete_backward"]["candidate_root"]==row["complete_backward"]["reference_root"],
                      "whole actual root gradient metadata and bits")
                check(row["complete_backward"]["candidate_retained"]==row["complete_backward"]["reference_retained"],
                      "whole actual retained-view gradient metadata and bits")
            if plan_row["mutate_after"]:
                check(not plan_row["requires_grad"] and output.numel()>0,"fixed nongrad mutation")
                old_l,old_r=int(left_root._version),int(right_root._version)
                output[(0,)*output.dim()].add_(100)
                right[(0,)*right.dim()].add_(100)
                row["complete_mutation"]=dict(candidate_root=snapshot(torch,left_root),
                    reference_root=snapshot(torch,right_root),
                    candidate_parent=snapshot(torch,left_parent),
                    reference_parent=snapshot(torch,right_parent),
                    candidate_result=snapshot(torch,output),reference_result=snapshot(torch,right))
                mutation=row["complete_mutation"]
                check(all(mutation["candidate_"+key]==mutation["reference_"+key]
                    for key in ("root","parent","result")),"complete alias mutation bytes and metadata")
                check(int(left_root._version)==old_l+1 and int(right_root._version)==old_r+1
                      and int(output._version)==int(left_parent._version)==int(left_root._version)
                      and int(right._version)==int(right_parent._version)==int(right_root._version),
                      "one original shared version increment after alias mutation")
            else:
                check(snapshot(torch,left_parent)==before_left and snapshot(torch,right_parent)==before_right,
                      "forward and backward leave original data and version unchanged")
            row["status"]="PASS_SUCCESS_AND_REFERENCE_PARITY"
    except BaseException as error:
        row["status"]="FAIL"
        row["complete_primary"]=error_record(error)
    finally:
        row["complete_candidate_metadata_calls"]=adapter.metadata_calls
        row["complete_candidate_permute_calls"]=adapter.permute_calls
        try:
            adapter.close()
            row["all_original_wrapper_finalizers_detached"]=True
        except BaseException as error:
            row["status"]="FAIL"
            row["complete_cleanup_failure"]=error_record(error)
    return row

def closed_handle_controls(torch,module):
    rows=[]
    for state in ("tensor_closed","runtime_closed"):
        for method in METHODS:
            adapter=RealTorchPermuteReferenceAdapter(torch,module)
            wrapper=adapter.wrap(torch.arange(6,dtype=torch.float64).reshape(2,3))
            if state=="tensor_closed":
                wrapper._closed=True
            else:
                adapter._closed=True
            observed=None
            try:
                getattr(wrapper,method)(*(() if method=="t" else (0,1)))
            except BaseException as error:
                observed=error
            passed=(type(observed) is RuntimeError
                and str(observed)=="this Tensor's native public handle has been closed"
                and adapter.metadata_calls==[] and adapter.permute_calls==[])
            rows.append(dict(state=state,method=method,passed=passed,
                complete_exception=None if observed is None else error_record(observed),
                metadata_calls=0,permute_calls=0,actual_native=False,actual_Torch_method_comparison=False))
            adapter.close()
    return rows

def run_controls(torch,candidate_raw,component,plan,output_root):
    root=Path.cwd().resolve(strict=True)
    output=Path(output_root).absolute()
    need(output.resolve(strict=True)==output and output.is_dir() and not output.is_symlink()
         and not list(output.iterdir()),"new canonical empty control output directory")
    report=dict(schema="heptatorch.tensor.transpose-aliases.actual-frontend-reference-controls.v1",
        status="ENTERED",candidate=CANDIDATE,component=COMPONENT,plan=PLAN,values=VALUES,
        execution_scope="whole candidate Tensor methods with an explicit real-Torch-permute reference adapter",
        actual_CPython=True,actual_Torch=True,actual_native=False,actual_HIA=False,
        Runtime_constructor_executed=False,original_Owner_executed=False,
        numeric_qualification=False,production_admission_granted=False,
        complete_cases=[],complete_closed_handle_controls=[],complete_output_files=[])
    modules={}
    primary=None
    try:
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
            and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site
            and __debug__ and not sys.flags.optimize,"original isolated CPython3.12 reference child")
        if isinstance(candidate_raw,str):
            candidate_raw=candidate_raw.encode("utf-8")
        need(type(candidate_raw) is bytes and candidate_raw==fixed(root,CANDIDATE),
             "whole supplied candidate equals fixed repository bytes")
        need(component==json.loads(fixed(root,COMPONENT)) and plan==json.loads(fixed(root,PLAN)),
             "complete fixed component and all47 plan rows")
        check_component(candidate_raw,component,plan)
        report["complete_source_forward_inverse_and_AST_verified"]=True
        need(str(torch.__version__)=="2.15.0+cpu"
            and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            and torch.version.cuda is None and torch.version.hip is None
            and torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1
            and torch.get_default_dtype() is torch.float32,"unchanged fixed actual Torch profile")
        report["actual_reference_profile"]=dict(version=str(torch.__version__),
            git_version=torch.version.git_version,module_file=str(Path(torch.__file__).resolve()),
            cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
            default_dtype=str(torch.get_default_dtype()),original_private_begin_required=True)
        module,modules=load_complete_candidate(root,candidate_raw)
        report["whole_candidate_and_original_values_imported"]=True
        for row in plan["cases"]:
            result=run_case(torch,module,row)
            report["complete_cases"].append(result)
            report["complete_output_files"].append(write_json(output/("case-%02d.json"%row["ordinal"]),result))
        report["complete_closed_handle_controls"]=closed_handle_controls(torch,module)
        report["complete_output_files"].append(write_json(output/"closed-handle-controls.json",
            report["complete_closed_handle_controls"]))
        cases=report["complete_cases"]
        report["case_count"]=len(cases)
        report["successful_reference_parities"]=sum(r["status"]=="PASS_SUCCESS_AND_REFERENCE_PARITY" for r in cases)
        report["expected_refusals"]=sum(r["status"]=="PASS_EXPECTED_REFUSAL" for r in cases)
        report["complete_backward_comparisons"]=sum("complete_backward" in r for r in cases)
        report["complete_mutation_comparisons"]=sum("complete_mutation" in r for r in cases)
        report["actual_reference_adapter_permute_calls"]=sum(len(r["complete_candidate_permute_calls"]) for r in cases)
        report["failed_cases"]=sum(r["status"]=="FAIL" for r in cases)
        report["checks"]=sum(len(r["checks"]) for r in cases)
        need(report["case_count"]==47 and report["successful_reference_parities"]==24
            and report["expected_refusals"]==23 and report["failed_cases"]==0
            and report["actual_reference_adapter_permute_calls"]==24
            and report["complete_backward_comparisons"]==22
            and report["complete_mutation_comparisons"]==1,"entire fixed47 actual reference population")
        need(len(report["complete_closed_handle_controls"])==8
            and all(r["passed"] is True for r in report["complete_closed_handle_controls"]),
            "all eight unchanged closed Tensor/runtime refusals")
        need(all(c["passed"] is True for r in cases for c in r["checks"]),"every recorded finite check")
        need(module._ACTIVE.get() is None,"complete control run never constructs or activates Runtime")
        for pin in (CANDIDATE,COMPONENT,PLAN,VALUES):
            fixed(root,pin)
        report["status"]="PASS_ACTUAL_WHOLE_FRONTEND_AND_FIXED_TORCH_REFERENCE_ONLY"
    except BaseException as error:
        primary=error
        report["status"]="FAIL_ACTUAL_FRONTEND_REFERENCE_CONTROLS"
        report["complete_primary"]=error_record(error)
        raise
    finally:
        cleanup=[]
        for name,value in reversed(list(modules.items())):
            if sys.modules.get(name) is value:
                del sys.modules[name]
            else:
                cleanup.append(name)
        report["source_package_cleanup_conflicts"]=cleanup
        report["primary_present"]=primary is not None
        if cleanup and primary is not None:
            primary.add_note("candidate module cleanup conflicts: "+repr(cleanup))
        if cleanup and primary is None:
            report["status"]="FAIL_CANDIDATE_MODULE_CLEANUP"
        write_json(output/"transpose-report.json",report)
        if cleanup and primary is None:
            raise ValueError("candidate module identity changed during finite SOURCE controls")
    return report
