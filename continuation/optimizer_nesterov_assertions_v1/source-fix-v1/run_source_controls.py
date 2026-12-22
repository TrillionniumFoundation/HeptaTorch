#!/usr/bin/env python3
"""SOURCE-only regression of the real Nesterov case and original strict reader expression."""
import argparse
import ast
import copy
import hashlib
import json
import sys
import traceback
import types
from pathlib import Path

MESSAGE = "every original reference scenario and all of its actual assertions passed"
CASE = "sgd-nesterov-maximize"

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def write(path, value):
    raw=(json.dumps(value,ensure_ascii=True,sort_keys=True,indent=2)+"\n").encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
    need(path.read_bytes()==raw,"whole SOURCE output readback")
    return dict(path=str(path),**identity(raw))

def load_module(path, raw, name):
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def strict_expression(raw):
    tree=ast.parse(raw)
    functions=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="read_reference"]
    need(len(functions)==1,"one complete actual read_reference function")
    calls=[node for node in ast.walk(functions[0]) if isinstance(node,ast.Call)
           and isinstance(node.func,ast.Attribute) and node.func.attr=="need"
           and len(node.args)==2 and isinstance(node.args[1],ast.Constant) and node.args[1].value==MESSAGE]
    need(len(calls)==1,"one original complete actual reference-case guard")
    expression=ast.Expression(body=copy.deepcopy(calls[0].args[0]))
    ast.fix_missing_locations(expression)
    return compile(expression,"<original complete strict reference expression>","eval"),ast.get_source_segment(raw.decode(),calls[0])

class MarkerTensor:
    def __init__(self, backend, label):
        self.backend=backend
        self.label=label
    def sum(self):
        self.backend.trace.append(["sum",self.label])
        return self
    def backward(self):
        self.backend.trace.append(["backward",self.label])
    def square(self):
        raise AssertionError("The actual fixed Nesterov case must retain square=False.")

class FixtureBackend:
    kind="pinned-Torch"
    def __init__(self, results=(None,None), raises=(None,None)):
        self.results=results
        self.raises=raises
        self.trace=[]
        self.steps=0
        backend=self
        class Module:
            pass
        def Parameter(value,requires_grad=True):
            backend.trace.append(["Parameter",value.label,requires_grad])
            return value
        self.nn=types.SimpleNamespace(Module=Module,Parameter=Parameter)
    def tensor(self,values,shape,dtype,requires_grad=False):
        self.trace.append(["tensor",list(values),list(shape),dtype,requires_grad])
        return MarkerTensor(self,"parameter")
    def snapshot(self,value):
        self.trace.append(["snapshot",value.label])
        return dict(dtype="float32",shape=[2],logical_hex="source-fixture-marker",version=0,
                    tensor_identity="marker",storage_identity="marker")
    def is_tensor(self,value):
        return isinstance(value,MarkerTensor)
    def make_optimizer(self,algorithm,params,**options):
        params=list(params)
        self.trace.append(["make_optimizer",algorithm,[p.label for p in params],dict(options)])
        backend=self
        class Optimizer:
            def zero_grad(self):
                backend.trace.append(["zero_grad"])
            def step(self):
                index=backend.steps
                backend.steps+=1
                backend.trace.append(["step",backend.steps])
                error=backend.raises[index]
                if error is not None:
                    raise error
                return backend.results[index]
            def state_dict(self):
                backend.trace.append(["state_dict"])
                return dict(state={0:dict(momentum_buffer=params[0])},
                            param_groups=[dict(options)])
        return Optimizer()

def execute(module, results=(None,None), raises=(None,None)):
    backend=FixtureBackend(results,raises)
    result=None
    error=None
    try:
        result=module.scenario(backend,CASE)
    except BaseException as exc:
        error=dict(type=type(exc).__name__,message=str(exc),
                   complete_traceback=traceback.format_exc())
    return dict(result=result,error=error,complete_calls=backend.trace,step_calls=backend.steps)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    repo=args.repository.resolve(strict=True)
    out=args.output.absolute()
    need(not out.exists() and out.resolve()==out,"fresh complete SOURCE output directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.optimizer.nesterov-return-assertion.source-controls.v1",
                status="FAIL",cases=[],actual_CPython_executed=True,
                actual_Torch_executed=False,actual_native_executed=False,
                fixture_scope="Real full original/candidate Python scenario functions with explicit nonnumeric call-recording backend; actual complete strict reader expression.",
                full_original_reader_unchanged=True)
    try:
        input_raw=args.input.read_bytes()
        config=json.loads(input_raw)
        report["input_identity"]=identity(input_raw)
        bodies={}
        report["complete_input_identities"]={}
        for role in ("original","candidate","strict_reader"):
            pin=config[role]
            path=repo/pin["path"]
            raw=path.read_bytes()
            need(all(identity(raw)[key]==pin[key] for key in ("blob_sha","bytes","sha256")),
                 "exact whole source input "+role)
            bodies[role]=raw
            report["complete_input_identities"][role]=dict(path=str(path),**identity(raw))
        original=load_module(repo/config["original"]["path"],bodies["original"],"original_nesterov_source")
        candidate=load_module(repo/config["candidate"]["path"],bodies["candidate"],"candidate_nesterov_source")
        expression,source=strict_expression(bodies["strict_reader"])
        report["complete_original_strict_expression"]=source
        def accepted(row):
            return bool(eval(expression,{"type":type,"list":list,"all":all},
                             {"row":row,"expected_status":"PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"}))
        def record(name,predicate,evidence):
            need(predicate,name)
            report["cases"].append(dict(name=name,passed=True,complete_evidence=evidence))
        before=execute(original)
        after=execute(candidate)
        record("original actual Nesterov scenario returns empty assertions and the original strict guard rejects",
               before["error"] is None and before["result"]["assertions"]==[] and not accepted(before["result"]),before)
        record("candidate actual Nesterov scenario retains both real calls and passes the original strict guard",
               after["error"] is None and after["step_calls"]==2 and len(after["result"]["assertions"])==2
               and all(row["passed"] is True for row in after["result"]["assertions"])
               and accepted(after["result"]),after)
        left=copy.deepcopy(before["result"]);right=copy.deepcopy(after["result"])
        left.pop("assertions");right.pop("assertions")
        record("every original backend call and all nonassertion result fields remain exact",
               before["complete_calls"]==after["complete_calls"] and left==right,
               dict(before=before,after=after))
        for label,returns,expected in (("first step",("non-None",None),1),("second step",(None,0),2)):
            old=execute(original,returns)
            new=execute(candidate,returns)
            record(label+" non-None actual return is rejected",
                   old["error"] is None and new["error"] is not None
                   and new["error"]["type"]=="ValueError" and new["step_calls"]==expected
                   and new["error"]["message"]=="sgd-nesterov-maximize: Nesterov maximize step without closure returns None",
                   dict(original=old,candidate=new))
        for ordinal in (0,1):
            values=[None,None];values[ordinal]=RuntimeError("real step refusal "+str(ordinal+1))
            old=execute(original,raises=tuple(values))
            new=execute(candidate,raises=tuple(values))
            record("step "+str(ordinal+1)+" original exception and prior call trace are preserved",
                   old["error"] is not None and new["error"] is not None
                   and old["error"]["type"]==new["error"]["type"]=="RuntimeError"
                   and old["error"]["message"]==new["error"]["message"]
                   and old["complete_calls"]==new["complete_calls"] and new["step_calls"]==ordinal+1,
                   dict(original=old,candidate=new))
        mutations=(
            ("wrong backend",lambda row:row.update(backend="native")),
            ("wrong status",lambda row:row.update(status="FAIL")),
            ("empty assertions",lambda row:row.update(assertions=[])),
            ("non-list assertions",lambda row:row.update(assertions=tuple(row["assertions"]))),
            ("false assertion",lambda row:row["assertions"][1].update(passed=False)),
            ("integer assertion",lambda row:row["assertions"][0].update(passed=1)),
        )
        for label,mutate in mutations:
            row=copy.deepcopy(after["result"]);mutate(row)
            record("unchanged strict reader rejects "+label,not accepted(row),row)
        need(len(report["cases"])==13,"exact finite SOURCE regression population")
        report.update(status="PASS_NESTEROV_ACTUAL_SOURCE_RETURN_ASSERTIONS",case_count=len(report["cases"]))
    except BaseException as error:
        report["complete_primary"]=dict(type=type(error).__name__,message=str(error),
                                       complete_traceback=traceback.format_exc())
        raise
    finally:
        fact=write(out/"report.json",report)
        print("COMPLETE_NESTEROV_SOURCE_CONTROL_REPORT "+json.dumps(dict(status=report["status"],report=fact)))
    print(report["status"])

if __name__=="__main__":
    main()
