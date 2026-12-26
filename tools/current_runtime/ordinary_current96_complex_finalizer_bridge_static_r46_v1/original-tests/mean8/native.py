#!/usr/bin/env python3
"""Public-client observations of exactly the captured upstream F32 mean calls."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

from common import (METHODS, EXPECTED_CALLS, check_inputs, enc, error_record, pack, pin,
                    put, read_pin, require, unpack, verify_call)
SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
N = True
L = OWNER = a = None

def err(e):return dict(type=type(e).__name__,message=str(e))

def tensor(spec,s):
 dtype=getattr(L,spec.get("dtype","float32"));raw=bytes.fromhex(spec["raw"]);shape=spec["base_shape"]
 if N:t=s.from_bytes(raw,shape,dtype=dtype,requires_grad=False)
 elif raw:t=L.frombuffer(bytearray(raw),dtype=dtype).clone().reshape(shape)
 else:t=L.empty(shape,dtype=dtype)
 if spec.get("layout")=="transpose":t=t.transpose(*spec["dims"])
 elif spec.get("layout")=="gapped":t=t.as_strided(spec["shape"],spec["stride"],spec["offset"])
 return t.requires_grad_(spec.get("requires_grad",False))

def snap(t,graph=False):
 if t is None:return None
 b=t.to_bytes()if N else bytes(t.detach().contiguous().reshape(-1).view(L.uint8).tolist())
 r=dict(raw=b.hex(),shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),dtype=str(t.dtype),requires_grad=bool(t.requires_grad),is_leaf=bool(t.is_leaf),version=t._version)
 if graph:
  try:
   g=t.grad_fn;h=t.grad_fn;r["grad_fn"]=dict(name=None if g is None else type(g).__name__,same_object=g is h)
  except Exception as e:r["grad_fn_error"]=err(e)
 return r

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

def original_input_projection(t):
    full = snap(t)
    return {key: full[key] for key in ("raw", "shape", "dtype", "requires_grad")}, full

def main():
    global L, OWNER, a
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binding", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    binding = json.loads(a.binding.read_bytes())
    q = binding["request"]
    fixed, files, source, cold = check_inputs(q, ROOT, SUITE)
    capture = json.loads(read_pin(binding["capture_report"]))
    require(capture["status"] == "OBSERVED_ORIGINAL_MEAN_REFERENCE"
            and capture["total_calls"] == 8 and capture["passed_methods"] == 2,
            "complete original upstream-generated inputs")
    require(Path.cwd().resolve() == ROOT and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "native observation starts with exact -B and cwd")
    a.native = q["native"]["path"]
    a.expected = q["native"]["sha256"]
    out = a.output.resolve()
    require(not out.exists(), "fresh native observation result")
    out.mkdir(parents=True)
    sys.path.insert(0, q["client_root"])
    import heptatorch
    L = heptatorch
    require(Path(L.__file__).resolve() == Path(q["client_root"]).resolve() / "heptatorch/__init__.py",
            "exact bound public client")
    owner_path = SUITE / "owner/owner_observer.py"
    owner_raw = owner_path.read_bytes()
    OWNER = types.ModuleType("fixed_mean_original_owner")
    OWNER.__file__ = str(owner_path)
    exec(compile(owner_raw, str(owner_path), "exec"), OWNER.__dict__)
    report = {"schema": "heptatorch.fixed-mean-original-methods.native.v1", "status": "RUNNING",
              "capture_report": binding["capture_report"], "native": q["native"], "source": q["source"],
              "cold": q["cold"], "methods": [], "Torch_executed": False, "compiler_executed": False}
    for method in METHODS:
        observed = next(x for x in capture["methods"] if x["method"] == method)
        require(observed["status"] == "PASS" and len(observed["calls"]) == len(EXPECTED_CALLS[method]),
                "complete observed original method")
        D = out / method
        D.mkdir()
        group = {"method": method, "status": "RUNNING", "calls": []}
        s = collector = root = None
        ledger = []
        try:
            s = L.TensorSession(a.native, expected_sha256=a.expected,
                                trace_directory=D / "native", timeout=10)
            wrap = s._wrap
            def traced_wrap(response, *, rankn=False):
                value = wrap(response, rankn=rankn)
                ledger.append(value)
                return value
            s._wrap = traced_wrap
            first = observed["calls"][0]["input"]
            require(first["dtype"] == "torch.float32" and first["requires_grad"] is False
                    and len(first["shape"]) <= 4, "original no-grad low-rank F32 input")
            root = tensor({"raw": first["raw"], "base_shape": first["shape"],
                           "dtype": "float32", "requires_grad": False}, s)
            collector = OWNER.Collector(s.native, D / "native" / "owners")
            collector.bind_root(root._handle)
            for index, original in enumerate(observed["calls"]):
                args = unpack(original["args"])
                kwargs = unpack(original["kwargs"])
                verify_call(method, index, args, kwargs)
                require(original["input"] == first, "one original input reused throughout this method")
                before, before_full = original_input_projection(root)
                require(before == first, "native root contains the exact original random input bytes")
                collector.capture("before-mean-%d" % index)
                row = {"method": method, "index": index, "input": before,
                       "input_full": before_full, "args": original["args"], "kwargs": original["kwargs"]}
                result = None
                try:
                    result = L.mean(root, *args, **kwargs)
                    value, full = original_input_projection(result)
                    require(value["dtype"] == "torch.float32" and value["requires_grad"] is False,
                            "actual native mean result is F32 without gradients")
                    row.update(status="RETURNED", result=value, result_full=full)
                except Exception as error:
                    row.update(status="RAISED", error=error_record(error))
                collector.capture("after-mean-%d" % index)
                after, after_full = original_input_projection(root)
                require(after == before and after_full == before_full,
                        "all observed input metadata and values unchanged by mean")
                row["input_after_full"] = after_full
                if result is not None and not result._released:
                    result.release()
                group["calls"].append(row)
                put(D / ("call-%d.json" % index), row)
            group["status"] = "CAPTURED"
        except BaseException as error:
            group.update(status="CAPTURE_FAILED", error=error_record(error))
        finally:
            if s is not None:
                try:
                    for value in reversed(ledger):
                        if not value._released:
                            value.release()
                    group["audit"] = s.audit()
                    require(collector is not None, "original Owner root was actually bound")
                    group["owner"] = collector.finish_after_release()
                except BaseException as error:
                    group.update(status="CAPTURE_FAILED", cleanup_error=error_record(error))
                finally:
                    try:
                        s.close()
                    except BaseException as error:
                        group.update(status="CAPTURE_FAILED", close_error=error_record(error))
                try:
                    group["replay"] = replay(D)
                except BaseException as error:
                    group.update(status="CAPTURE_FAILED", replay_error=error_record(error))
        report["methods"].append(group)
        put(D / "RESULT.json", group)
    foreign = [n for n in sys.modules if n == "torch" or n.startswith("torch.")
               or n == "numpy" or n.startswith("numpy.")]
    require(not foreign, "native observation/replay imports no numerical oracle")
    report["native_imported_oracle_modules"] = foreign
    report["captured_methods"] = sum(g["status"] == "CAPTURED" for g in report["methods"])
    report["total_calls"] = sum(len(g["calls"]) for g in report["methods"])
    report["operation_errors"] = sum(c["status"] == "RAISED" for g in report["methods"] for c in g["calls"])
    report["status"] = ("OBSERVED_NATIVE_MEAN_CALLS"
                        if report["captured_methods"] == 2 and report["total_calls"] == 8 else "CAPTURE_FAILED")
    check_inputs(q, ROOT, SUITE)
    put(out / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "captured_methods", "total_calls", "operation_errors")},
                     sort_keys=True), flush=True)
    return 0 if report["status"] == "OBSERVED_NATIVE_MEAN_CALLS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
