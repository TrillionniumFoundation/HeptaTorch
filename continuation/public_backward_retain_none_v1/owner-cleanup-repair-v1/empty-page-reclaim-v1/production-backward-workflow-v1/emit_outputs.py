#!/usr/bin/env python3
"""Save one complete bounded framed transcript, then emit it once after stop."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def priority_controls(E, scope):
    """Actual bounded emitter and whole-file reconstruction, not native execution."""
    out = scope / "owner-priority-emitter-controls"
    out.mkdir(mode=0o700, exist_ok=False)
    roles = (("ordinary-competing", "ordinary.json"),
             ("native-a-before-failure", "first-failure.json"),
             ("native-a-after-failure", "second-failure.json"))
    bodies = ((b'{"payload":"' + b"c" * 800000 + b'"}\n'),
              (b'{"payload":"' + b"a" * 900000 + b'"}\n'),
              (b'{"payload":"' + b"b" * 400000 + b'"}\n'))
    facts = {role:E.save(out / name, body) for (role,name),body in zip(roles,bodies)}
    captured = io.BytesIO()
    receipt = E.emit_complete_or_index(out, roles, captured)
    rendered = captured.getvalue()
    assert len(rendered) == receipt["actual_console_bytes"] <= E.LIMIT
    assert [row["mode"] for row in receipt["entries"]] == ["index-only", "complete", "complete"]
    decoded = []
    for line in rendered.splitlines():
        label,body = line.split(b" ",1)
        decoded.append((label.decode("ascii"),json.loads(body)))
    restored = []
    for (role,name),original in zip(roles,bodies):
        assert E.read_complete(out / name) == (original,facts[role])
        if role == "ordinary-competing":
            rows = [value for label,value in decoded if value["role"] == role]
            assert len(rows) == 1 and rows[0]["fact"] == facts[role]
            assert rows[0]["complete_file_read"] is True and rows[0]["partial_payload_emitted"] is False
            continue
        headers = [value for label,value in decoded if label == E.PREFIX + "-COMPLETE" and value["role"] == role]
        parts = [value for label,value in decoded if label == E.PREFIX + "-PART" and value["role"] == role]
        assert len(headers) == 1 and headers[0]["identity"] == facts[role]["identity"]
        assert len(parts) == headers[0]["parts"]
        pieces = []
        for index,part in enumerate(parts):
            assert part["index"] == index
            piece = base64.b64decode(part["base64"],validate=True)
            assert len(piece) == part["bytes"] and hashlib.sha256(piece).hexdigest() == part["sha256"]
            pieces.append(piece)
        complete = b"".join(pieces)
        assert complete == original and identity(complete) == facts[role]["identity"]
        restored.append(dict(role=role,complete_identity=identity(complete),complete_PART_reassembly=True))
    assert len(restored) == 2
    result = dict(schema="heptatorch.public-backward-retain-none.owner-priority-emitter-controls.v1",
        status="PASS_COMPLETE_OWNER_FAILURE_PRIORITY_SOURCE_ONLY",
        actual_CPython=True,actual_file_IO=True,actual_HIA=False,actual_Torch=False,
        native_numeric_qualification=False,passed_controls=1,
        original_two_emitter_controls_unchanged=True,
        complete_priority_files=restored,complete_original_files=facts,
        original_nonpriority_file_retained_index_only=True,
        one_shared_console_budget_bytes=E.LIMIT,complete_actual_index=receipt,
        complete_console=E.save(out / "complete-console.txt",rendered))
    E.save(out / "report.json",(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    return result


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == "empty-page-backward"
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.empty-page-reclaim.backward-workflow-input.v1"
    own = W["programs"]["emit"]
    assert Path(__file__).absolute() == root / own["path"]
    assert identity(Path(__file__).read_bytes()) == {k: own[k] for k in ("blob_sha", "bytes", "sha256")}
    pin = W["programs"]["owner_priority_emitter"]
    path = root / pin["path"]
    raw = path.read_bytes()
    assert identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}
    assert pin["blob_sha"] == "d354abd9cdbcd5ad1f183e19ee983f8a17e8e052"
    E = types.ModuleType("_clone_original_bounded_emitter")
    E.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    priority = priority_controls(E, scope)
    assert priority["status"] == "PASS_COMPLETE_OWNER_FAILURE_PRIORITY_SOURCE_ONLY"
    roles = W["console"]["roles"]
    assert type(roles) is list and len(roles) == 187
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
    receipt["execution_mode"] = "actual-experimental-empty-page-backward-two-cold-fixed-Torch28-46"
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
