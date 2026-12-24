#!/usr/bin/env python3
"""Save one complete bounded framed transcript, then emit it once after stop."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/i64_incremental_native_v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--mode", choices=("source", "native"), required=True)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == ("i64-source" if a.mode == "source" else "i64-native")
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.i64-incremental.actual-workflow-input.v1"
    own = W["programs"]["emit"]
    assert Path(__file__).absolute() == root / own["path"]
    assert identity(Path(__file__).read_bytes()) == {k: own[k] for k in ("blob_sha", "bytes", "sha256")}
    pin = W["programs"]["original_emitter"]
    path = root / pin["path"]
    raw = path.read_bytes()
    assert identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}
    assert pin["blob_sha"] == "d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433"
    E = types.ModuleType("_i64_original_bounded_emitter")
    E.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    roles = [
        ("workflow-summary", "workflow-summary.json"),
        ("workflow-report", "workflow-report.json"),
        ("complete-stopped-readback", "complete-stopped-readback.json"),
        ("complete-source-readback", "complete-source-readback.json"),
        ("same-job-current-context", "current-job.json"),
        ("exact-five-function-and-client14-source", "repair/REPORT.json"),
        ("actual-reference-interface-SOURCE", "reference-source/report.json"),
        ("actual-recovery", "recovered/report.json"),
        ("actual-recovery-summary", "recovered/summary.json"),
        ("actual-recovery-invocation", "recovered/invocation.json"),
        ("workflow-stdout", "workflow.stdout"),
        ("workflow-stderr", "workflow.stderr"),
        ("workflow-exit", "workflow.exit"),
        ("emitter-source-controls", "emitter-source-controls/report.json"),
        ("original-restore-report", "recovered/original-restore/REPORT.json"),
    ]
    phases = [("recovery-outer", "recovery-process"),
              ("application-outer", "apply-process"),
              ("reference-SOURCE-outer", "reference-source-process"),
              ("original-restore", "recovered/restore-process")]
    if a.mode == "native":
        roles.extend([
            ("two-cold-controller", "native/REPORT.json"),
            ("complete-cold-readback", "complete-cold-readback.json"),
            ("complete-reference-readback", "complete-reference-readback.json"),
            ("actual-fixed-reference-parent", "reference/reference-report.json"),
            ("actual-shift-reference", "reference/shift-reference.json"),
            ("actual-divrem-reference", "reference/divrem-reference.json"),
            ("original-reference-installation", "reference-preparation/evidence/pytorch-install.json"),
            ("original-reference-role-copies", "reference-preparation/evidence/original-role-copies.json"),
            ("original-private-preparation", "reference-preparation/evidence/private-preparation.json"),
            ("original-independent-private-preparation", "reference-preparation/independent-preparation/report.json"),
            ("original-private-SOURCE-controls", "reference-preparation/source-controls.json"),
        ])
        phases.extend([("cold-outer", "cold-process"),
                       ("reference-prepare-outer", "reference-preparation-process"),
                       ("actual-reference-outer", "reference-process")])
        for label in ("cold-a", "cold-b"):
            roles.append((label + "-complete-build", "native/" + label + "/native/build.json"))
            phases.append((label + "-supervisor", "native/" + label + "/supervisor"))
        for family in ("shift", "divrem", "public"):
            roles.append((family + "-native-bridge", "workers/" + family + "/bridge-report.json"))
            roles.append((family + "-native-report",
                          "workers/" + family + "/output/" + W["native_families"][family]["report_relative"]))
            phases.append((family + "-native-outer", "worker-processes/" + family))
        selections = ["shift-batch", "divrem-batch"] + [
            name + "-action-" + str(action)
            for name in ("boundary-zero-divisor", "boundary-min-negative-one", "boundary-mixed-sign")
            for action in (4, 5, 6)]
        assert len(selections) == 11
        for selection in selections:
            roles.append((selection + "-observation", "reference/" + selection + "/observation.json"))
            roles.append((selection + "-child", "reference/" + selection + "/output/report.json"))
            roles.append((selection + "-private-binding",
                          "reference/" + selection + "/output/private-reference-custody/binding.json"))
            phases.append((selection + "-original-process", "reference/" + selection + "/process"))
    for role, directory in phases:
        for suffix in ("json", "stdout", "stderr"):
            roles.append((role + "-" + suffix, directory + "/runner." + suffix))
    assert len(roles) == (27 if a.mode == "source" else 136)
    assert len({role for role, name in roles}) == len({name for role, name in roles}) == len(roles)
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(scope, tuple(roles), captured)
    complete = captured.getvalue()
    assert len(complete) == receipt["actual_console_bytes"] <= E.LIMIT
    assert receipt["partial_JSON_payload_emitted"] is False
    console = E.save(scope / "complete-framed-console.txt", complete)
    assert E.read_complete(scope / "complete-framed-console.txt")[0] == complete
    receipt["complete_saved_console"] = console
    receipt["one_shared_console_budget_bytes"] = E.LIMIT
    receipt["execution_mode"] = a.mode
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
