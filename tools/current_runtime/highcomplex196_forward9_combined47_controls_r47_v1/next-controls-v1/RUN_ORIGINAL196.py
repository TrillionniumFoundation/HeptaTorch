#!/usr/bin/env python3
"""Run the fixed previously selected196 high-rank complex original cases.

The complete original observation/strict-comparison functions execute unchanged.
All196 case values and expected observations come from the full frozen original
3043 reference. Original case order and reference batch boundaries, full Owner
capture and whole replay, warning mode, and1200-second/4-GiB budget are retained.
This is a new native196 protocol derived from the exact original52 worker and
original3043 capture/replay bodies, bound to the existing selected196 records.
This is a selected-case result, not full257/full3043 or complete SOURCE admission.
Each client requires a separate invocation.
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
    resource.setrlimit(resource.RLIMIT_CPU, (1200, 1200))
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    signal.alarm(1200)
    unified = [line.split(":", 2)[2] for line in Path("/proc/self/cgroup").read_text().splitlines()
               if line.startswith("0::")]
    require(len(unified) == 1, "one actual unified native cgroup")
    cgroup = Path("/sys/fs/cgroup") / unified[0].lstrip("/")
    observed_memory = int((cgroup / "memory.max").read_text().strip())
    require(observed_memory == 4294967296, "original aggregate native 4-GiB limit")
    native_budget = {"wall_limit_seconds": 1200, "address_space_limit_bytes": 4294967296,
                     "cgroup_path": unified[0], "memory_max_bytes": observed_memory}
    started = time.monotonic()
    raw_request = args.request.read_bytes()
    q = json.loads(raw_request)
    require(q["ready"] is True and q["schema"] == "r47.highcomplex196-forward9-combined47.original196-request.v1", "fully bound new native196 request")
    require(q["resource"] == {"timeout_seconds":1200,"memory_max_bytes":4294967296}, "unchanged native budget request")
    require(q["protocol_derivation"] == "NEW_DERIVATION_FROM_ORIGINAL52_AND_ORIGINAL3043", "explicit new protocol provenance")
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
    require(q["plan"]["sha256"] == "2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069",
            "original frozen 3043-case plan")
    population = q["population"]
    require(population == "original196_highrank_complex64_complex128", "one frozen original196 population")
    fixed_ids = [1002,1003,1004,1005,1006,1007,1020,1021,1022,1023,1024,1025,1038,1039,1040,1041,1042,1043,1056,1057,1058,1059,1060,1061,1074,1075,1076,1077,1078,1079,1092,1093,1094,1095,1096,1097,1110,1111,1112,1113,1114,1115,1128,1129,1130,1131,1132,1133,1146,1147,1148,1149,1150,1151,1164,1165,1166,1167,1168,1169,1182,1183,1184,1185,1186,1187,1200,1201,1202,1203,1204,1205,1218,1219,1220,1221,1222,1223,1236,1237,1238,1239,1240,1241,1254,1255,1256,1257,1258,1259,1272,1273,1274,1275,1276,1277,1290,1291,1292,1293,1294,1295,1308,1309,1310,1311,1312,1313,1326,1327,1328,1329,1330,1331,1344,1345,1346,1347,1348,1349,1362,1363,1364,1365,1366,1367,1380,1381,1382,1383,1384,1385,2280,2281,2282,2283,2284,2285,2298,2299,2300,2301,2302,2303,2467,2468,2470,2471,2473,2474,2476,2477,2479,2480,2482,2483,2485,2486,2488,2489,2491,2492,2494,2495,2497,2498,2500,2501,2891,2892,2893,2894,2897,2898,2899,2900,2903,2904,2905,2906,2908,2909,2914,2915,2916,2917,2920,2921,2922,2923,2926,2927,2928,2929,2931,2932]
    selected = [case["id"] for case in plan["cases"] if case["id"] in fixed_ids]
    require(len(selected) == 196 and selected == fixed_ids == q["case_ids"],
            "all196 original cases exactly once in original reference order")
    expected_sessions = len({case_id // 128 for case_id in selected})
    require(expected_sessions == 7, "all seven original reference batch boundaries")
    cases = [plan["cases"][n] for n in selected]
    wants = [expected[n] for n in selected]
    require([x["id"] for x in cases] == selected == [x["case_id"] for x in wants], "original ordered cases")
    custody = json.loads(read(q["population_custody"]))
    require({k:q["population_custody"][k] for k in ("bytes","sha256")} == {"bytes":151609,"sha256":"b8607b09782dbc876fb2357583cf24a02137c3390244e11174e9a6f2bdef848f"}, "exact newly frozen196 custody")
    require(custody["case_ids"] == selected and custody["source_counts"] == {"complex64":98,"complex128":98}
            and custody["original_records"] == q["original_records"] and custody["original_plan"] == q["plan"]
            and custody["original_reference"] == q["reference"]
            and custody["original_reference_observations"] == reference["observations"], "original population provenance")
    records_raw = read(q["original_records"])
    require(pin(records_raw) == {"bytes":25802326,"sha256":"40ebfc4c216e9f0432ed6872fb02413fbfdddd730d1a8ffd8e2fe2e9d67a343c"}, "complete original196 records")
    records = json.loads(records_raw)
    require(records["schema"] == "r47.highcomplex196.original3043.selected-whole-records.v1"
            and records["selected_ids"] == selected and len(records["rows"]) == 196, "exact existing196 rows")
    require(records["source_inputs"]["plan"] == q["plan"]
            and records["source_inputs"]["reference"] == reference["observations"], "original record plan/reference sources")
    source_counts = {"complex64":0,"complex128":0}
    for rr, case, want, row in zip(records["rows"],cases,wants,custody["rows"]):
        require(rr["case_id"] == case["id"] == want["case_id"] == row["case_id"], "ordered original196 identities")
        parts = {}
        for role in ("plan","reference","observed","differences"):
            raw = rr[role]["whole_utf8"].encode()
            require(pin(raw) == {k:rr[role][k] for k in ("bytes","sha256")}
                    == row["original_whole_records"][role], "whole original embedded record " + role)
            parts[role] = json.loads(raw)
        require(parts["plan"] == case and parts["reference"] == want
                and parts["differences"]["case"] == case and parts["differences"]["expected"] == want
                and parts["differences"]["actual"] == parts["observed"], "complete original196 four-way values")
        require(case["source"] in source_counts and len(case["base_shape"]) in (5,6), "fixed high-rank complex population")
        source_counts[case["source"]] += 1
    require(source_counts == {"complex64":98,"complex128":98}, "complete98 per original complex source")
    del custody, records_raw, records, parts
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
            require(len(children) < 2 * expected_sessions and arguments[0] == q["native"]["path"]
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
    report = {"schema":"r47.highcomplex196-forward9-combined47.original196.v1",
              "population":population, "native_budget":native_budget,
              "protocol_derivation":q["protocol_derivation"], "population_custody":q["population_custody"],
              "original_records":q["original_records"], "source_counts":source_counts,
              "original_reference_batch_size":128, "expected_sessions":expected_sessions,
              "status":"RUNNING", "case_ids":selected, "client_kind":q["client_kind"],
              "source_index":q["source_index"], "native":q["native"], "cold_report":q["cold_report"],
              "reference":q["reference"], "batches":batches,
              "complete_SOURCE_admission":None, "full3043_qualification":False}
    try:
        for position, (case, want) in enumerate(zip(cases,wants)):
            if session is None:
                open_batch("reference-batch-" + str(case["id"] // 128))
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
            if position + 1 == len(cases) or cases[position + 1]["id"] // 128 != case["id"] // 128:
                close_batch()
        require(session is None and collector is None
                and len(batches) == expected_sessions and len(children) == 2 * expected_sessions
                and all(batch["status"] == "PASS_NATIVE_OWNER_AND_WHOLE_REPLAY" for batch in batches),
                "every original reference batch captured, fully released, and replayed")
        report["status"] = "PASS_ORIGINAL196_NUMERICAL_OWNER_AND_REPLAY" if not differences else "FAIL_ORIGINAL196_DIFFERENCES"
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
    return 0 if report["status"] == "PASS_ORIGINAL196_NUMERICAL_OWNER_AND_REPLAY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
