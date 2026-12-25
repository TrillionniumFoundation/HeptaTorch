#!/usr/bin/env python3
"""Run the original GC method using actual native views, backward and Tensor finalizers."""
import argparse
import gc
import importlib
import inspect
import json
from pathlib import Path
import struct
import sys
import types
import unittest
from common import *
from selection import native_method, direct_original_location
SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
L = OWNER = a = None

def replay(D):
 src=D/"native";dst=D/"replay";raw=(src/"requests.frames.bin").read_bytes();at=0;count=0
 with OWNER.replay_type(L.NativeSession)(a.native,expected_sha256=a.expected,trace_directory=dst,timeout=10)as s:
  while at<len(raw):
   magic,n=struct.unpack_from("<8sQ",raw,at);assert magic==b"HTOWNR01"and at+16+n<=len(raw);body=raw[at+16:at+16+n];at+=16+n
   try:s.exchange(body)
   except L.NativeError:pass
   count+=1
 for name in("requests.frames.bin","responses.frames.bin"):assert(src/name).read_bytes()==(dst/name).read_bytes()
 r=json.loads((dst/"full-owner-replay.json").read_bytes());assert r["status"]=="PASS"
 return dict(frames=count,owner_reads=r["reads"],all_wire_bytes_equal=True)

def snapshot(value):
    require(type(value) is L.Tensor and value.dtype is L.float32 and value.device == "cpu",
            "actual source-bound ordinary CPU F32 Tensor")
    return {"raw":value.to_bytes().hex(), "shape":list(value.shape), "stride":list(value.stride()),
            "storage_offset":value.storage_offset(), "dtype":str(value.dtype),
            "device":value.device, "requires_grad":bool(value.requires_grad), "is_leaf":bool(value.is_leaf)}

def actual_backend_contract(module, clients):
    path = clients / "heptatorch/_tensor.py"
    require(Path(module.__file__).resolve() == path and module.Tensor is L.Tensor,
            "complete source-bound native Tensor module")
    functions = {
        "Tensor.view":module.Tensor.view,
        "Tensor.backward":module.Tensor.backward,
        "TensorSession._wrap":module.TensorSession._wrap,
        "TensorSession._attach_native_tensor_finalizer":module.TensorSession._attach_native_tensor_finalizer,
        "_release_native_graph_lease":module._release_native_graph_lease,
        "_OwnedGraphNativeSession._observed":module._OwnedGraphNativeSession._observed,
    }
    for name, function in functions.items():
        require(callable(function) and Path(function.__code__.co_filename).resolve() == path,
                "actual source-bound lifetime/view/backward function: "+name)
    return {"whole_tensor_module":pin(path.read_bytes()),
            "actual_native_views_backward_and_finalizers":True,
            "entry_replaces_Tensor_or_graph_methods":False,
            "entry_retains_intermediate_Tensor_or_Node_objects":False}

def main():
    global L, OWNER, a
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binding", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    binding = json.loads(a.binding.read_bytes())
    q = binding["request"]
    fixed, files, S, K = check_inputs(q, ROOT, SUITE)
    capture = json.loads(read_pin(binding["capture_report"]))
    require(capture["status"] == "OBSERVED_ORIGINAL_VARIABLE_TRAVERSE_REFERENCE"
            and capture["original"]["status"] == "PASS_ORIGINAL_TORCH_METHOD",
            "strict complete original reference execution")
    observed = capture["original"]
    check_samples(observed["samples"])
    check_trace(observed["events"], capture["selection"])
    require(Path.cwd().resolve() == ROOT and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "native original -B/cwd")
    a.native, a.expected = q["native"]["path"], q["native"]["sha256"]
    out = a.output.resolve()
    require(not out.exists(), "fresh native output")
    out.mkdir(parents=True)
    report = {"schema":"heptatorch.fixed-variable-traverse.native.v1", "status":"RUNNING",
              "capture_report":binding["capture_report"], "source":q["source"], "cold":q["cold"],
              "native":q["native"], "Torch_executed":False,
              "generic_variable_traversal_GC_only":True, "mean_graph_qualified":False,
              "all_Node_lifetime_contracts_qualified":False}
    D = out / "method"
    D.mkdir()
    events, samples = [], []
    s = collector = None
    try:
        clients = Path(q["client_root"]).resolve()
        sys.path.insert(0, str(clients))
        import heptatorch
        L = heptatorch
        require(Path(L.__file__).resolve() == clients / "heptatorch/__init__.py", "actual bound public client")
        native_tensor = importlib.import_module("heptatorch._tensor")
        report["backend_contract"] = actual_backend_contract(native_tensor, clients)
        p = SUITE / "owner/owner_observer.py"
        OWNER = types.ModuleType("fixed_original_variable_traverse_owner")
        OWNER.__file__ = str(p)
        exec(compile(p.read_bytes(), str(p), "exec"), OWNER.__dict__)
        s = L.TensorSession(a.native, expected_sha256=a.expected, trace_directory=D/"native", timeout=10)
        collector = OWNER.Collector(s.native, D/"native"/"owners")
        path = SUITE / "original/test_autograd.py"
        original_collect = gc.collect
        def randn(*args, **kwargs):
            caller = inspect.currentframe().f_back
            index = len(samples)
            require(direct_original_location(caller,path) and index < 2,
                    "only the original nested/outer random calls")
            original = observed["samples"][index]
            require(caller.f_lineno == original["line"] and pack(args) == original["args"]
                    and pack(kwargs) == original["kwargs"], "whole original factory arguments and order")
            row = original["tensor"]
            value = s.from_bytes(bytes.fromhex(row["raw"]), row["shape"], dtype=L.float32,
                                 requires_grad=row["requires_grad"])
            require(value._graph_variable_finalizer is not None and value._graph_variable_finalizer.alive,
                    "actual source-bound Tensor finalizer exists")
            if index == 0:
                collector.bind_root(value._handle)
            require(snapshot(value) == row, "byte-exact actual original input or gradient seed")
            samples.append(original)
            collector.capture("original-input-%d" % index)
            return value
        backend = types.SimpleNamespace(randn=randn)
        method, selection = native_method(path.read_bytes(), path, backend)
        require(selection == capture["selection"], "whole original nested-cycle method is unchanged")
        case = unittest.TestCase()
        codes = {L.Tensor.view.__code__:"view", L.Tensor.backward.__code__:"backward"}
        def profile(frame,event,arg):
            if event == "c_call" and arg is original_collect and direct_original_location(frame,path):
                events.append({"operation":"gc.collect", "line":frame.f_lineno})
            elif event == "call" and frame.f_code in codes and direct_original_location(frame.f_back,path):
                require(type(frame.f_locals["self"]) is L.Tensor, "actual native Tensor operation")
                events.append({"operation":codes[frame.f_code], "line":frame.f_back.f_lineno})
        require(sys.getprofile() is None, "no previous profiling hook")
        sys.setprofile(profile)
        try:
            method(case)
        finally:
            sys.setprofile(None)
        require(gc.collect is original_collect, "original GC function unchanged")
        check_samples(samples)
        check_trace(events, selection)
        collector.capture("original-method-complete")
        report.update(status="OBSERVED_NATIVE_VARIABLE_TRAVERSE_METHOD", selection=selection)
        report["original"] = {"status":"OBSERVED_COMPLETE_NATIVE_METHOD", "method":METHOD,
                              "samples":samples, "events":events, "original_method_assertions":0}
        report["transport"] = {"random_values":"both original Torch draws imported byte-for-byte",
                               "native_random_generator_qualified":False,
                               "actual_native_Tensor_views_backward_and_finalizers":True,
                               "extra_Tensor_Node_or_frame_strong_reference_kept":False,
                               "strong_Tensor_cleanup_ledger":False,
                               "manual_release_or_extra_GC_to_make_test_pass":False,
                               "original_nested_cycle_and_GC_call_unchanged":True}
    except BaseException as error:
        sys.setprofile(None)
        report.update(status="NATIVE_METHOD_FAILED", error=error_record(error),
                      partial_events=events, partial_samples=samples)
    finally:
        if s is not None:
            try:
                # The method's own references and actual Tensor finalizers determine
                # release. Owner verification observes that result without repairing it.
                report["audit"] = s.audit()
                require(collector is not None, "actual original Owner collector")
                report["owner"] = collector.finish_after_release()
            except BaseException as error:
                report.update(status="NATIVE_METHOD_FAILED", cleanup_error=error_record(error))
            finally:
                try:
                    s.close()
                except BaseException as error:
                    report.update(status="NATIVE_METHOD_FAILED", close_error=error_record(error))
            try:
                report["replay"] = replay(D)
            except BaseException as error:
                report.update(status="NATIVE_METHOD_FAILED", replay_error=error_record(error))
    foreign = [n for n in sys.modules if n == "torch" or n.startswith("torch.")
               or n == "numpy" or n.startswith("numpy.")]
    require(not foreign, "native execution and complete replay import no numerical oracle")
    report["native_imported_oracle_modules"] = foreign
    check_inputs(q, ROOT, SUITE)
    put(out/"report.json", report)
    print(json.dumps({"status":report["status"], "observed_original_operations":len(events),
                      "original_method_assertions":0, "error":report.get("error")}, sort_keys=True),flush=True)
    return 0 if report["status"] == "OBSERVED_NATIVE_VARIABLE_TRAVERSE_METHOD" else 1

if __name__ == "__main__":
    raise SystemExit(main())
