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

PREFIX = "continuation/joint_verifier_profile_v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())



def priority_controls(E, scope):
    directory = scope / "profile-priority-emitter-source"
    directory.mkdir(mode=0o700)
    bulk = E.save(directory / "other.json", b'{"other":"' + b"o" * 800000 + b'"}\n')
    statistics = E.save(directory / "stats.json", b'{"stats":"' + b"s" * 900000 + b'"}\n')
    summary = E.save(directory / "summary.json", b'{"summary":"' + b"m" * 400000 + b'"}\n')
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(directory, (
        ("original-bulk", "other.json"), ("profile-statistics", "stats.json"),
        ("profile-child-summary", "summary.json")), captured)
    complete = captured.getvalue()
    assert len(complete) == receipt["actual_console_bytes"] <= E.LIMIT
    assert [row["mode"] for row in receipt["entries"]] == ["index-only", "complete", "complete"]
    assert [row["complete_file_fact"] for row in receipt["entries"]] == [bulk, statistics, summary]
    assert E.read_complete(directory / "other.json")[1] == bulk
    assert E.read_complete(directory / "stats.json")[1] == statistics
    assert E.read_complete(directory / "summary.json")[1] == summary
    E.save(directory / "captured-console.txt", complete)
    E.save(directory / "report.json", (json.dumps({
        "schema": "heptatorch.joint-verifier-profile.priority-source.v1",
        "status": "PASS_COMPLETE_PROFILE_PRIORITY_ONLY", "actual_CPython_SOURCE": True,
        "actual_HIA": False, "actual_Torch": False, "native_qualification": False,
        "complete_original_receipt": receipt, "all_original_file_bytes_unchanged": True,
        "one_console_limit_bytes": E.LIMIT}, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == "joint-source"
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.joint-verifier-profile.workflow-input.v1"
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
    after = 'key=lambda row:(0 if row["role"] in ("profile-child-summary","profile-workflow-summary") else 1 if row["role"] == "profile-statistics" else 2,len(row["complete"])-len(row["index"]),row["role"])'
    assert original.count(before) == 1 and after not in original
    derived = original.replace(before, after, 1)
    assert derived.replace(after, before, 1) == original
    exec(compile(derived, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    priority_controls(E, scope)
    roles = W["console"]["roles"]
    assert type(roles) is list and len(roles) == 35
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
    receipt["execution_mode"] = "source"
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
