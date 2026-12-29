#!/usr/bin/env python3
"""Freeze exact-byte transport requests for an already completed population."""
import argparse, hashlib, json, os, resource, signal, stat, sys, time
from pathlib import Path
def need(v, m):
    if not v: raise AssertionError(m)
def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def ident(e):
    return {k: e[k] for k in ("bytes", "sha256")}
def unique(pairs):
    d = {}
    for k, v in pairs:
        need(k not in d, "duplicate JSON key")
        d[k] = v
    return d
def parse(b):
    return json.loads(b, object_pairs_hook=unique)
def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def main():
    p = argparse.ArgumentParser(); p.add_argument("--request", required=True, type=Path); a = p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    signal.alarm(60); started = time.monotonic(); watched = {}
    def audit(event, args):
        if event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("no child process or network")
    sys.addaudithook(audit)
    def read(path, expected=None):
        path = str(path)
        need(all(not p.is_symlink() for p in (Path(path), *Path(path).parents)), "no input symlink")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            x = os.fstat(fd); need(stat.S_ISREG(x.st_mode) and x.st_nlink == 1 and x.st_size <= 33554432, "bounded single regular file")
            with os.fdopen(fd, "rb", closefd=False) as f: b = f.read()
            y = os.fstat(fd)
            need((x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns) == (y.st_dev, y.st_ino, y.st_size, y.st_mtime_ns, y.st_ctime_ns), "stable complete input")
        finally: os.close(fd)
        row = {"path": path, **pin(b)}
        need(expected is None or pin(b) == ident(expected), "exact expected input")
        need(path not in watched or watched[path] == row, "unchanged repeated input")
        watched[path] = row
        return b, row
    raw, request_row = read(a.request); q = parse(raw)
    need(q["schema"] == "r47.page-cursor.existing-population-envelope-preparation.v1", "preparation schema")
    own, _ = read(q["controller"]["path"], q["controller"]); need(own == Path(__file__).read_bytes(), "executing whole controller")
    preq_raw, _ = read(q["population_request"]["path"], q["population_request"]); preq = parse(preq_raw)
    need(preq["population"] == "source" and preq["client_kind"] == q["client_kind"] and len(preq["case_ids"]) == 257, "complete original population")
    need(preq["source_index"] == q["source_index"] and preq["native"] == q["native"], "exact current endpoint")
    root = Path(preq["output"]); report_raw, report_row = read(root / "REPORT.json"); r = parse(report_raw)
    need(r["status"] == "PASS_COMPLETE_ORIGINAL_COMPLEX32_POPULATION" and r["observed"] == r["matched"] == 257 and r["mismatched"] == 0, "completed original257 PASS")
    for k in ("client_kind", "case_ids", "population", "source_index", "native", "cold_report"):
        need(r[k] == preq[k], "same frozen population " + k)
    need(r["complete_SOURCE_admission"] is None and r["full3043_qualification"] is False, "exact qualification scope")
    need(len(r["batches"]) == 5 and len(r["actual_children"]) == 10, "original sessions retained")
    need(r["native_budget"]["wall_limit_seconds"] == 1200 and r["native_budget"]["memory_max_bytes"] == 4294967296, "original execution budget")
    read(q["envelope_controller"]["path"], q["envelope_controller"])
    inputs = [{"name": "REPORT.json", **report_row}]
    for name in ("DIFFERENCES.json", "OBSERVATIONS.json", "EVIDENCE.json", "AUTOGRAD_OWNER_CHECKPOINTS.json", "ORIGINAL_FUNCTION_CUSTODY.json"):
        row = r["artifacts"][name]
        need(Path(row["path"]) == root / name, "original indexed artifact")
        value, actual = read(row["path"], row)
        need(len(value) <= 16777216, "original single-file envelope bound")
        inputs.append({"name": name, **actual})
        if name == "DIFFERENCES.json": need(parse(value) == [], "complete differences empty")
    artifact_request, _ = read(root / "REQUEST.json", r["artifacts"]["REQUEST.json"])
    need(artifact_request == preq_raw, "whole actual request bytes")
    need(sum(x["bytes"] for x in inputs) <= 33554432, "original total envelope bound")
    for path, row in list(watched.items()): read(path, row)
    out = Path(q["output"])
    need(out.is_absolute() and all(not p.is_symlink() for p in (out, *out.parents)), "plain create-only output")
    out.mkdir(parents=True, exist_ok=False)
    def put(name, data):
        b = data if isinstance(data, bytes) else enc(data); path = out / name
        with path.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
        need(path.read_bytes() == b, "whole output readback")
        return {"path": str(path), **pin(b)}
    put("REQUEST.json", raw)
    envelope_request = {"controller": q["envelope_controller"], "inputs": inputs, "output": q["envelope_output"]}
    ep = put("ENVELOPE_REQUEST.json", envelope_request)
    report = {"schema": q["schema"], "status": "PASS_EXISTING_POPULATION_ENVELOPE_REQUEST_ONLY", "client_kind": q["client_kind"],
              "population_request": q["population_request"], "population_report": report_row, "envelope_request": ep, "inputs": inputs,
              "elapsed_seconds": time.monotonic() - started, "watched_inputs": list(watched.values()), "all_inputs_unchanged": True,
              "native_executed": False, "envelopes_created": False, "complete_SOURCE_admission": None, "full3043_qualification": False}
    rp = put("REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": rp, "envelope_request": ep, "population_report": report_row}), flush=True)
    return 0
if __name__ == "__main__": raise SystemExit(main())
