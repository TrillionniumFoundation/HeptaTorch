#!/usr/bin/env python3
"""Run selected complete frozen cases with original Owner capture and replay.

The complete original observation/strict-comparison functions execute unchanged.
The request names the selected diagnostic cases; this is not original3043 or
complete SOURCE qualification. Both clients require independent invocations.
"""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
import resource
import signal
import struct
import sys
import time
import traceback
import types
import warnings


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def original_definition(text, name):
    found = [n for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
    require(len(found) == 1, "one complete original definition: " + name)
    node = found[0]
    return "".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def main():
    global q, O, L, OWNER, session, collector, held, batch_root, batches, children, checkpoints
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    started = time.monotonic()
    raw_request = args.request.read_bytes()
    q = json.loads(raw_request)
    O = Path(q["output"])
    O.mkdir(parents=True, exist_ok=False)
    watched = {}
    def read(row):
        p = Path(row["path"])
        require(p.is_file() and not p.is_symlink(), "regular pinned input: " + str(p))
        raw = p.read_bytes()
        require(pin(raw) == {k:row[k] for k in ("bytes", "sha256")}, "complete pinned input " + str(p))
        watched[str(p)] = row
        return raw
    def put(name, value):
        raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
        path = O / name
        with path.open("xb") as f:
            f.write(raw)
        require(path.read_bytes() == raw, "complete output readback")
        return {"path":str(path), **pin(raw)}
    put("REQUEST.json", raw_request)
    require(read(q["controller"]) == Path(__file__).read_bytes(), "executing pinned native controller")
    ix = json.loads(read(q["source_index"]))
    for group, count in (("source82",82),("client14",14),("canonical_client14",14)):
        require(len(ix[group]) == count, "complete original source/client population")
        for row in ix[group].values():
            read(row)
    cold = json.loads(read(q["cold_report"]))
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["native_sha256"] == q["native"]["sha256"], "exact successful cold image")
    require(cold["source_sha256"] == ix["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"], "native image and current source binding")
    require(len(cold["processes"]) == 65 and all(x["exit_code"] == 0 for x in cold["processes"]), "fresh original65")
    read(q["native"])
    reference = json.loads(read(q["reference"]))
    expected = json.loads(read(reference["observations"]))
    plan = json.loads(read(q["plan"]))
    require(len(plan["cases"]) == len(expected) == 3043, "entire original reference population read")
    selected = q["case_ids"]
    require(selected and len(set(selected)) == len(selected), "unique explicit diagnostic selection")
    cases = [plan["cases"][n] for n in selected]
    wants = [expected[n] for n in selected]
    require([x["id"] for x in cases] == selected == [x["case_id"] for x in wants], "original ordered cases")
    del expected, plan
    original = read(q["original_controller"]).decode()
    reference_code = read(q["fixed_reference_controller"]).decode()
    compare_code = read(q["strict_comparer"]).decode()
    common = read(q["common"])
    bodies = {}
    for name in ("need", "atom", "scalar", "error", "warnrows", "observe"):
        bodies[name] = original_definition(reference_code, name)
    bodies["diff"] = original_definition(compare_code, "diff")
    for name in ("terminal", "replay", "NativeAPI", "release_since", "open_batch", "close_batch"):
        bodies[name] = original_definition(original, name)
    for name, body in bodies.items():
        exec(compile(body, "<unchanged-original-"+name+">", "exec"), globals())
    exec(compile(common, q["common"]["path"], "exec"), globals())
    put("ORIGINAL_FUNCTION_CUSTODY.json", {"whole_functions":bodies, "whole_common":common.decode(),
        "original_controller":q["original_controller"], "selected_cases":selected,
        "strict_comparison_changed":False, "Owner_capture_and_replay_changed":False})
    for row in q["owner_dependencies"].values():
        read(row)
    client_key = "canonical_client14" if q["client_kind"] == "canonical" else "client14"
    require(q["client_kind"] in ("matching", "canonical"), "explicit client role")
    for name, row in ix[client_key].items():
        require(str(Path(q["client_root"])/name) == row["path"], "whole final client binding")
    children = []
    def audit(event, arguments):
        if event == "import" and (arguments[0] in ("torch", "numpy") or str(arguments[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("no numerical fallback")
        if event == "subprocess.Popen":
            require(len(children) < 2 and arguments[0] == q["native"]["path"]
                    and list(arguments[1]) == [q["native"]["path"]]
                    and arguments[2] is None and arguments[3] == {"PATH":""}, "only capture and replay native children")
            children.append({"executable":arguments[0], "argv":list(arguments[1]), "cwd":arguments[2], "env":arguments[3]})
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("no additional process or network")
    sys.addaudithook(audit)
    sys.path.insert(0,q["client_root"])
    import heptatorch
    L = heptatorch
    row = q["owner_dependencies"]["observer"]
    OWNER = types.ModuleType("c32_integrated_original_owner")
    OWNER.__file__ = row["path"]
    exec(compile(read(row), row["path"], "exec"), OWNER.__dict__)
    observations, differences, evidence, batches, checkpoints, held = [], [], [], [], [], []
    session = collector = batch_root = None
    api = NativeAPI()
    L.set_warn_always(True)
    require(L.is_warn_always_enabled() is True, "original all-warning mode")
    report = {"schema":"r47.complex32-native-integration.original-cases.v1",
              "status":"RUNNING", "case_ids":selected, "client_kind":q["client_kind"],
              "source_index":q["source_index"], "native":q["native"], "cold_report":q["cold_report"],
              "reference":q["reference"], "batches":batches,
              "complete_SOURCE_admission":None, "full3043_qualification":False}
    try:
        open_batch("diagnostic-"+"-".join(map(str,selected)))
        for case, want in zip(cases,wants):
            mark = len(held)
            label = "case-"+str(case["id"])
            before = collector.capture(label+"-before")["record"]
            first = session.native._completed
            got = observe_case(case,api)
            last = session.native._completed
            after = collector.capture(label+"-after")["record"]
            ds = diff(want,got)
            observations.append(got)
            if ds:
                differences.append({"case":case,"fields":ds,"expected":want,"actual":got})
            release_since(mark)
            released = collector.capture(label+"-released")["record"]
            evidence.append({"case_id":case["id"],"owner_before":before,"owner_after":after,
                             "owner_released":released,"frames":{"start":first,"end":last},"matched":not ds})
            print(json.dumps({"case_id":case["id"],"differences":len(ds)}),flush=True)
        close_batch()
        require(session is None and collector is None and len(children)==2, "capture and replay clean completion")
        report["status"] = "PASS_ORIGINAL_DIAGNOSTIC_CASES" if not differences else "FAIL_ORIGINAL_DIAGNOSTIC_DIFFERENCES"
    except BaseException as exc:
        report.update(status="FAIL_ORIGINAL_DIAGNOSTIC_EXECUTION",failure=error(exc),traceback=traceback.format_exc())
    finally:
        if session is not None and not session.closed:
            try:
                session.close()
            except Exception as exc:
                report["cleanup_failure"] = error(exc)
    report.update(elapsed_seconds=time.monotonic()-started, actual_children=children,
                  observed=len(observations), matched=len(observations)-len(differences), mismatched=len(differences),
                  observations=put("OBSERVATIONS.json",observations), differences=put("DIFFERENCES.json",differences),
                  evidence=put("EVIDENCE.json",evidence), checkpoints=put("AUTOGRAD_OWNER_CHECKPOINTS.json",checkpoints))
    for row in list(watched.values()):
        read(row)
    report["watched_inputs"] = watched
    report["artifacts"] = {str(p.relative_to(O)):{"path":str(p),**pin(p.read_bytes())}
                           for p in sorted(O.rglob("*")) if p.is_file()}
    put("REPORT.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","observed","matched","mismatched","failure","elapsed_seconds")}),flush=True)
    return 0 if report["status"] == "PASS_ORIGINAL_DIAGNOSTIC_CASES" else 1


if __name__ == "__main__":
    raise SystemExit(main())
