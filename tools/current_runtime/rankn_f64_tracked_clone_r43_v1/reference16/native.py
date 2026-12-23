#!/usr/bin/env python3
"""Sixteen owning F64 clone chains against independently frozen actual Torch observations."""
import argparse
import gzip
import importlib
import hashlib
import os
import stat
import json
import math
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HELPER_PATH = HERE / "original_helper.py"
HELPER_RAW = HELPER_PATH.read_bytes()
if hashlib.sha256(HELPER_RAW).hexdigest() != "acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b":
    raise AssertionError("fixed original replay helper bytes")
BASE = types.ModuleType("heptatorch_r41_seed_original_helper")
BASE.__file__ = str(HELPER_PATH)
exec(compile(HELPER_RAW, str(HELPER_PATH), "exec"), BASE.__dict__)
need, pack, save, pin = BASE.require, BASE.pack, BASE.save, BASE.pin
snapshot, check_gradient = BASE.snapshot, BASE.check_gradient
REFERENCE_PATH = HERE / "torch-reference.json.gz"
REFERENCE_RAW = gzip.decompress(REFERENCE_PATH.read_bytes())
need(pin(REFERENCE_RAW) == {"bytes":1511327,"sha256":"d317c9497403374919022c664b63fb74d2de8fe81843cb52c74b50a0cc0c8dac"}, "full independent actual Torch16 owning F64 clone reference")
REFERENCE_ROWS = json.loads(REFERENCE_RAW)
need(len(REFERENCE_ROWS) == 16 and all(row["status"] == "PASS" for row in REFERENCE_ROWS),
     "all sixteen independent actual Torch observations passed")
REFERENCE = {row["id"]: row["observation"] for row in REFERENCE_ROWS}
OBSERVER_PATH = HERE / "observe.py"
OBSERVER_RAW = OBSERVER_PATH.read_bytes()
need(pin(OBSERVER_RAW) == {"bytes":4943,"sha256":"42e2446d4fa8891182a3192e388ec359afd2e5be7decee5c588b3087d9d3499c"}, "unchanged shared observation sequence")
OBSERVER = types.ModuleType("heptatorch_f64_clone16_observer")
OBSERVER.__file__ = str(OBSERVER_PATH)
exec(compile(OBSERVER_RAW, str(OBSERVER_PATH), "exec"), OBSERVER.__dict__)


def plan():
    cases = json.loads((HERE / "plan.json").read_text())
    need(len(cases) == 16 and {case["id"] for case in cases} == set(REFERENCE),
         "exact sixteen independent frozen Torch owning clone cases")
    return cases


def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status == status, label + ": exact native refusal status")
        return {"status": error.status, "type": type(error).__name__, "message": str(error)}
    raise AssertionError(label + ": operation unexpectedly succeeded")


class NativeBackend:
    def __init__(self, api, session):
        self.api, self.session, self.progress = api, session, []

    def call(self, label, operation, **arguments):
        event = {"ordinal":len(self.progress)+1, "operation":label, "arguments":arguments}
        self.progress.append(event)
        try:
            result = operation()
            event["status"] = "PASS"
            if hasattr(result, "_handle"):
                event["result_handle"] = result._handle
            return result
        except BaseException as error:
            event["status"] = "FAIL"
            event["error"] = error_record(error, True)
            raise

    def tensor(self, values, shape, tracked):
        return self.call("from_bytes", lambda:self.session.from_bytes(
            pack(values), shape, dtype=self.api.float64, requires_grad=tracked),
            shape=list(shape), requires_grad=tracked, physical_hex=pack(values).hex())

    def as_strided(self, tensor, shape, strides, offset):
        return self.call("as_strided", lambda:tensor.as_strided(shape,strides,offset),
                         handle=tensor._handle, shape=list(shape),
                         strides=list(strides), offset=offset)

    def clone(self, tensor):
        return self.call("clone", tensor.clone, handle=tensor._handle)

    def multiply(self, left, right):
        return self.call("multiply", lambda:left*right, left=left._handle, right=right._handle,
                         same_object=left is right)

    def multiply_nograd(self, left, right):
        def action():
            with self.api.no_grad():
                return left * right
        return self.call("multiply_nograd", action, left=left._handle, right=right._handle,
                         same_object=left is right)

    def release_parent(self, tensor):
        handle = tensor._handle
        def action():
            tensor.release()
            result = refusal(self.api, lambda:self.session.native.command(96,handle,4),
                             1, "released intermediate public handle")
            return {"operation":"release native intermediate public handle",
                    "original_public_handle":handle,"revocation":result}
        return self.call("release_parent", action, handle=handle)

    def retain_grad(self, tensor):
        return self.call("retain_grad", tensor.retain_grad, handle=tensor._handle)

    def no_grad_fill(self, tensor, value):
        def action():
            with self.api.no_grad():
                tensor.fill_(value)
        return self.call("no_grad_fill", action, handle=tensor._handle, value_hex=value.hex())

    def clear_grad(self, tensor):
        def action():
            tensor.grad = None
        return self.call("clear_grad", action, handle=tensor._handle)

    def grad(self, tensor):
        return self.call("grad", lambda:tensor.grad, handle=tensor._handle)

    def backward(self, tensor, seed, retain):
        return self.call("backward", lambda:tensor.backward(seed,retain_graph=retain),
                         handle=tensor._handle, seed=seed._handle, retain_graph=retain)

    def storage_key(self, tensor):
        return None if tensor is None else int(tensor.metadata().storage_id)

    def describe(self, tensor):
        if tensor is None:
            return None
        def inspect():
            meta = tensor.metadata()
            logical = tensor.to_bytes()
            row = self.session.native.command(96,self.session._handle(tensor),3)
            need(row.value == meta.storage_bytes and len(row.payload) == meta.storage_bytes,
                 "complete actual native Storage allocation bytes, public query 96/3")
            contiguous, expected_stride = True, 1
            for extent, stride in zip(reversed(meta.shape),reversed(meta.strides)):
                if extent != 1 and stride != expected_stride:
                    contiguous = False
                expected_stride *= extent
            return {"logical_hex":logical.hex(),"storage_hex":row.payload.hex(),
                    "shape":list(meta.shape),"strides":list(meta.strides),
                    "version":int(meta.version),"dtype":meta.dtype.name,
                    "device":str(tensor.device),"layout":"torch.strided",
                    "contiguous":contiguous,"requires_grad":bool(meta.requires_grad),
                    "is_leaf":bool(meta.is_leaf),
                    "grad_fn":None if tensor.grad_fn is None else tensor.grad_fn.name(),
                    "storage_offset_elements":int(meta.storage_offset_bytes//meta.dtype.itemsize),
                    "storage_offset_bytes":int(meta.storage_offset_bytes),
                    "storage_bytes":int(meta.storage_bytes)}
        result = self.call("describe",inspect,handle=tensor._handle)
        self.progress[-1]["observation"] = result
        return result

    def snapshot(self, tensor):
        if tensor is None:
            return None
        meta = tensor.metadata()
        return {**self.describe(tensor),"python_object_id":id(tensor),
                "handle":tensor._handle,"storage_key":int(meta.storage_id),
                "version_id":int(meta.version_id),"incarnation":int(meta.incarnation)}

def observe_case(api, session, case):
    backend = NativeBackend(api, session)
    try:
        observation, details = OBSERVER.observe_case(backend, case)
        backwards = [row for row in backend.progress if row["operation"] == "backward"]
        need(len(backwards) == 2
             and all((row["status"] == "FAIL") == observed["raised"]
                     for row, observed in zip(backwards, observation["backwards"])),
             "complete native owning-clone forward and two-round backward observation sequence")
        return observation, details
    finally:
        NATIVE_PROGRESS[:] = backend.progress

NATIVE_PROGRESS = []

def differences(expected, actual, path="$"):
    result = []
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(set(expected) | set(actual)):
            if key not in expected or key not in actual:
                result.append({"path":path+"."+key,"expected_present":key in expected,
                               "actual_present":key in actual,"expected":expected.get(key),"actual":actual.get(key)})
            else:
                result.extend(differences(expected[key],actual[key],path+"."+key))
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(expected)!=len(actual):
            result.append({"path":path+".length","expected":len(expected),"actual":len(actual)})
        for i,(left,right) in enumerate(zip(expected,actual)):
            result.extend(differences(left,right,path+"["+str(i)+"]"))
    elif type(expected) is not type(actual) or expected != actual:
        result.append({"path":path,"expected":expected,"actual":actual})
    return result


def error_record(error, trace=False):
    value = {"type": type(error).__name__, "message": str(error),
             "native_status": getattr(error, "status", None)}
    value["full_error"] = OBSERVER.full_error(error)
    chain, seen, current = [], set(), error
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        chain.append({"type":type(current).__module__+"."+type(current).__qualname__,
                      "message":str(current),"native_status":getattr(current,"status",None)})
        current = current.__cause__ if current.__cause__ is not None else current.__context__
    value["chain"] = chain
    if trace:
        value["traceback"] = traceback.format_exc()
    return value


FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def read_stable(path, watched):
    need(path.is_absolute(), "absolute input")
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "one regular input inode")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need({k:str(getattr(first,k)) for k in FIELDS} == {k:str(getattr(opened,k)) for k in FIELDS},
             "opened exact input inode")
        raw = stream.read()
        last = os.fstat(stream.fileno())
    physical = {k:str(getattr(last,k)) for k in FIELDS}
    need(physical == {k:str(getattr(first,k)) for k in FIELDS}
         and physical == {k:str(getattr(path.lstat(),k)) for k in FIELDS}, "input stable during complete read")
    item = {**pin(raw), "physical":physical}
    need(str(path) not in watched or watched[str(path)] == item, "all original input bytes and nine fields unchanged")
    watched[str(path)] = item
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 16")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with unoptimized python3 -I -S -B")
    binary, client, out = args.binary.resolve(strict=True), args.client.resolve(strict=True), args.output.absolute()
    binary_pin = pin(binary.read_bytes())
    need(binary_pin["sha256"] == args.expected_image_sha256, "explicit exact native image")
    client_pins = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    need(len(client_pins) == 14, "exact complete 14-module Mul5 public client")
    helper_pin = pin(HELPER_RAW)
    out.mkdir(parents=True, exist_ok=False)
    watched = {}
    resource_index = json.loads(read_stable(HERE / "CLONE16_NATIVE_INPUTS.json", watched))
    for name, expected in resource_index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts, "contained fixed observation resource")
        raw = read_stable(HERE / name, watched)
        need(pin(raw) == expected, "complete fixed observation resource: " + name)
    read_stable(binary, watched)
    for path in sorted((client / "heptatorch").glob("*.py")):read_stable(path, watched)
    save(out / "inputs-before.json", watched)
    save(out / "request.json", {"argv":sys.argv,"binary":str(binary),"client":str(client),
         "expected_image_sha256":args.expected_image_sha256,"observation_inputs":resource_index})
    cases = plan()
    if args.case:
        requested = set(args.case)
        need(requested <= {case["id"] for case in cases}, "known diagnostic case names")
        cases = [case for case in cases if case["id"] in requested]
    save(out / "plan.json", cases)
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    NativeSession, NativeError = api.NativeSession, api.NativeError
    results, attempted_sessions = [], 0
    for case in cases:
        directory = out / "cases" / case["id"]
        row = {"case": case, "status": "FAIL", "lifetime": {"status": "FAIL"}}
        session, original_wrap = None, None
        owned, cleanup_errors, revoked = [], [], set()
        try:
            attempted_sessions += 1
            session = api.TensorSession(binary, expected_sha256=args.expected_image_sha256,
                                        trace_directory=directory / "native", timeout=15)
            original_wrap = session._wrap

            def wrap(response, *, rankn=False):
                previous = session._tensors.get(response.value)
                result = original_wrap(response, rankn=rankn)
                if previous is None:
                    owned.append(result)
                return result

            session._wrap = wrap
            NATIVE_PROGRESS.clear()
            try:
                row["observation"], row["details"] = observe_case(api, session, case)
            finally:
                row["native_progress"] = list(NATIVE_PROGRESS)
            row["differences"] = differences(REFERENCE[case["id"]], row["observation"])
            need(row["observation"] == REFERENCE[case["id"]], "every field of the full actual Torch shared graph and gradient observation")
            need(session.audit(), "native audit after complete shared graph observation")
            row["status"] = "PASS"
        except BaseException as error:
            row["error"] = error_record(error, True)
        finally:
            def cleanup_step(label, operation):
                try:
                    operation()
                except BaseException as error:
                    cleanup_errors.append({"step": label, **error_record(error)})

            if session is not None:
                cleanup_step("audit_before_release",
                             lambda: need(session.audit(), "audit before explicit cleanup"))
                for tensor in reversed(owned):
                    if not tensor._released:
                        cleanup_step("release_" + str(tensor._handle), tensor.release)
                cleanup_step("audit_after_release",
                             lambda: need(session.audit(), "audit after explicit cleanup"))
                for handle in sorted({tensor._handle for tensor in owned}):
                    def verify_revocation(handle=handle):
                        refusal(api, lambda: session.native.command(96, handle, 4), 1, "owned handle revocation")
                        revoked.add(handle)
                    cleanup_step("revoke_" + str(handle), verify_revocation)
                if original_wrap is not None:
                    session._wrap = original_wrap
                cleanup_step("close", session.close)
            else:
                cleanup_errors.append({"step": "session_creation", "type": "MissingSession",
                                       "message": "No usable native session"})
            row["lifetime"] = {"status": "PASS" if not cleanup_errors else "FAIL",
                               "owned_wrappers": len(owned),
                               "all_public_handles_revoked": revoked == {tensor._handle for tensor in owned},
                               "errors": cleanup_errors}
            if cleanup_errors:
                row["status"] = "FAIL"
        try:
            row["transport"] = json.loads((directory / "native/transport.json").read_text())
            need(row["transport"]["clean_eof"] and row["transport"]["exit_code"] == 0,
                 "normal native process completion")
        except BaseException as error:
            row["transport_error"] = error_record(error)
            row["status"] = "FAIL"
        try:
            attempted_sessions += 1
            row["replayed_frames"] = BASE.replay(binary, args.expected_image_sha256, directory / "replay",
                                                 directory / "native", NativeSession, NativeError)
            row["wire_replay"] = True
        except BaseException as error:
            row["wire_replay"], row["status"] = False, "FAIL"
            row["replay_error"] = error_record(error)
        try:
            row["replay_transport"] = json.loads((directory / "replay/transport.json").read_text())
            need(row["replay_transport"]["clean_eof"] and row["replay_transport"]["exit_code"] == 0,
                 "replay native process clean EOF and normal exit")
        except BaseException as error:
            row["wire_replay"], row["status"] = False, "FAIL"
            row["replay_transport_error"] = error_record(error)
        save(directory / "result.json", row)
        results.append(row)
        print(json.dumps({"case": case["id"], "status": row["status"],
                          "lifetime": row["lifetime"]["status"], "wire_replay": row["wire_replay"]}), flush=True)
    need(pin(binary.read_bytes()) == binary_pin, "native image remains unchanged")
    need({path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
         == client_pins, "complete client remains unchanged")
    need(pin(HELPER_PATH.read_bytes()) == helper_pin, "original 16-case helper remains byte-identical")
    for path in list(watched):read_stable(Path(path), watched)
    save(out / "inputs-after.json", watched)
    passed = sum(row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.rankn-f64-clone16.native.r43.v1",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 16, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Complete frozen actual Torch observations for the same sixteen owning F64 clone chains",
        "reference": pin(REFERENCE_RAW),
        "scope": json.loads((HERE / "SCOPE.json").read_text()), "current_torch_execution": False,
        "comparison": "Every shared observation field compared exactly; no value, stride, flag or version normalization",
        "storage_bytes_observation": "Actual unmodified native 96/query3 Storage allocation payload",
        "contiguous_flag_observation": "Derived from full native shape and stride metadata; public client memory-format API has a separate rank<=4 guard",
        "all_inputs_unchanged": True, "inputs": pin((out / "inputs-after.json").read_bytes()),
        "lifetime_passed":sum(row["lifetime"]["status"] == "PASS" for row in results),
        "wire_replay_passed":sum(row["wire_replay"] is True for row in results),
        "semantic_differences":sum(len(row.get("differences",[])) for row in results),
        "strong_wrappers_held_until_explicit_release": True, "cleanup_attempts_continue_after_each_failure": True,
        "deterministic_replay_is_not_an_independent_numerical_oracle": True,
        "full_pytorch_rewrite_complete": False,
        "results": [{"id": row["case"]["id"], "status": row["status"], "lifetime": row["lifetime"],
                     "wire_replay": row["wire_replay"], "error": row.get("error")} for row in results]}
    save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    if passed != len(results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
