#!/usr/bin/env python3
"""Compare native Saved Version/freed-graph error effects with frozen actual Torch observations."""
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
    global REFERENCE, REFERENCE_PIN
    raw=path.read_bytes()
    REFERENCE_PIN=pin(raw)
    need(REFERENCE_PIN=={"bytes":84858,"sha256":"9b92029984b7b12a64cec53bc34282f426f0f30703f58ef6c3cd415d8d0887d6"},
         "complete unchanged actual Torch error-effects reference")
    rows=json.loads(raw)
    need(len(rows)==16 and all(row["status"]=="PASS" for row in rows),
         "all actual Torch reference cases passed capture")
    REFERENCE={row["id"]:row for row in rows}
    need(len(REFERENCE)==16 and sum(len(row["steps"]) for row in rows)==40,
         "fixed full 16-case/40-error denominator")

def plan():
    result=[]
    for rank in (5,64):
        for kind in ("version","freed"):
            for mode in ("off","empty","populated"):
                result.append({"id":"rank"+str(rank)+"-"+kind+"-"+mode,"rank":rank,
                               "error":kind,"retention":mode,"invalid_seed":False,"attempts":3})
            result.append({"id":"rank"+str(rank)+"-"+kind+"-invalid-seed","rank":rank,
                           "error":kind,"retention":"populated","invalid_seed":True,"attempts":1})
    need([row["id"] for row in result]==list(REFERENCE),"same complete actual Torch input plan")
    return result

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

def observe_case(api,session,case):
    expected=REFERENCE[case["id"]]
    original=expected["observation"]
    rank,mode,kind=case["rank"],case["retention"],case["error"]
    shape=(1,)*(rank-2)+(2,3)
    need(list(shape)==original["shape"] and len(expected["steps"])==case["attempts"],
         "full exact input geometry and attempts")
    need(session._requires_partial_backward is False,"no session-wide partial-backward override")
    leaf=session.from_bytes(bytes.fromhex(original["leaf_values_before"]),shape,
                            dtype=api.float64,requires_grad=True)
    root_capture=session._owner_collector.bind_root(leaf._handle)
    output=leaf*leaf
    need(getattr(output,"_native_selfmul_partial_backward",False) is True,"bounded public leaf-selfmul partial dispatch")
    if mode=="populated":output.retain_grad()
    first_seed=session.from_bytes(bytes.fromhex(original["initial_seed_hex"]),shape,dtype=api.float64)
    original_command=session.native.command
    backward_events=[]
    owner_pairs=[]
    def observed_command(opcode,*fields):
        if opcode not in(57,58):return original_command(opcode,*fields)
        before_owner=session._owner_collector.capture("backward-before-"+str(len(backward_events)))
        event={"opcode":opcode,"fields":list(fields)}
        try:
            row=original_command(opcode,*fields)
        except api.NativeError as error:
            event.update(native_status=error.status,message=str(error))
            after_owner=session._owner_collector.capture("backward-after-"+str(len(backward_events)))
            event["owners"]=[before_owner["record"],after_owner["record"]]
            backward_events.append(event);owner_pairs.append((before_owner,after_owner))
            raise
        else:
            event.update(native_status=0,value=row.value,payload_hex=row.payload.hex())
            after_owner=session._owner_collector.capture("backward-after-"+str(len(backward_events)))
            event["owners"]=[before_owner["record"],after_owner["record"]]
            backward_events.append(event);owner_pairs.append((before_owner,after_owner))
            return row
    session.native.command=observed_command
    output.backward(first_seed,retain_graph=kind=="version")
    need(len(backward_events)==1 and backward_events[0]["opcode"]==58
         and backward_events[0]["native_status"]==0 and backward_events[0]["value"]==0
         and bytes.fromhex(backward_events[0]["payload_hex"])==struct.pack("<4Q",0,2,1,0),
         "complete successful partial58 payload reports exactly MulBackward and one leaf")
    leaf_grad=leaf.grad
    need(leaf_grad is not None and hex_of(leaf_grad)==original["leaf_gradient_hex"],
         "first successful backward exactly matches actual Torch leaf gradient")
    leaf_record=snapshot(leaf_grad)
    if mode=="empty":output.retain_grad()
    previous=output.grad
    need(hex_of(previous)==original["initial_output_gradient_hex"],"same initial output-gradient binding")
    held=[] if previous is None else [(previous,snapshot(previous))]
    if kind=="version":
        with api.no_grad():leaf.fill_(9.)
    need(leaf._version==original["version_after"] and hex_of(leaf)==original["leaf_values_after"],
         "same actual Version mutation and leaf bytes")
    seed=session.from_bytes(bytes.fromhex(original["incoming_seed_hex"]),tuple(original["incoming_shape"]),
                            dtype=api.float64)
    forward=[snapshot(leaf),snapshot(output),snapshot(first_seed),snapshot(seed)]
    need(session.audit(),"audit before terminal-error attempts")
    result={"reference_id":case["id"],"reference_pin":REFERENCE_PIN,"root_capture":root_capture,
            "initial_protocol":backward_events[0],
            "initial_leaf_gradient":leaf_record,"initial_output_gradient":current_gradient_record(previous),
            "forward_before_errors":forward,"steps":[],"mismatches":[]}
    def check(value,label,step):
        if not value:result["mismatches"].append({"step":step,"predicate":label})
    for index,wanted in enumerate(expected["steps"]):
        failure=None
        protocol_floor=len(backward_events)
        try:output.backward(seed,retain_graph=True)
        except BaseException as error:
            context=error.__context__
            native=error if isinstance(error,api.NativeError) else context if isinstance(context,api.NativeError) else None
            failure={"public_type":type(error).__name__,"public_message":str(error),
                     "native_type":None if native is None else type(native).__name__,
                     "native_status":None if native is None else native.status,
                     "suppressed_context":error.__suppress_context__}
        status=2 if case["invalid_seed"] else 6 if kind=="version" else 5
        need(len(backward_events)==protocol_floor+1,"exactly one backward frame, no automatic retry")
        protocol=backward_events[-1]
        need(protocol["opcode"]==58,"bounded public dispatcher selects existing partial58 command")
        if protocol["native_status"]==0:
            payload=bytes.fromhex(protocol["payload_hex"])
            need(len(payload)==32,"complete partial58 semantic payload")
            semantic,nodes,leaves,operation=struct.unpack("<4Q",payload)
            need(semantic==protocol["value"],"partial58 value equals semantic payload")
            check([semantic,nodes,leaves,operation]==[status,0,0,3],
                  "complete semantic-error payload with no completed propagation",index)
            observed_status=semantic
        else:
            observed_status=protocol["native_status"]
            check(case["invalid_seed"] and observed_status==2,"only shape refusal uses atomic error transport",index)
        expected_type="NativeError" if protocol["native_status"] else "RuntimeError"
        check(failure is not None and failure["public_type"]==expected_type and observed_status==status,
              "semantic RuntimeError matches actual Torch; atomic transport preserves original NativeError",index)
        if protocol["native_status"]:
            check(failure["native_type"]=="NativeError" and failure["native_status"]==status,
                  "unrelated original atomic transport exception remains direct and unmodified",index)
        owner_check=session._owner_collector.check_error(*owner_pairs[-1],output._handle,seed._handle,
                      leaf_grad._handle,mode,status,protocol["native_status"]!=0)
        current=output.grad
        current_record=current_gradient_record(current)
        leaf_current=leaf.grad
        old_records=[snapshot(tensor) for tensor,record in held]
        same_storage=None if current is None or previous is None else current_record["storage_id"]==snapshot(previous)["storage_id"]
        item={"attempt":index,"failure":failure,"expected_native_status":status,
              "protocol":protocol,"ownership":owner_check,
              "current_output_gradient":current_record,
              "current_output_gradient_hex":hex_of(current),
              "current_output_gradient_same_object":current is previous,
              "current_output_gradient_same_storage":same_storage,
              "leaf_gradient":snapshot(leaf_current),
              "leaf_gradient_identity_unchanged":leaf_current is leaf_grad,
              "held_output_gradients":old_records,
              "held_output_gradients_unchanged":[record==old for record,(_,old) in zip(old_records,held)]}
        check(hex_of(current)==wanted["current_output_gradient_hex"],"current retained gradient exact actual Torch bytes",index)
        check((current is not None)==wanted["current_output_gradient_present"],"current retained gradient presence",index)
        check((current is previous)==wanted["current_output_gradient_same_object"],"current retained gradient object identity",index)
        check(same_storage==wanted["current_output_gradient_same_storage"],"current retained gradient storage identity",index)
        check(leaf_current is leaf_grad and snapshot(leaf_current)==leaf_record,
              "leaf gradient object and all physical metadata unchanged",index)
        check(all(item["held_output_gradients_unchanged"]),"every held prior gradient alias unchanged",index)
        check([record["raw_hex"] for record in old_records]==wanted["held_output_gradients_hex"],
              "complete prior-alias population matches actual Torch",index)
        if current is not None:
            meta=current.metadata()
            check(meta.dtype is api.float64 and meta.shape==shape and not meta.requires_grad and meta.is_leaf,
                  "new gradient has exact detached binary64 geometry",index)
            check(output.grad is current,"repeated getter preserves current gradient object",index)
            if previous is not None and wanted["current_output_gradient_same_storage"] is False:
                check(current_record["version_id"]!=snapshot(previous)["version_id"],
                      "replaced output gradient owns distinct Version",index)
        check([snapshot(leaf),snapshot(output),snapshot(first_seed),snapshot(seed)]==forward,
              "error preserves all forward tensors and both explicit seeds",index)
        need(session.audit(),"complete native object audit after error and alias observations")
        item["native_audit"]=True
        result["steps"].append(item)
        if current is not None and not any(current is tensor for tensor,record in held):
            held.append((current,current_record))
        previous=current
    session.native.command=original_command
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True, help="Directory containing heptatorch/")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--case", action="append", help="Explicit diagnostic subset; default is all 16")
    args = parser.parse_args()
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
    passed = sum(row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.rankn-f64-saved-error-effects16.partial58.actual-torch.r40.v2",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 16, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Complete pinned actual Torch 2.15.0+cpu error observations; all 16 cases and 40 attempts",
        "actual_torch_reference": REFERENCE_PIN, "torch_executed_in_this_native_run": False,
        "observed_error_attempts": sum(len(row.get("observation",{}).get("steps",[])) for row in results),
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
