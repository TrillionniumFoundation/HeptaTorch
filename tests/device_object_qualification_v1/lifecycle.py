#!/usr/bin/env python3
"""Actual documented C-API ownership, activation, copy/pickle and context controls.

These are explicit receiver operational controls. They do not replace any of the
43688 original public-reference requests, and do not qualify tensor factories,
accelerator execution, private-backend renaming or all torch.device semantics.
"""
import argparse
import copy
import gc
import importlib.util
import json
import os
from pathlib import Path
import pickle
import sys
import traceback
import weakref

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BRIDGE = ROOT / "tools/public_device_object_v1/bridge.py"
BRIDGE_PIN = {"bytes":16118,"sha256":"7885456b75b34e55ce2b3016855b2112ba89bd987eaa039a57b67c4ad2db3869"}
DISPATCH_PIN = {"bytes":11746,"sha256":"2fca3a9b30fe463febb95d532c972e89df44b686aacaa6e026fa1a83a2a08269"}
COMMON = {"bytes":5265,"sha256":"af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"}
common_path = ROOT / "tests/device_value_reference_v1/common.py"
spec = importlib.util.spec_from_file_location("device_object_lifetime_common",common_path)
common = importlib.util.module_from_spec(spec)
raw_common = common_path.read_bytes()
import hashlib
if dict(bytes=len(raw_common),sha256=hashlib.sha256(raw_common).hexdigest()) != COMMON:
    raise ValueError("complete original byte/input helpers")
exec(compile(raw_common,str(common_path),"exec",dont_inherit=True,optimize=0),common.__dict__)


def exception(error):
    return dict(type=dict(module=type(error).__module__,name=type(error).__name__,
                          qualname=type(error).__qualname__),
        message=str(error),message_utf8_hex=str(error).encode("utf-8",errors="surrogatepass").hex(),
        repr=repr(error),args_repr=repr(error.args),attributes_repr=repr(vars(error)),
        traceback="".join(traceback.format_exception(type(error),error,error.__traceback__,chain=True)))


def collect():
    return [gc.collect() for unused in range(3)]


def partial(adapter):
    """Six actual C-API construction failures, separate from native value tests."""
    reports = []
    class Probe:
        def __init__(self,mode,error):
            self.mode,self.error,self.calls = mode,error,[]
        def __call__(self,*args):
            self.calls.append(list(args))
            if self.mode == "raise":
                raise self.error
            return {"noninteger":None,"negative":-1,"zero":0,
                    "too-many":257,"status":1 << 32}[self.mode]
    for mode in ("raise","noninteger","negative","zero","too-many","status"):
        original = RuntimeError("original device context construction failure "+mode)
        probe = Probe(mode,original)
        weak = weakref.ref(probe)
        active = adapter.current()
        try:
            adapter.create(probe,lambda *args:None,lambda *args:None,lambda *args:None)
        except Exception as error:
            same = error is original
            row = dict(mode=mode,exception=exception(error),
                       original_exception_identity_preserved=same if mode == "raise" else None)
        else:
            raise ValueError("partial C-API construction unexpectedly succeeded")
        common.need(probe.calls == [[7,0,0,0]] and adapter.current() is active
                    and (mode != "raise" or same),
                    "whole partial admission callback and unchanged active context")
        row["actual_callbacks"] = probe.calls
        probe.error = None
        probe = original = active = None
        row["collections"] = collect()
        common.need(weak() is None,"every failed context releases its callback owner")
        row["partial_backend_released"] = True
        reports.append(row)
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","object-adapter","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("library-sha256","object-adapter-sha256"):
        parser.add_argument("--"+name,required=True)
    args = parser.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                and sys.dont_write_bytecode and not sys.flags.optimize
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
                "real isolated CPython3.12 operational-control process")
    common.need("torch" not in sys.modules and dict(os.environ) ==
                dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC"),
                "no reference implementation and the complete clean process environment")
    first,second,adapter_path = [path.resolve(strict=True)
                                for path in (args.first,args.second,args.object_adapter)]
    common.need(first != second and first.stat().st_ino != second.stat().st_ino,
                "two physically distinct actual cold native library files")
    output = args.output.absolute()
    common.need(output == output.resolve() and not output.exists(),"fresh complete lifetime-control output")
    output.mkdir(parents=True)
    inputs = common.Inputs()
    source = common.identity(inputs.read(Path(__file__)))
    inputs.read(common_path,COMMON)
    for path in (first,second):
        inputs.read(path,dict(sha256=args.library_sha256))
    inputs.read(adapter_path,dict(sha256=args.object_adapter_sha256))
    bridge = common.module(BRIDGE,BRIDGE_PIN,inputs,"device_object_lifecycle_native_bridge")
    inputs.read(ROOT / "tools/public_device_object_v1/dispatch.py",DISPATCH_PIN)
    a = bridge.load(first,sha256=args.library_sha256,object_adapter=adapter_path,
        object_adapter_sha256=args.object_adapter_sha256,dispatch_pin=DISPATCH_PIN,
        directory=output / "first-native")
    adapter = a._object_adapter
    common.need(adapter.activate(a) is None,"first actual context explicitly activated")
    b = bridge.load(second,sha256=args.library_sha256,object_adapter=adapter_path,
        object_adapter_sha256=args.object_adapter_sha256,dispatch_pin=DISPATCH_PIN,
        directory=output / "second-native")
    common.need(adapter.current() is a and a.device is b.device,
                "creating an inactive second owner preserves the first active owner and static type")
    references = dict(first=weakref.ref(a),second=weakref.ref(b))
    native_references = dict(first=weakref.ref(a._native),second=weakref.ref(b._native))
    common.need(a._native._index == b._native._index == 1,
                "each context admitted through one real registration callback")
    bare_type,unbound_type = a.device,a.device.type
    objects,operations = {},[]
    def owner_name(value):
        context = adapter.owner(value)
        result = next((name for name,reference in references.items() if reference() is context),None)
        common.need(result is not None,"actual retained object belongs to one of the two real owners")
        return result
    def pack(value):
        if adapter.is_device(value):
            return dict(kind="device",owner=owner_name(value),
                descriptor=adapter.descriptor(value),type=value.type,index=value.index,
                hash=hash(value),str=str(value),repr=repr(value))
        if value is bare_type:
            return dict(kind="static-device-type",repr=repr(value),owns_backend=False)
        if type(value) in (tuple,list):
            return dict(kind=type(value).__name__,items=[pack(item) for item in value])
        if type(value) is dict:
            return dict(kind="dict",items=[[str(key),pack(item)] for key,item in value.items()])
        if type(value) is bytes:
            return dict(kind="bytes",hex=value.hex())
        if value is None or type(value) in (bool,int,str):
            return dict(kind=type(value).__name__,value=value)
        if any(reference() is value for reference in references.values()):
            return dict(kind="context",owner=next(name for name,reference in references.items()
                                                 if reference() is value))
        raise ValueError("undeclared operational result "+repr(type(value)))
    def cursors(tag=None):
        result = {}
        for name,reference in native_references.items():
            native = reference()
            if native is None:
                close = inputs.json(output / (name+"-native/native-close.json"))
                result[name] = [close["actual_native_calls"],close["actual_state_events"]]
            else:
                if tag is not None:
                    native.case(tag)
                result[name] = [native._index,native._event_index]
        return result
    def take(label,function,expected_error=None):
        index = len(operations)
        before = cursors(index)
        try:
            value = function()
        except Exception as error:
            common.need(expected_error == type(error).__name__,"only the explicitly declared control may raise")
            outcome = dict(kind="raised",exception=exception(error))
        else:
            common.need(expected_error is None,"the explicit negative control must really raise")
            outcome = dict(kind="returned",result=pack(value))
        after = cursors()
        row = dict(index=index,label=label,before=before,after=after,outcome=outcome)
        operations.append(row)
        with (output / "operations.jsonl").open("ab") as stream:
            stream.write((common.canonical(row)+"\n").encode("ascii"))
        return row
    def make(name,context,text):
        common.need(adapter.current() is context,"constructor uses the explicit real active context")
        value = context.device(text)
        objects[name] = value
        common.need(adapter.owner(value) is context,"new instance retains its exact construction owner")
        return value
    try:
        take("first-construct-cpu",lambda:make("a",a,"cpu"))
        take("activate-second",lambda:adapter.activate(b))
        take("second-construct-cuda1",lambda:make("b",b,"cuda:1"))
        take("old-first-after-switch",lambda:objects["a"])
        take("unbound-first-getter",lambda:unbound_type.__get__(objects["a"],bare_type))
        take("second-getter",lambda:objects["b"].index)
        take("cross-context-equality",lambda:objects["a"] == objects["b"])
        with bridge.installed(b):
            for label,function in (("reduce-first",lambda:objects["a"].__reduce__()),
                ("copy-first",lambda:copy.copy(objects["a"])),
                ("deepcopy-first",lambda:copy.deepcopy(objects["a"]))):
                take(label,function)
            for protocol in range(6):
                def roundtrip(protocol=protocol):
                    raw = pickle.dumps(objects["a"],protocol=protocol)
                    value = pickle.loads(raw)
                    common.need(adapter.owner(value) is b and value == objects["a"],
                                "public pickle reconstructs through the actual currently installed owner")
                    return dict(protocol=protocol,pickle=raw,value=value)
                take("pickle-first-protocol-"+str(protocol),roundtrip)
            take("second-construct-negative-wrapped",lambda:make("negative",b,"cuda:128"))
            take("negative-reduce",lambda:objects["negative"].__reduce__())
            take("negative-copy-preserves-error",lambda:copy.copy(objects["negative"]),"RuntimeError")
            for protocol in range(6):
                take("negative-pickle-preserves-error-"+str(protocol),
                     lambda protocol=protocol:pickle.loads(pickle.dumps(objects["negative"],protocol=protocol)),
                     "RuntimeError")
            def contexts():
                common.need(bridge.current_context_device() is None,"fresh actual thread context stack")
                with objects["a"] as first_value:
                    common.need(first_value is objects["a"] and bridge.current_context_device() is first_value,
                                "first context retains actual instance and owner")
                    with objects["b"] as second_value:
                        common.need(second_value is objects["b"] and
                                    bridge.current_context_device() is second_value,
                                    "nested context retains the second instance")
                    common.need(bridge.current_context_device() is first_value,"nested context restores the first")
                common.need(bridge.current_context_device() is None,"ordinary context exit clears the live stack")
                return True
            take("nested-context-state",contexts)
            def unwind():
                original = RuntimeError("original context unwind")
                try:
                    with objects["a"]:
                        raise original
                except RuntimeError as error:
                    common.need(error is original and bridge.current_context_device() is None,
                                "context exit restores state and preserves the original exception")
                return True
            take("context-exception-unwind",unwind)
        take("six-partial-context-failures",lambda:partial(adapter))
        def constructor_control(mode):
            original = RuntimeError("original actual constructor callback failure")
            def constructor(native,args,kwargs):
                if mode == "raise":
                    raise original
                if mode == "noninteger":
                    return "invalid descriptor transport"
                if mode == "invalid-descriptor":
                    return (1 << 64)-1
                common.need(mode == "reentrant","one explicit constructor control")
                adapter.activate(a)
                return adapter.descriptor(objects["b"])
            context = adapter.create(b._native,constructor,lambda *args:None,lambda *args:None)
            weak = weakref.ref(context)
            previous = adapter.activate(context)
            value = None
            try:
                value = bare_type("cpu")
            except Exception as error:
                common.need(mode != "reentrant" and
                            (mode != "raise" or error is original),
                            "actual constructor failure preserves its original exception")
                result = dict(mode=mode,exception=exception(error),
                              original_exception_preserved=(error is original) if mode == "raise" else None)
            else:
                common.need(mode == "reentrant" and adapter.current() is a
                            and adapter.owner(value) is context,
                            "constructor keeps its pre-callback owner through a real reentrant activation change")
                result = dict(mode=mode,successful_reentrant_owner_preserved=True)
            finally:
                adapter.activate(previous)
            value = context = previous = original = constructor = None
            result["collections"] = collect()
            common.need(weak() is None and adapter.current() is b,
                        "every constructor control releases its temporary context and restores B")
            result["temporary_context_released"] = True
            return result
        for mode in ("raise","noninteger","invalid-descriptor","reentrant"):
            take("constructor-control-"+mode,lambda mode=mode:constructor_control(mode))
        # A retained bound reducer keeps A alive; the static type and unbound
        # descriptor intentionally carry no owner. No explicit dlclose is used.
        bound = objects["a"].__reduce__
        objects.pop("a")
        a = None
        take("bound-first-owner-survives",lambda:dict(
            collections=collect(),alive=references["first"]() is not None
                and native_references["first"]() is not None))
        common.need(references["first"]() is not None and native_references["first"]() is not None,
                    "the bound method retains its original real backend after an activation switch")
        with bridge.installed(b):
            take("surviving-first-bound-reducer",bound)
        bound = None
        take("drop-last-first-owner",lambda:dict(collections=collect(),
             released=references["first"]() is None and native_references["first"]() is None))
        common.need(references["first"]() is None and native_references["first"]() is None,
                    "dropping the last bound owner actually closes only the first native image")
        take("second-usable-after-first-close",lambda:objects["b"])
        take("deactivate-second",lambda:adapter.activate(None))
        objects.clear()
        b = None
        take("drop-last-second-owner",lambda:dict(collections=collect(),
             released=references["second"]() is None and native_references["second"]() is None))
        common.need(all(reference() is None for reference in references.values())
                    and all(reference() is None for reference in native_references.values())
                    and adapter.current() is None and bridge.current_context_device() is None,
                    "both native owners are actually released while bare type and descriptor survive")
        take("bare-type-without-active-owner",lambda:bare_type("cpu"),"RuntimeError")
        common.need(len(operations) == 39,"the entire fixed ordinary operational control population")
        final = cursors()
        retained = {path.relative_to(output).as_posix():common.identity(inputs.read(path))
                    for path in sorted(output.rglob("*")) if path.is_file()}
        report = dict(schema="heptatorch.public-device-object.operational-controls.v1",
            status="PASS_REAL_TWO_CONTEXT_LIFETIMES_AND_ALL_OPERATIONAL_CONTROLS",
            process=dict(pid=os.getpid(),ppid=os.getppid(),argv=list(sys.orig_argv),
                executable=str(Path(sys.executable).resolve(strict=True)),
                cwd=str(Path.cwd().resolve(strict=True)),environment=dict(os.environ)),
            producer_source=source,bridge_source=BRIDGE_PIN,dispatch_source=DISPATCH_PIN,
            libraries=[dict(path=str(path),**common.identity(inputs.read(path))) for path in (first,second)],
            adapter=dict(path=str(adapter_path),**common.identity(inputs.read(adapter_path))),
            actual_contexts=2,actual_control_operations=len(operations),complete_final_cursors=final,
            complete_partial_context_failures=6,complete_constructor_controls=4,
            no_backend_owner_in_static_type_or_unbound_descriptor=True,
            per_instance_and_bound_method_original_owner_retained=True,
            creating_second_context_does_not_activate_it=True,
            cross_context_switches_preserve_old_objects=True,
            ordinary_GC_releases_both_backends=True,explicit_close_used_on_success=False,
            actual_pickle_protocols=list(range(6)),actual_negative_pickle_protocols=list(range(6)),
            actual_context_push_pop_and_exception_unwind=True,
            actual_independent_Torch_surface_reference_collected=False,
            additional_controls_are_receiver_operational_contracts=True,
            original43688_reference_population_replaced=False,
            tensor_factory_context_dispatch_qualified=False,accelerator_execution_qualified=False,
            private_backend_rename_qualified=False,full_torch_device_API_qualified=False,
            public_qualification="HOLD",retained_outputs=retained,all_inputs=inputs.recheck())
        common.dump(output / "operational-report.json",report)
        print(common.canonical(dict(status=report["status"],actual_contexts=2,
            actual_control_operations=len(operations),complete_partial_context_failures=6)),flush=True)
        return report
    except BaseException:
        common.dump(output / "operational-failure.json",dict(traceback=traceback.format_exc(),
            completed_operations=len(operations),public_qualification="HOLD"))
        raise


if __name__ == "__main__":
    main()
