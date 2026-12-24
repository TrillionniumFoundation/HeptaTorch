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

PREFIX = "continuation/i64_heaviside_v1/native-workflow-v1/"
ROLE_COUNTS = {"source":29,"native":181}


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    ap.add_argument("--mode", choices=("source", "native"), required=True)
    a = ap.parse_args()
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.i64-heaviside.workflow-input.v1"
    assert os.environ["GITHUB_JOB"] == W["execution"][a.mode]["job"]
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
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    roles = W["console"]["roles"][a.mode]
    assert type(roles) is list and len(roles) == ROLE_COUNTS[a.mode]
    assert W["console"]["role_counts"] == ROLE_COUNTS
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
    receipt["execution_mode"] = a.mode
    receipt["declared_complete_role_count"] = ROLE_COUNTS[a.mode]
    receipt["original_cases"] = 50 if a.mode == "native" else 0
    receipt["new_heaviside_cases"] = 52 if a.mode == "native" else 0
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
