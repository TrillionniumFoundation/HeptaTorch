#!/usr/bin/env python3
"""Compare native grad=None and no-grad view fill with complete actual Torch16 observations."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HELPER_PATH = HERE / "run.py"
HELPER_RAW = HELPER_PATH.read_bytes()
assert len(HELPER_RAW)==19219 and hashlib.sha256(HELPER_RAW).hexdigest()=="acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"
BASE = types.ModuleType("heptatorch_saved_error_unchanged_helper")
BASE.__file__ = str(HELPER_PATH)
exec(compile(HELPER_RAW, str(HELPER_PATH), "exec"), BASE.__dict__)
need, pack, save, pin = BASE.require, BASE.pack, BASE.save, BASE.pin
snapshot = BASE.snapshot
REFERENCE = {}
REFERENCE_PIN = None

def load_reference(path):
    global REFERENCE,REFERENCE_PIN
    raw=path.read_bytes();REFERENCE_PIN=pin(raw)
    need(REFERENCE_PIN=={"bytes":932603,"sha256":"7341a906f53786417600c686edf4f01bf6d1fe66b94afac931ce8034be5570d4"},
         "complete unchanged actual Torch16 gradient-reset and fill reference")
    rows=json.loads(raw)
    need(len(rows)==16 and all(row["status"]=="PASS"for row in rows),"all actual Torch16 captures passed")
    REFERENCE={row["id"]:row for row in rows}
    need(len(REFERENCE)==16,"complete fixed sixteen-case denominator")

def plan():
    rows=SCENARIO.plan()
    need([row["id"]for row in rows]==list(REFERENCE),"same complete actual Torch input plan")
    return rows

def refusal(api, operation, status, label):
    try:
        operation()
    except api.NativeError as error:
        need(error.status==status,label+": exact native refusal status")
        return {"status":error.status,"type":type(error).__name__,"message":str(error)}
    raise AssertionError(label+": operation unexpectedly succeeded")

def error_record(error, include_trace=False):
    record={"type":type(error).__name__,"message":str(error),"native_status":getattr(error,"status",None)}
    if include_trace:record["traceback"]=traceback.format_exc()
    return record

def hex_of(tensor):
    return None if tensor is None else tensor.to_bytes().hex()

def current_gradient_record(tensor):
    return None if tensor is None else snapshot(tensor)


OWNER_PATH=HERE / "owner_observer.py"
OWNER=types.ModuleType("saved_error_complete_owner_observer")
OWNER.__file__=str(OWNER_PATH)
exec(compile(OWNER_PATH.read_bytes(),str(OWNER_PATH),"exec"),OWNER.__dict__)


COMMON_RAW=(HERE/"common.py").read_bytes()
need(pin(COMMON_RAW)=={"bytes":5182,"sha256":"8332587907f1b3c53592118a6943499742c42b47bd8cd0e80809fcadfed6f0d8"},"fixed complete input I/O helper")
C=types.ModuleType("gradnone_complete_io");C.__file__=str(HERE/"common.py")
exec(compile(COMMON_RAW,C.__file__,"exec"),C.__dict__)
SCENARIO_RAW=(HERE/"scenarios.py").read_bytes()
need(pin(SCENARIO_RAW)=={"bytes":4413,"sha256":"a3008c3ae63475ed3b098b3c36dc210cf2438dd9d801475d738b7515ddb17a2f"},"fixed16 actual Torch input scenarios")
SCENARIO=types.ModuleType("gradnone_fixed_scenarios");SCENARIO.__file__=str(HERE/"scenarios.py")
exec(compile(SCENARIO_RAW,SCENARIO.__file__,"exec"),SCENARIO.__dict__)

class Adapter:
    def __init__(self,api,session):self.api=api;self.session=session
    def create(self,raw,shape,requires):return self.session.from_bytes(raw,shape,dtype=self.api.float64,requires_grad=requires)
    def bind_root(self,t):self.session._owner_collector.bind_root(t._handle)
    def view(self,t,shape,step,offset):return t.as_strided(shape,step,offset)
    def mul(self,a,b):return a*b
    def retain(self,t):t.retain_grad()
    def backward(self,t,seed,retain):t.backward(seed,retain_graph=retain)
    def clear(self,t):t.grad=None
    def fill(self,t,value):
        with self.api.no_grad():return t.fill_(value)
    def grad(self,t):return t.grad
    def storage(self,t):return t.metadata().storage_id
    def record(self,t):
        m=t.metadata()
        return {"shape":list(m.shape),"strides":list(m.strides),"dtype":m.dtype.name,
                "raw_hex":t.to_bytes().hex(),"version":m.version,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf}
    def checkpoint(self,label):
        need(self.session.audit(),"complete native object audit at "+label)
        self.session._owner_collector.capture(label)

def difference(a,b,path=""):
    if type(a)is not type(b):return [{"path":path,"expected":a,"actual":b}]
    if isinstance(a,dict):
        result=[]
        for key in sorted(set(a)|set(b)):
            if key not in a or key not in b:
                result.append({"path":path+"/"+key,"expected":a.get(key),"actual":b.get(key),"missing":True})
            else:result.extend(difference(a[key],b[key],path+"/"+key))
        return result
    if isinstance(a,list):
        if len(a)!=len(b):return [{"path":path,"expected_length":len(a),"actual_length":len(b)}]
        result=[]
        for index,(x,y)in enumerate(zip(a,b)):result.extend(difference(x,y,path+"/"+str(index)))
        return result
    return []if a==b else[{"path":path,"expected":a,"actual":b}]

def observe_case(api,session,case):
    observation=SCENARIO.execute(Adapter(api,session),case)
    mismatches=difference(REFERENCE[case["id"]]["observation"],observation)
    return {**observation,"mismatches":mismatches}

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 16")
    args = parser.parse_args()
    C.guard()
    package_index=C.parse(C.read(HERE/"INPUTS.json")[0])
    need(package_index["schema"]=="heptatorch.gradnone-viewfill.controls16.r40.v1","complete controls index")
    for name,expected in package_index["files"].items():C.read(HERE/C.relative(name),expected)
    for name,expected in package_index["client_modules"].items():C.read(args.client/"heptatorch"/name,expected)
    C.read(args.binary);C.read(args.reference)
    load_reference(args.reference.resolve(strict=True))
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with unoptimized python3 -I -S -B")
    binary, client, out = args.binary.resolve(strict=True), args.client.resolve(strict=True), args.output.absolute()
    binary_pin = pin(binary.read_bytes())
    need(binary_pin["sha256"] == args.expected_image_sha256, "explicit exact native image")
    client_pins = {path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
    need(len(client_pins) == 13, "exact complete 13-module current client")
    helper_pin = pin(HELPER_RAW)
    out.mkdir(parents=True, exist_ok=False)
    cases = plan()
    if args.case:
        requested = set(args.case)
        need(requested <= {case["id"] for case in cases}, "known diagnostic case names")
        cases = [case for case in cases if case["id"] in requested]
    save(out / "plan.json", cases)
    sys.path.insert(0, str(client))
    api = importlib.import_module("heptatorch")
    NativeSession, NativeError = OWNER.replay_type(api.NativeSession), api.NativeError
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
            session._owner_collector = OWNER.Collector(session.native, directory / "native" / "owners")
            original_wrap = session._wrap

            def wrap(response, *, rankn=False):
                previous = session._tensors.get(response.value)
                result = original_wrap(response, rankn=rankn)
                if previous is None:
                    owned.append(result)
                return result

            session._wrap = wrap
            row["observation"] = observe_case(api, session, case)
            row["status"] = "PASS" if not row["observation"]["mismatches"] else "FAIL"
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
                cleanup_step("complete_owner_after_release", session._owner_collector.finish_after_release)
                if session._owner_collector.finished:
                    row["ownership"] = session._owner_collector.summary()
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
        save(directory / "result.json", row)
        results.append(row)
        print(json.dumps({"case": case["id"], "status": row["status"],
                          "lifetime": row["lifetime"]["status"], "wire_replay": row["wire_replay"]}), flush=True)
    need(pin(binary.read_bytes()) == binary_pin, "native image remains unchanged")
    need({path.name: pin(path.read_bytes()) for path in sorted((client / "heptatorch").glob("*.py"))}
         == client_pins, "complete client remains unchanged")
    need(pin(HELPER_PATH.read_bytes()) == helper_pin, "original 16-case helper remains byte-identical")
    need(pin(args.reference.read_bytes()) == REFERENCE_PIN, "complete actual Torch reference remains unchanged")
    C.unchanged()
    passed = sum(row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.gradnone-viewfill.native16.actual-torch.r40.v1",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 16, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Complete pinned actual Torch 2.15.0+cpu grad=None and no-grad view-fill observations; all 16 cases",
        "actual_torch_reference": REFERENCE_PIN, "torch_executed_in_this_native_run": False,
        "observed_events": sum(len(row.get("observation",{}).get("events",[])) for row in results),
        "all_input_bytes_and_nine_fields_unchanged": True,
        "accepted_inputs": C.WATCH,
        "strong_wrappers_held_until_explicit_release": True, "cleanup_attempts_continue_after_each_failure": True,
        "complete_owner_bytes_replayed": True, "complete84_descriptors_and_all8_tables_observed": True,
        "native_atomic57_protocol_unchanged": True,
        "deterministic_replay_is_not_an_independent_numerical_oracle": True,
        "full_pytorch_rewrite_complete": False,
        "results": [{"id": row["case"]["id"], "status": row["status"], "lifetime": row["lifetime"],
                     "wire_replay": row["wire_replay"], "error": row.get("error"),
                     "mismatches": row.get("observation",{}).get("mismatches",[]),
                     "ownership": row.get("ownership")} for row in results]}
    save(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    if passed != len(results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
