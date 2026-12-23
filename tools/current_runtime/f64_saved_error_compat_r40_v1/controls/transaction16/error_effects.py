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
    rows=[]
    for rank in (5,64):
        for error in ("version","freed"):
            for action in ("atomic57","partial58-invalid-suffix","partial58-valid-query"):
                rows.append({"id":"rank"+str(rank)+"-"+error+"-"+action,"rank":rank,"error":error,"action":action})
        for action in ("partial58-success-invalid-suffix","partial58-invalid-retain"):
            rows.append({"id":"rank"+str(rank)+"-live-"+action,"rank":rank,"error":"live","action":action})
    need(len(rows)==16,"complete two-rank eight-path protocol denominator")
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

def observe_case(api,session,case):
    rank,kind,action=case["rank"],case["error"],case["action"]
    reference=REFERENCE["rank"+str(rank)+"-"+("freed" if kind=="freed" else "version")+"-populated"]
    given=reference["observation"];shape=tuple(given["shape"])
    need(session._requires_partial_backward is False,"ordinary session has no global partial override")
    leaf=session.from_bytes(bytes.fromhex(given["leaf_values_before"]),shape,dtype=api.float64,requires_grad=True)
    root=session._owner_collector.bind_root(leaf._handle)
    output=leaf*leaf;output.retain_grad()
    need(getattr(output,"_native_selfmul_partial_backward",False),"only bounded output selects public partial58")
    first_seed=session.from_bytes(bytes.fromhex(given["initial_seed_hex"]),shape,dtype=api.float64)
    output.backward(first_seed,retain_graph=kind!="freed")
    leaf_gradient,previous=leaf.grad,output.grad
    need(hex_of(leaf_gradient)==given["leaf_gradient_hex"] and hex_of(previous)==given["initial_output_gradient_hex"],
         "initial values are exact independent actual Torch observations")
    if kind=="version":
        with api.no_grad():leaf.fill_(9.)
    seed=session.from_bytes(bytes.fromhex(given["incoming_seed_hex"]),tuple(given["incoming_shape"]),dtype=api.float64)
    protected=[leaf,output,first_seed,seed,leaf_gradient,previous]
    protected_before=[snapshot(t)for t in protected]
    need(session.audit(),"complete audit before command controls")
    expected_status=6 if kind=="version" else 5
    if action=="atomic57":commands=[(57,output._handle,seed._handle,1)];transport=expected_status
    elif action in("partial58-invalid-suffix","partial58-success-invalid-suffix"):
        commands=[(58,output._handle,seed._handle,1),(2,3,0,0)];transport=7
    elif action=="partial58-invalid-retain":commands=[(58,output._handle,seed._handle,2)];transport=7
    else:commands=[(58,output._handle,seed._handle,1),(53,)];transport=7
    floor=session.native._completed
    before=session._owner_collector.capture("controlled-frame-before")
    error=None;responses=[]
    try:
        rows=session.native.request(commands)
        responses=[{"value":r.value,"payload_hex":r.payload.hex()}for r in rows]
    except api.NativeError as caught:error={"type":type(caught).__name__,"status":caught.status,"message":str(caught)}
    after=session._owner_collector.capture("controlled-frame-after")
    need(session.native._completed==floor+1,"exactly one caller frame with no automatic client retry")
    if transport:
        need(error is not None and error["status"]==transport and not responses,"exact original atomic transport refusal")
        need(before["raw"]==after["raw"] and before["record"]["pointer"]==after["record"]["pointer"],
             "entire original owner and pointer roll back after failed frame")
        need([snapshot(t)for t in protected]==protected_before,"all forward inputs and all held gradients unchanged")
        need(leaf.grad is leaf_gradient and output.grad is previous,"atomic failure preserves both current gradient objects")
        ownership={"complete_owner_and_pointer_unchanged":True,"all_eight_tables_and84word_descriptors":True}
    else:
        need(error is None and len(responses)==2,"successful ordinary frame retains both explicit responses")
        need(responses[1]["value"]==1 and responses[1]["payload_hex"]=="", "unchanged ordinary audit response")
        payload=bytes.fromhex(responses[0]["payload_hex"])
        need(payload==struct.pack("<4Q",expected_status,0,0,3) and responses[0]["value"]==expected_status,
             "exact semantic5or6 payload can be followed by a valid query and commit")
        ownership=session._owner_collector.check_error(before,after,output._handle,seed._handle,
                  leaf_gradient._handle,"populated",expected_status,False)
        current=output.grad
        need(current is not previous and hex_of(current)==reference["steps"][0]["current_output_gradient_hex"],
             "committed retained gradient has independent actual Torch value and new public identity")
        need(snapshot(current)["storage_id"]!=snapshot(previous)["storage_id"]
             and snapshot(current)["version_id"]!=snapshot(previous)["version_id"],
             "committed retained gradient uses new Storage and Version")
        need([snapshot(t)for t in protected]==protected_before,"semantic error preserves every old alias and forward input")
        need(leaf.grad is leaf_gradient,"semantic failure preserves leaf-gradient public identity")
    need(session.audit(),"complete audit after precise protocol control")
    return {"mismatches":[],"reference_id":reference["id"],"root_capture":root,
            "steps":[{"commands":[list(c)for c in commands],"error":error,"responses":responses,
                      "before":before["record"],"after":after["record"],"ownership":ownership}],
            "original_atomic57_unchanged":True,"global_atomic_frame_rollback_unchanged":True}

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
        "schema": "heptatorch.saved-error-effects.atomic57-partial58.protocol16.r40.v1",
        "status": "PASS" if passed == len(results) else "FAILURES_PRESERVED",
        "cases": len(results), "passed": passed, "failed": len(results) - passed,
        "complete_population": len(results) == 16, "native_sessions_attempted": attempted_sessions,
        "image": binary_pin, "client": client_pins, "runner": pin(Path(__file__).read_bytes()),
        "unchanged_regression_helper": helper_pin,
        "oracle": "Original atomic57 plus explicit single-frame admission for bounded leaf58; all multi-command probes must roll back complete owner bytes",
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
