#!/usr/bin/env python3
"""Freeze a distinct F64 high-rank cohort from the original F32 Adam28 inputs."""
from pathlib import Path
import copy
import hashlib
import json
import math
import struct

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
OWNER = BASE / "owner/adam-f64-state-v1"

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def put(path, body):
    with path.open("xb") as stream:
        assert stream.write(body) == len(body)
    assert path.read_bytes() == body
    return pin(body)

def transform(raw, edits):
    text = raw.decode()
    for before, after, count in edits:
        assert text.count(before) == count, (before, text.count(before), count)
        text = text.replace(before, after)
    reverse = text
    for before, after, count in reversed(edits):
        assert reverse.count(after) == count, after
        reverse = reverse.replace(after, before)
    assert reverse.encode() == raw
    return text.encode()

def main():
    old_plan = (BASE / "precision/adam-rankn-client-v1/controls/PREDECLARED_TORCH28.json").read_bytes()
    assert len(old_plan) == 51797 and pin(old_plan)["sha256"] == "5d897b8749c615a52cc095d355aad648f004aa19a02363b4632782665fd5f96e"
    plan = json.loads(old_plan)
    selected = [c for c in plan["cases"] if len(c["shape"]) > 4]
    assert len(selected) == 20
    def widen(word):
        assert type(word) is int and 0 <= word < (1 << 32)
        value = struct.unpack("<f", struct.pack("<I", word))[0]
        assert math.isfinite(value)
        result = struct.unpack("<Q", struct.pack("<d", value))[0]
        assert struct.unpack("<d", struct.pack("<Q", result))[0] == value
        return result
    cases = []
    for index, source in enumerate(selected):
        case = copy.deepcopy(source)
        case.update(case=index, original_F32_case=source["case"], label="F64-" + source["label"], dtype=4)
        for role in ("parameter", "gradient"):
            for field in ("storage_bits", "logical_bits"):
                case[role][field] = [widen(word) for word in source[role][field]]
        cases.append(case)
    predeclared = {
        "schema": "heptatorch.adam-f64-rank64.predeclared20.v1",
        "cases": cases, "stage_order": plan["stage_order"],
        "F64_cases": 20, "F32_controls": 0,
        "ranks": sorted({len(c["shape"]) for c in cases}),
        "original_F32_plan": pin(old_plan),
        "conversion": "Exact finite IEEE binary32 values widened to binary64; shapes, strides, offsets, optimizer options and nine-stage order unchanged.",
        "ordinary_valid_Tensor_API_only": True,
        "damaged_Owner_or_malformed_wire": False,
        "independent_of_observed_candidate_outputs": True,
        "fixed_original_limits": {"CPU_seconds": 90, "alarm_seconds": 120, "outer_seconds": 150, "AS_bytes": 2147483648, "nice": 19},
    }
    assert predeclared["ranks"] == [5, 17, 64]
    plan_path = ROOT / "PREDECLARED_F64_RANK64_20.json"
    planpin = put(plan_path, encode(predeclared))
    put(ROOT / "ORIGINAL_F32_ADAM28_PLAN.json", old_plan)
    old_worker = (OWNER / "REFERENCE_ADAM_F64_24.v1.py").read_bytes()
    assert len(old_worker) == 10883 and pin(old_worker)["sha256"] == "241c2c2c4f46ed127e729863d38d7ac26b43bfeedadd35cc5fab9136cc88c00f"
    worker_edits = [
        ('PLAN_SHA="9c11d60e88909eaf175e5d81fcc3be4162c70b02ed996049e0c17459c2273d05"', 'PLAN_SHA="' + planpin["sha256"] + '"', 1),
        ('heptatorch.adam-f64.actual-fixed-torch24.v1', 'heptatorch.adam-f64-rank64.actual-fixed-torch20.v1', 1),
        ('len(plan["cases"])==24', 'len(plan["cases"])==20', 1),
        ('list(range(24))', 'list(range(20))', 1),
        ('plan["F32_controls"]==4', 'plan["F32_controls"]==0', 1),
        ('complete predeclared24', 'complete predeclared20', 1),
        ('all24 ordinary lifecycles', 'all20 ordinary lifecycles', 1),
        ('PASS_ACTUAL_FIXED_TORCH_ALL24_ADAM_F64_LIFECYCLES_ONLY', 'PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY', 1),
    ]
    worker = transform(old_worker, worker_edits)
    worker_path = ROOT / "REFERENCE_F64_RANK64_20.v1.py"
    workerpin = put(worker_path, worker)
    old_outer = (OWNER / "RUN_REFERENCE_ADAM_F64_24_ONCE.v1.py").read_bytes()
    assert len(old_outer) == 4527 and pin(old_outer)["sha256"] == "cd7dbb7a2b8f393524c72671a9d673cf452c3a32d41a2dd2c7f6c433f21ec6c1"
    outer_edits = [
        ('heptatorch.adam-f64.reference-request.v1', 'heptatorch.adam-f64-rank64.reference-request.v1', 1),
        ('dict(cases=24,stages=216)', 'dict(cases=20,stages=180)', 1),
        ('r.get("passed_cases")==24', 'r.get("passed_cases")==20', 1),
        ('r.get("completed_stages")==216', 'r.get("completed_stages")==180', 1),
    ]
    outer = transform(old_outer, outer_edits)
    outer_path = ROOT / "RUN_REFERENCE20_ONCE.v1.py"
    outerpin = put(outer_path, outer)
    supervisor = (OWNER / "PROC_EXIT_PIPE_SUPERVISOR.v2.py").read_bytes()
    assert len(supervisor) == 15402 and pin(supervisor)["sha256"] == "803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739"
    supervisor_path = ROOT / "PROC_EXIT_PIPE_SUPERVISOR.v2.py"
    put(supervisor_path, supervisor)
    original_request = (OWNER / "REFERENCE24_REQUEST.v1.json").read_bytes()
    original = json.loads(original_request)
    assert original["kind"] == "reference" and original["cohort"] == {"cases": 24, "stages": 216}
    site = original["arguments"][original["arguments"].index("--site") + 1]
    manifest = original["arguments"][original["arguments"].index("--manifest") + 1]
    assert hashlib.sha256(Path(manifest).read_bytes()).hexdigest() == "87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"
    output = ROOT / "actual-reference20-v1/result"
    request = {
        "schema": "heptatorch.adam-f64-rank64.reference-request.v1",
        "kind": "reference", "cohort": {"cases": 20, "stages": 180},
        "limits": original["limits"],
        "worker": {"path": str(worker_path), "content": workerpin},
        "control_inputs": [{"path": str(p), "content": pin(p.read_bytes())} for p in [worker_path, supervisor_path, outer_path, plan_path]],
        "arguments": ["--site", site, "--manifest", manifest, "--plan", str(plan_path), "--output", str(output)],
        "worker_report_path": str(output / "REPORT.json"),
        "expected_worker_status": "PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY",
    }
    requestpin = put(ROOT / "REFERENCE20_REQUEST.v1.json", encode(request))
    inverse = {
        "schema": "heptatorch.adam-f64-rank64.reference-complete-control-relations.v1",
        "original_worker_complete_utf8": old_worker.decode(), "new_worker_complete_utf8": worker.decode(),
        "worker_edits": [{"before": a, "after": z, "count": n} for a, z, n in worker_edits],
        "original_outer_complete_utf8": old_outer.decode(), "new_outer_complete_utf8": outer.decode(),
        "outer_edits": [{"before": a, "after": z, "count": n} for a, z, n in outer_edits],
        "original_request_complete_utf8": original_request.decode(),
        "original_F32_plan": pin(old_plan), "plan": planpin, "worker": workerpin, "outer": outerpin, "request": requestpin,
        "exact_full_forward_reverse": True,
        "snapshot_construction_and_all_nine_stages_unchanged": True,
        "whole15400_site_before_after_check_unchanged": True,
        "all_original_resource_and_process_controls_unchanged": True,
    }
    put(ROOT / "COMPLETE_REFERENCE_CONTROL_RELATIONS.json", encode(inverse))
    print(json.dumps({"plan": planpin, "worker": workerpin, "outer": outerpin, "request": requestpin, "cases": 20, "stages": 180}))

if __name__ == "__main__":
    main()
