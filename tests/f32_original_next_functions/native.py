#!/usr/bin/env python3
"""Execute the whole original method on actual native Tensor and Node objects."""
import argparse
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

class NativeAssertions(unittest.TestCase):
    """Only integer comparisons are deferred to the fixed original TestCase."""
    def assertEqual(self, x, y, msg=None, *, atol=None, rtol=None, equal_nan=True,
                    exact_dtype=True, exact_device=False, exact_layout=False,
                    exact_stride=False, exact_is_coalesced=False):
        require(type(x) is int and type(y) is int, "original direct integer assertions only")
        require({"msg": msg, "atol": atol, "rtol": rtol, "equal_nan": equal_nan,
                 "exact_dtype": exact_dtype, "exact_device": exact_device,
                 "exact_layout": exact_layout, "exact_stride": exact_stride,
                 "exact_is_coalesced": exact_is_coalesced} == ASSERT_DEFAULTS,
                "original comparer defaults unchanged")
        # The profile recorder captures these complete values. No PASS is assigned here.

def snapshot(value):
    require(type(value) is L.Tensor and value.dtype is L.float32 and value.device == "cpu",
            "actual source-bound CPU F32 Tensor object")
    return {"raw": value.to_bytes().hex(), "shape": list(value.shape),
            "stride": list(value.stride()), "storage_offset": value.storage_offset(),
            "dtype": str(value.dtype), "device": value.device,
            "requires_grad": bool(value.requires_grad), "is_leaf": bool(value.is_leaf)}

def actual_backend_contract(module, clients):
    path = clients / "heptatorch/_tensor.py"
    require(Path(module.__file__).resolve() == path, "the source-bound native Tensor module")
    require(module.Tensor is L.Tensor and module.AccumulateGrad.__module__ == module.__name__
            and issubclass(module.AccumulateGrad, module._NativeGradNode),
            "actual native accumulator type, without a synthetic class")
    properties = {"grad_fn": module.Tensor.grad_fn, "next_functions": module._NativeGradNode.next_functions}
    for name, value in properties.items():
        require(isinstance(value, property) and callable(value.fget)
                and Path(value.fget.__code__.co_filename).resolve() == path,
                "actual source-bound native graph accessor: " + name)
    require(Path(L.Tensor.__add__.__code__.co_filename).resolve() == path,
            "actual source-bound native Add operation")
    return {"whole_tensor_module": pin(path.read_bytes()), "Tensor": module.Tensor.__name__,
            "AccumulateGrad": module.AccumulateGrad.__name__,
            "accumulator_class_aliases_actual_backend_type": True,
            "Tensor_Add_and_graph_accessors_replaced": False,
            "Python_graph_or_Node_constructed_by_entry": False}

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
    require(capture["status"] == "OBSERVED_ORIGINAL_NEXT_FUNCTIONS_REFERENCE"
            and capture["original"]["status"] == "PASS_ORIGINAL_TORCH_METHOD",
            "complete strict original reference capture")
    observed = capture["original"]
    check_samples(observed["samples"])
    check_trace(observed["events"], capture["selection"]["assertion_lines"])
    require(Path.cwd().resolve() == ROOT and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "exact native -B/cwd")
    a.native, a.expected = q["native"]["path"], q["native"]["sha256"]
    out = a.output.resolve()
    require(not out.exists(), "fresh native output")
    out.mkdir(parents=True)
    report = {"schema": "heptatorch.fixed-next-functions.native.v1", "status": "RUNNING",
              "capture_report": binding["capture_report"], "source": q["source"],
              "cold": q["cold"], "native": q["native"], "Torch_executed": False,
              "general_graph_structure_only": True, "mean_graph_qualified": False,
              "lifetime_or_saved_metadata_qualified": False,
              "integer_assertions_deferred_to_original_strict_comparer": True}
    D = out / "method"
    D.mkdir()
    ledger, events, samples, add_calls = [], [], [], []
    s = collector = None
    try:
        clients = Path(q["client_root"]).resolve()
        sys.path.insert(0, str(clients))
        import heptatorch
        L = heptatorch
        require(Path(L.__file__).resolve() == clients / "heptatorch/__init__.py", "actual bound public client")
        native_tensor = importlib.import_module("heptatorch._tensor")
        report["backend_contract"] = actual_backend_contract(native_tensor, clients)
        identities = identity_assertion_contract(NativeAssertions)
        require(identities == observed["identity_assertions"], "same original identity assertion implementations")
        p = SUITE / "owner/owner_observer.py"
        OWNER = types.ModuleType("fixed_original_next_functions_owner")
        OWNER.__file__ = str(p)
        exec(compile(p.read_bytes(), str(p), "exec"), OWNER.__dict__)
        s = L.TensorSession(a.native, expected_sha256=a.expected, trace_directory=D / "native", timeout=10)
        wrap = s._wrap
        def traced(response, *, rankn=False):
            value = wrap(response, rankn=rankn)
            ledger.append(value)
            return value
        s._wrap = traced
        collector = OWNER.Collector(s.native, D / "native" / "owners")
        path = SUITE / "original/test_autograd.py"
        def randn(*args, **kwargs):
            caller = inspect.currentframe().f_back
            index = len(samples)
            require(direct_original_location(caller, path) and index < 2,
                    "only the two original factory calls")
            original = observed["samples"][index]
            require(caller.f_lineno == original["line"] and pack(args) == original["args"]
                    and pack(kwargs) == original["kwargs"], "original factory arguments and order")
            row = original["tensor"]
            value = s.from_bytes(bytes.fromhex(row["raw"]), row["shape"], dtype=L.float32, requires_grad=True)
            if index == 0:
                collector.bind_root(value._handle)
            require(snapshot(value) == row, "complete actual native input, layout and flags equal the reference draw")
            # This records reference RNG custody, not a claim that native RNG was executed.
            samples.append(original)
            collector.capture("original-input-%d" % index)
            return value
        backend = types.SimpleNamespace(randn=randn, _C=types.SimpleNamespace(
            _functions=types.SimpleNamespace(AccumulateGrad=native_tensor.AccumulateGrad)))
        method, selection = native_method(path.read_bytes(), path, backend)
        require(selection == capture["selection"], "entire original method and selection are unchanged")
        case = NativeAssertions()
        codes = {getattr(unittest.TestCase, name).__code__: name for name in IDENTITY_ASSERTIONS}
        codes[NativeAssertions.assertEqual.__code__] = "assertEqual"
        add_code = L.Tensor.__add__.__code__
        def profile(frame, event, arg):
            if event != "call" or not direct_original_location(frame.f_back, path):
                return
            if frame.f_code in codes:
                require(frame.f_locals["self"] is case, "actual native assertion receiver")
                row = assertion_projection(codes[frame.f_code], frame.f_locals)
                row["line"] = frame.f_back.f_lineno
                events.append(row)
            elif frame.f_code is add_code:
                require(type(frame.f_locals["self"]) is L.Tensor, "actual native Add left operand")
                other = frame.f_locals["other"]
                require(type(other) is L.Tensor or (type(other) is int and other == 5),
                        "original Tensor or scalar Add operand")
                add_calls.append({"line": frame.f_back.f_lineno,
                                  "right": "actual native Tensor" if type(other) is L.Tensor else 5})
        require(sys.getprofile() is None, "no prior profile hook")
        sys.setprofile(profile)
        try:
            method(case)
        finally:
            sys.setprofile(None)
        check_samples(samples)
        check_trace(events, selection["assertion_lines"])
        require([row["line"] for row in add_calls] == selection["add_lines"]
                and [row["right"] for row in add_calls] == ["actual native Tensor", 5],
                "both unchanged original additions executed actual native Tensor.__add__")
        require(identities == identity_assertion_contract(NativeAssertions),
                "original identity assertion functions remain unchanged")
        collector.capture("original-method-complete")
        report.update(status="OBSERVED_NATIVE_NEXT_FUNCTIONS_METHOD", selection=selection,
                      native_add_calls=add_calls)
        report["original"] = {"status": "OBSERVED_WITH_FOUR_INTEGER_ASSERTIONS_DEFERRED",
                              "method": METHOD, "samples": samples, "events": events,
                              "identity_assertions": identities}
        report["transport"] = {"random_values": "both actual original Torch draws imported byte-for-byte",
                               "native_random_generator_qualified": False,
                               "reference_rng_state_records_replayed": True,
                               "actual_Tensor_and_Node_objects_used": True,
                               "extra_Node_or_frame_strong_reference_kept": False,
                               "Tensor_cleanup_ledger_only": True,
                               "lifecycle_qualification": False,
                               "five_identity_assertions_executed_without_replacement": True}
    except BaseException as error:
        sys.setprofile(None)
        report.update(status="NATIVE_METHOD_FAILED", error=error_record(error), partial_events=events,
                      partial_samples=samples, partial_add_calls=add_calls)
    finally:
        if s is not None:
            try:
                for value in reversed(ledger):
                    if not value._released:
                        value.release()
                report["audit"] = s.audit()
                require(collector is not None, "actual Owner collector")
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
    foreign = [name for name in sys.modules if name == "torch" or name.startswith("torch.")
               or name == "numpy" or name.startswith("numpy.")]
    require(not foreign, "native execution and full replay import no numerical oracle")
    report["native_imported_oracle_modules"] = foreign
    check_inputs(q, ROOT, SUITE)
    put(out / "report.json", report)
    print(json.dumps({"status": report["status"], "observed_original_assertions": len(events),
                      "native_Add_calls": len(add_calls), "error": report.get("error")},
                     sort_keys=True), flush=True)
    return 0 if report["status"] == "OBSERVED_NATIVE_NEXT_FUNCTIONS_METHOD" else 1

if __name__ == "__main__":
    raise SystemExit(main())
