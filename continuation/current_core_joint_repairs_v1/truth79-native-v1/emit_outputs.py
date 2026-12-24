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

PREFIX = "continuation/current_core_joint_repairs_v1/truth79-native-v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())



def priority_controls(E, scope):
    directory = scope / "truth-priority-emitter-source"
    directory.mkdir(mode=0o700)
    first = E.save(directory / "earlier-noncase.json", b'{"old":"' + b"a" * 800000 + b'"}\n')
    second = E.save(directory / "original-case.json", b'{"case":"' + b"b" * 900000 + b'"}\n')
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(directory,
        (("noncase-bulk", "earlier-noncase.json"), ("truth-case-control", "original-case.json")), captured)
    body = captured.getvalue()
    assert len(body) == receipt["actual_console_bytes"] <= E.LIMIT
    assert [row["mode"] for row in receipt["entries"]] == ["index-only", "complete"]
    assert receipt["entries"][0]["complete_file_fact"] == first
    assert receipt["entries"][1]["complete_file_fact"] == second
    E.save(directory / "captured-console.txt", body)
    unchanged = (E.read_complete(directory / "earlier-noncase.json")[1] == first
                 and E.read_complete(directory / "original-case.json")[1] == second)
    assert unchanged
    E.save(directory / "report.json", (json.dumps({
        "schema": "heptatorch.joint-truth79.bounded-priority-source.v1",
        "status": "PASS_ORIGINAL_TRUTH_CASE_COMPLETE_PAYLOAD_PRIORITY_ONLY",
        "actual_CPython": True, "actual_file_IO": True, "actual_HIA": False,
        "console_bytes_limit": E.LIMIT, "complete_original_receipt": receipt,
        "original_inputs_unchanged": unchanged,
        "partial_JSON_payload_emitted": False}, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == "joint-cold"
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.current-core.joint-truth79.workflow-input.v1"
    own = W["programs"]["emit"]
    assert Path(__file__).absolute() == root / own["path"]
    assert identity(Path(__file__).read_bytes()) == {k: own[k] for k in ("blob_sha", "bytes", "sha256")}
    pin = W["programs"]["original_emitter"]
    path = root / pin["path"]
    raw = path.read_bytes()
    assert identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}
    assert pin["blob_sha"] == "d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433"
    E = types.ModuleType("_clone_original_bounded_emitter")
    E.__file__ = str(path)
    original = raw.decode("utf-8", "strict")
    before = 'key=lambda row:(len(row["complete"])-len(row["index"]),row["role"])'
    after = 'key=lambda row:(0 if row["role"] == "truth79-summary" else 1 if row["role"].startswith("truth-case-") else 2,len(row["complete"])-len(row["index"]),row["role"])'
    assert original.count(before) == 1 and after not in original
    derived = original.replace(before, after, 1)
    assert derived.replace(after, before, 1) == original
    exec(compile(derived, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    roles = W["console"]["roles"]
    assert type(roles) is list and len(roles) == W["console"]["role_count"]
    joint_pin = W["inputs"]["joint_workflow"]
    joint_raw = (root / joint_pin["path"]).read_bytes()
    assert identity(joint_raw) == {k: joint_pin[k] for k in ("blob_sha", "bytes", "sha256")}
    original_roles = json.loads(joint_raw)["console"]["roles"]
    original_names = {row[0] for row in original_roles}
    assert len(original_roles) == 32
    assert [row for row in roles if row[0] in original_names] == original_roles
    cases_pin = W["truth_cases"]
    cases_raw = (root / cases_pin["path"]).read_bytes()
    assert identity(cases_raw) == {k: cases_pin[k] for k in ("blob_sha", "bytes", "sha256")}
    expected_cases = [["truth-case-" + row["id"], "truth79/native/cases/" + row["id"] + "/result.json"]
                      for row in json.loads(cases_raw)["cases"]]
    assert len(expected_cases) == 79
    assert [row for row in roles if row[0].startswith("truth-case-")] == expected_cases
    priority_controls(E, scope)
    assert all(type(row) is list and len(row) == 2 and all(type(v) is str for v in row) for row in roles)
    assert len({role for role, name in roles}) == len({name for role, name in roles}) == len(roles)
    assert W["console"]["one_shared_budget_bytes"] == E.LIMIT
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(scope, tuple(roles), captured)
    complete = captured.getvalue()
    assert len(complete) == receipt["actual_console_bytes"] <= E.LIMIT
    assert receipt["partial_JSON_payload_emitted"] is False
    console = E.save(scope / "complete-framed-console.txt", complete)
    assert E.read_complete(scope / "complete-framed-console.txt")[0] == complete
    receipt["complete_saved_console"] = console
    receipt["one_shared_console_budget_bytes"] = E.LIMIT
    receipt["execution_mode"] = "same-job-joint-source-two-cold-and-original-truth79"
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
