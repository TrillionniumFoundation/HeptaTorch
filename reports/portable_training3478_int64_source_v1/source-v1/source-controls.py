#!/usr/bin/env python3
"""Finite real-source and explicitly synthetic boundary controls; no native or Torch."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--consumer", type=Path, required=True)
    p.add_argument("--parent-consumer", type=Path, required=True)
    p.add_argument("--producer", type=Path, required=True)
    p.add_argument("--parent-prepared", type=Path, required=True)
    p.add_argument("--expected-lock", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    def load(path, name):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), mod.__dict__)
        return mod
    C = load(a.consumer / "common.py", "e891_control_common")
    K, consumers = C.bootstrap(a.parent_consumer, a.expected_lock)
    S = load(a.consumer / "source.py", "e891_control_source")
    U = load(a.consumer / "support.py", "e891_control_support")
    rows = []
    def good(name, function):
        value = function()
        rows.append({"name": name, "status": "PASS_POSITIVE_SOURCE_OR_SYNTHETIC_CONTROL"})
        return value
    def bad(name, function):
        try:
            function()
        except (AssertionError, ValueError, KeyError, TypeError, FileNotFoundError) as error:
            rows.append({"name": name, "status": "PASS_REJECTED", "error": repr(error)})
            return
        raise AssertionError("accepted invalid control " + name)
    package, original_inputs = good("all18-complete-fixed-Git-bytes-modes-identities", lambda: C.module_inputs(K, a.producer, True))
    original_producer = good("all21-forward-and-inverse-producer-edits", lambda: C.producer_inverse(K, a.producer))
    before = (a.producer / "basis-compose.py").read_bytes()
    after = (a.producer / "compose.py").read_bytes()
    edits = original_producer["edits"]
    for label, mutate in (
        ("bool-offset", lambda r: r[0].update(offset=True)),
        ("off-by-one-offset", lambda r: r[0].update(offset=r[0]["offset"] + 1)),
        ("missing-edit", lambda r: r.pop()),
        ("reordered-edits", lambda r: r.reverse()),
        ("changed-predecessor", lambda r: r[0].update(old=r[0]["old"] + "x")),
        ("changed-successor", lambda r: r[0].update(new=r[0]["new"] + "x")),
    ):
        changed = copy.deepcopy(edits)
        mutate(changed)
        bad(label, lambda changed=changed: C.exact_inverse(K, before, after, changed))
    bad("extra-producer-byte", lambda: C.exact_inverse(K, before, after + b"\n", edits))
    bad("lost-predecessor-byte", lambda: C.exact_inverse(K, before[:-1], after, edits))
    old_support = a.parent_prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1/support-admission.py"
    original = old_support.read_bytes()
    derived, proof = good("support-only-SOURCE-change-all-original-functions-preserved", lambda: U.derive(K, original))
    bad("unfixed-old-support-body", lambda: U.derive(K, original + b"\n"))
    bad("support-successor-as-parent", lambda: U.derive(K, derived))
    good("support-exact-source-whole-inverse", lambda: C.exact_inverse(K, original, derived, proof["edits"]))
    tree = ast.parse(after)
    gate = next(n for n in tree.body if isinstance(n, ast.Try))
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    C.need(len(functions) == 13 and not any(n.name in ("main", "compose", "source_paths") for n in functions), "actual producer API has no callable main/output interface")
    rows.append({"name": "unchanged-producer-isolated-child-contract", "status": "PASS_POSITIVE_SOURCE_OR_SYNTHETIC_CONTROL"})
    scratch = a.output / "synthetic-output-view"
    scratch.mkdir()
    K.save(scratch / "x", b"complete synthetic bytes\n")
    view = S.OutputDirectory(K, scratch, {"x"})
    good("synthetic-exact-readback-output", lambda: (view / "x").write_bytes(b"complete synthetic bytes\n"))
    bad("synthetic-duplicate-output-consumption", lambda: (view / "x").write_bytes(b"complete synthetic bytes\n"))
    bad("synthetic-unlisted-output", lambda: view / "other")
    for label, name in (("traversal", "../x"), ("absolute", str(scratch / "x")), ("path-object", Path("x"))):
        bad("synthetic-" + label, lambda name=name: view / name)
    fresh = S.OutputDirectory(K, scratch, {"x"})
    bad("synthetic-wrong-whole-output", lambda: (fresh / "x").write_bytes(b"complete synthetic byte\n"))
    bad("synthetic-text-instead-of-bytes", lambda: (fresh / "x").write_bytes("complete synthetic bytes\n"))
    bad("synthetic-nonoriginal-mkdir-flags", lambda: (fresh / "x").parent.mkdir())
    # Explicit deterministic process-boundary simulations. No OS child is launched.
    real_popen, real_kill = C.subprocess.Popen, C.os.killpg
    request_argv = [sys.executable, "-I", "-S", "-B", "/synthetic/source-only.py"]
    class SimulatedChild:
        pid = 12345
        returncode = None
        def __init__(self, twice):
            self.calls, self.twice = 0, twice
        def communicate(self, timeout):
            self.calls += 1
            if self.calls == 1:
                raise subprocess.TimeoutExpired(request_argv, timeout, output=b"first stdout", stderr=b"first stderr")
            if self.twice:
                raise subprocess.TimeoutExpired(request_argv, timeout, output=b"first stdout plus final", stderr=b"first stderr plus final")
            self.returncode = -9
            return b"complete stdout", b"complete stderr"
        def poll(self):
            return self.returncode
    try:
        C.os.killpg = lambda pid, sig: None
        for twice in (False, True):
            C.subprocess.Popen = lambda *args, twice=twice, **kwargs: SimulatedChild(twice)
            where = a.output / ("synthetic-timeout-twice" if twice else "synthetic-timeout-cleaned")
            bad(where.name, lambda where=where: C.stage(K, request_argv, Path("/synthetic"), where))
            term = K.parse_json((where / "terminal.json").read_bytes())
            C.need(term["timed_out"] is True and term["kill_requested"] is True and term["kill_succeeded"] is True, "recorded synthetic timeout and cleanup request")
            if twice:
                C.need(term["exit_code"] is None and term["stdout_EOF"] is False and term["stderr_EOF"] is False and term["cleanup_completed"] is False, "unknown final exit and EOF remain unknown")
                C.need((where / "stdout").read_bytes() == b"first stdout plus final" and (where / "stderr").read_bytes() == b"first stderr plus final", "complete final available prefixes retained")
            else:
                C.need(term["exit_code"] == -9 and term["stdout_EOF"] is True and term["stderr_EOF"] is True and term["cleanup_completed"] is True, "known cleanup completion retained")
            C.need((where / "timeout-initial.stdout").read_bytes() == b"first stdout" and (where / "timeout-initial.stderr").read_bytes() == b"first stderr", "initial prefixes retained separately")
            rows.append({"name": where.name + "-full-original-stream-preservation", "status": "PASS_POSITIVE_SOURCE_OR_SYNTHETIC_CONTROL"})
    finally:
        C.subprocess.Popen, C.os.killpg = real_popen, real_kill
    C.immutable(K, original_inputs)
    _, ending = C.bootstrap(a.parent_consumer, a.expected_lock)
    C.need(K.same(consumers, ending), "all consumer inputs unchanged")
    result = {"schema": "heptatorch.e891.source-control.v1", "status": "PASS_FINITE_SOURCE_AND_EXPLICIT_SYNTHETIC_BOUNDARY_CONTROLS", "positive_controls": sum(r["status"] == "PASS_POSITIVE_SOURCE_OR_SYNTHETIC_CONTROL" for r in rows), "rejection_controls": sum(r["status"] == "PASS_REJECTED" for r in rows), "controls": rows, "complete_producer_inverse": original_producer, "complete_support_inverse": proof, "all18_fixed_inputs": original_inputs, "consumer_inputs": consumers, "source_program_executed_by_this_control": False, "full77_source_replay_executed_by_this_control": False, "OS_children_launched": 0, "native_executed": False, "Torch_executed": False, "full_argument_domain_qualification": False}
    K.save(a.output / "report.json", result)
    print(json.dumps({k: result[k] for k in ("status", "positive_controls", "rejection_controls", "OS_children_launched")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
