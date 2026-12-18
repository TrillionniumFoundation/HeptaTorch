"""Inspect saved profiler entries and source last-use sites without executing consumers."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = Path("/workspace/scratch/c10d27f434b9/heptatorch-noalias-pair-reader-c10d-v1")
REVIEW = Path("/dev/shm/heptatorch-native-frontier-json-review-c10d-v1")
TARGET = "portable_f64_factory3485_noalias_cold_v1/custody.py"
INPUTS = {
    R / "timing6178-all-call-timings.json": (14527428, "400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab"),
    R / "basis/binding.py": (25830, "0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a"),
    R / "basis/custody.py": (10024, "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"),
    REVIEW / "source.py": (19574, "02a0d2a82430dd3687d429452e7d9222e6852a80117f72d8c7d8f31cc7242271"),
    REVIEW / "layers.py": (20513, "d2fb2976c55f8707624a50f177a36035545964e2d7a721d88ad97888bc4eae44"),
}
records = {}
raws = {}
for path, expected in INPUTS.items():
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    before = {k: getattr(path.stat(), k) for k in fields}
    raw = path.read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected
    assert before == {k: getattr(path.stat(), k) for k in fields}
    raws[str(path)] = raw
    records[str(path)] = {"bytes": len(raw), "sha256": expected[1], "physical": before}
entries = json.loads(raws[str(R / "timing6178-all-call-timings.json")])["entries"]
selected = [e for e in entries if e["code"].get("function") == "same" and e["code"].get("filename", "").endswith(TARGET)]
ids = {e["code"]["actual_code_object_identity"]: e["index"] for e in selected}
calls = []
for e in entries:
    for c in e.get("calls") or []:
        target = c["code"].get("actual_code_object_identity")
        if target in ids:
            calls.append({"caller_index": e["index"], "caller": e["code"], "target_index": ids[target],
                          "callcount": c["callcount"], "inlinetime": c["inlinetime"], "totaltime": c["totaltime"]})
dumps = [e for e in entries if e["code"].get("function") == "dumps" and "/json/" in e["code"].get("filename", "")]
groups = {}
for e in entries:
    if e["code"].get("function") != "same":
        continue
    name = e["code"]["filename"]
    q = groups.setdefault(name, {"code_objects": 0, "callcount": 0, "inlinetime": 0.0, "totaltime": 0.0})
    q["code_objects"] += 1
    for key in ("callcount", "inlinetime", "totaltime"):
        q[key] += e[key]

def uses(path, function, names):
    raw = raws[str(path)].decode()
    tree = ast.parse(raw)
    body = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function)
    result = {}
    for name in names:
        accesses = [{"line": n.lineno, "context": type(n.ctx).__name__}
                    for n in ast.walk(body) if isinstance(n, ast.Name) and n.id == name]
        accesses.sort(key=lambda x: (x["line"], x["context"]))
        reads = [row["line"] for row in accesses if row["context"] == "Load"]
        result[name] = {"all_name_occurrences": accesses, "last_load_line": max(reads) if reads else None}
    return {"function": function, "source": str(path), "variables": result}

lifetimes = [
    uses(R / "basis/binding.py", "bind", ["top_raw", "original_raw", "derived", "parent_raw", "composition", "shared", "saved", "child", "plan", "ending", "ending_inputs", "original_inputs", "source_lock", "current", "context", "native", "support", "before"]),
    uses(REVIEW / "source.py", "verify", ["raw", "saved_plan", "expected", "specs", "final", "factory", "factory_row", "supported", "partition", "ending", "end_parent", "report", "old_replay", "replayed", "receipts", "before"]),
]
out = ROOT / "source-review-v1"
out.mkdir()
report = {
    "schema": "heptatorch.independent-json-equality.saved-source-review.v1",
    "status": "PASS_EXISTING_PROFILE_AND_SOURCE_READ_ONLY",
    "binding_native_or_torch_executed": False,
    "source_inputs": records,
    "profiler_entry_count": len(entries),
    "target_same_code_objects": selected,
    "all_callers_of_target_same": calls,
    "all_same_groups": groups,
    "global_json_dumps": dumps,
    "source_variable_reads": lifetimes,
    "scope": [
        "Timing observations belong to original single-bind profiler6178, not an unprofiled wall-time prediction.",
        "Last Name-load locations are source observations, not permission to discard referenced return values.",
        "Suggested deletion points are only after existing successful checks, with original read/exception order unchanged.",
        "No parser cache, hook, consumer, original96 comparison or four-bind population was changed.",
    ],
}
encoded = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
(out / "report.json").write_bytes(encoded)
assert (out / "report.json").read_bytes() == encoded
print(json.dumps({"status": report["status"], "report_bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest(),
                  "same_total_calls": sum(e["callcount"] for e in selected),
                  "same_total_seconds": sum(e["totaltime"] for e in selected),
                  "last_loads": [{key: value["last_load_line"] for key, value in row["variables"].items()} for row in lifetimes]}))
