"""Finite SOURCE controls for the exact Runtime.mse_loss method.

These controls use a declared fake Owner and metadata replies. They perform no
network, subprocess, native HIA or Torch work. Running this file later requires
the already frozen candidate Runtime text; it does not import that Runtime.
"""
import ast
import contextlib
import copy
import json
from pathlib import Path

COMPONENT = {"bytes": 398547, "sha256": "d506948261851dc2a42da14720c21f6ff93ac35f17f7cd4baac1cff7fd9d7a61"}
SOURCE = {"bytes": 1, "sha256": "0" * 64}  # explicitly NON_NATIVE metadata


def _require(value, label):
    if not value:
        raise AssertionError(label)


class NativeRefusal(RuntimeError):
    pass


class Value:
    def __init__(self, handle, *, foreign=False):
        self._handle = handle
        self.foreign = foreign
        self.closed = 0
        self._training_f64_graph = False
        self.cleanup_error = None

    def close(self):
        self.closed += 1
        if self.cleanup_error is not None:
            raise self.cleanup_error


def metadata(code=4, shape=(2,), requires=1, *, storage=100, version_handle=200):
    count = 1
    for n in shape:
        count *= n
    strides = []
    stride = 1
    for n in reversed(shape):
        strides.append(stride)
        stride *= max(n, 1)
    return dict(dtype_code=code, dtype_width=8 if code == 4 else 4,
                shape=shape, strides=tuple(reversed(strides)), numel=count,
                requires_grad=requires, is_leaf=True, version=0,
                storage=storage, version_handle=version_handle,
                storage_offset=0, storage_numel=count,
                native_query="complete fake public13",
                native_dtype_query="complete fake public96")


class Owner:
    def __init__(self, *, code=4, left_requires=1, right_requires=1, shape=(2,)):
        self._lock = contextlib.nullcontext()
        self._proof = {"source": SOURCE}
        self._spec = {"f64_mse_mean": dict(
            schema="heptatorch.f64-mse.mean-profile.v1", source=SOURCE,
            function_component=COMPONENT,
            profile_id="x86-avx2-f64-sum-ilp4-serial-v1",
            effective_sum_lanes=4, reference_threads=1,
            opcode=16, node_kind=63292, public_wire_lane_argument=False)}
        self.left, self.right, self.result = Value(1), Value(2), Value(3)
        self.facts = {
            1: metadata(code, shape, left_requires),
            2: metadata(code, shape, right_requires, storage=101, version_handle=201),
            3: metadata(code, (), int(bool(left_requires or right_requires)),
                        storage=102, version_handle=202)}
        self.facts[3]["is_leaf"] = not bool(left_requires or right_requires)
        self.events = []
        self._broken = False
        self.errors = []
        self.native_error = None
        self.output_change = None
        self.source_change = None

    def _check_open(self):
        self.events.append("check_open")

    def _drain_locked(self):
        self.events.append("drain")

    def _require_tensor(self, value):
        if value.foreign:
            raise ValueError("foreign Owner")
        self.events.append(["require", value._handle])

    def _metadata_locked(self, value):
        self.events.append(["metadata", value._handle])
        return copy.deepcopy(self.facts[value._handle])

    def _exchange_locked(self, commands):
        self.events.append(["exchange", commands])
        if self.native_error is not None:
            raise self.native_error
        if self.output_change is not None:
            self.facts[3].update(self.output_change)
        if self.source_change is not None:
            handle, values = self.source_change
            self.facts[handle].update(values)
        return ({"value": 3, "payload": b""},)

    def _adopt_locked(self, record):
        self.events.append(["adopt", record["value"]])
        return self.result

    def _postcondition(self, value, message):
        if not value:
            self._broken = True
            error = RuntimeError(message)
            self.errors.append(error)
            raise error


def run(candidate_path):
    raw = Path(candidate_path).read_text(encoding="utf-8")
    tree = ast.parse(raw, filename=str(candidate_path))
    runtime = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Runtime")
    method = next(n for n in runtime.body if isinstance(n, ast.FunctionDef) and n.name == "mse_loss")
    scope = {"_MSE_FUNCTION_COMPONENT": COMPONENT}
    # Same dictionary is both globals and locals, including comprehension scope.
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(candidate_path), "exec"), scope, scope)
    call = scope["mse_loss"]
    results = []

    def invoke(label, owner, expected=None, *, target=None, post=None):
        primary = None
        value = None
        try:
            value = call(owner, owner.left, owner.right if target is None else target)
        except BaseException as error:
            primary = error
        if expected is None:
            _require(primary is None and value is owner.result, label + " complete success")
        else:
            _require(isinstance(primary, expected), label + " original failure class")
        if post is not None:
            post(owner, primary)
        results.append(dict(label=label,passed=True,
            exception=None if primary is None else dict(
                type=type(primary).__name__, message=str(primary),
                notes=list(getattr(primary, "__notes__", []))),
            events=owner.events, result_closed=owner.result.closed,
            broken=owner._broken, output_graph_flag=owner.result._training_f64_graph))

    def successful_f64(o, e):
        _require(o.events.count(["exchange", [(16, 1, 2)]]) == 1, "one exact native16")
        _require(not o._broken and o.result.closed == 0, "live result and Owner")

    for name, l, r in (("no-grad",0,0),("self",1,0),("target",0,1),("both",1,1)):
        o = Owner(left_requires=l,right_requires=r)
        invoke("F64-" + name,o,post=successful_f64)
        _require(o.result._training_f64_graph == bool(l or r),"captured graph flag")
    for shape in ((),(1,),(1,1),(2,0,1),(1,1,1,1)):
        invoke("F64-shape-" + repr(shape),Owner(shape=shape),post=successful_f64)
    o=Owner();o.right=o.left
    invoke("same Tensor two native edges",o,post=lambda o,e:_require(
        ["exchange",[(16,1,1)]] in o.events,"exact alias handles"))
    o=Owner(code=0)
    invoke("preserved F32 native path",o,post=lambda o,e:_require(
        [x for x in o.events if isinstance(x,list) and x[0]=="metadata"]
          == [["metadata",1],["metadata",3]]
        and ["exchange",[(16,1,2)]] in o.events
        and not o.result._training_f64_graph,"F32 no new result graph or target probes"))
    for label,change in (
        ("missing",None),("lane8",("effective_sum_lanes",8)),
        ("threads2",("reference_threads",2)),("wrong component",("function_component",{})),
        ("other source",("source",{"bytes":2,"sha256":"1"*64}))):
        o=Owner()
        if change is None:o._spec={}
        else:o._spec["f64_mse_mean"][change[0]]=change[1]
        invoke("profile-"+label,o,NotImplementedError,post=lambda o,e:_require(
            not any(isinstance(x,list) and x[0]=="exchange" for x in o.events)
            and not o._broken and o.result.closed==0,"profile refuses before native16"))
    for label,change in (
        ("wrong result dtype",{"dtype_code":0,"dtype_width":4}),
        ("wrong scalar shape",{"shape":(1,)}),
        ("missing target gradient flag",{"requires_grad":0,"is_leaf":True}),
        ("aliased Storage",{"storage":100}),
        ("aliased Version",{"version_handle":200}),
        ("nonzero new Version",{"version":1})):
        o=Owner(left_requires=0,right_requires=1);o.output_change=change
        invoke(label,o,RuntimeError,post=lambda o,e:_require(
            o._broken and o.result.closed==1 and o.errors[-1] is e,
            "invariant primary is recorded and result released"))
    for handle in (1,2):
        o=Owner();o.source_change=(handle,{"version":1})
        invoke("source Version changed "+str(handle),o,RuntimeError,post=lambda o,e:_require(
            o._broken and o.result.closed==1,"both source snapshots enforced"))
    o=Owner();o.output_change={"dtype_code":0};o.result.cleanup_error=OSError("declared cleanup")
    invoke("cleanup cannot replace primary",o,RuntimeError,post=lambda o,e:_require(
        o.errors[-1] is e and any("declared cleanup" in n for n in e.__notes__),
        "original postcondition and cleanup note retained"))
    o=Owner();original=NativeRefusal("declared native status6");o.native_error=original
    invoke("native refusal is unchanged",o,NativeRefusal,post=lambda o,e:_require(
        e is original and not o._broken and o.result.closed==0,"no fabricated native commit"))
    o=Owner();o.right.foreign=True
    invoke("different Owner before request",o,ValueError,post=lambda o,e:_require(
        not any(isinstance(x,list) and x[0]=="exchange" for x in o.events),"no foreign request"))
    return dict(schema="heptatorch.f64-mse.public-adapter-controls.v1",
                qualification="NON_NATIVE_EXECUTED_METHOD_WITH_DECLARED_FAKE_OWNER",
                actual_native=False,actual_Torch=False,count=len(results),complete_results=results)


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--runtime-source",required=True)
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    result=run(args.runtime_source)
    Path(args.output).write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")
