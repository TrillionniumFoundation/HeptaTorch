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

PREFIX = "continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def priority_controls(E,scope):
    directory=scope/"priority-emitter-controls"
    directory.mkdir(mode=0o700)
    fixtures=(("nonpriority","bulk.json",800000,b"a"),
              ("private-process-identity-diagnostic","diagnostic.json",900000,b"b"),
              ("private-complete-reference-inputs","receipt.json",400000,b"c"))
    facts={}
    for role,name,size,byte in fixtures:
        facts[role]=E.save(directory/name,b'{"payload":"'+byte*size+b'"}\n')
    captured=io.BytesIO()
    receipt=E.emit_complete_or_index(directory,tuple((role,name) for role,name,unused,byte in fixtures),captured)
    body=captured.getvalue()
    assert len(body)==receipt["actual_console_bytes"]<=E.LIMIT
    assert [row["mode"] for row in receipt["entries"]]==["index-only","complete","complete"]
    for row in receipt["entries"]:
        assert row["complete_file_fact"]==facts[row["role"]]
    restored={}
    for line in body.splitlines():
        label,raw=line.split(b" ",1)
        value=json.loads(raw)
        if label==(E.PREFIX+"-PART").encode():
            role=value["role"]
            restored.setdefault(role,[])
            assert value["index"]==len(restored[role])
            part=E.base64.b64decode(value["base64"],validate=True)
            assert len(part)==value["bytes"] and hashlib.sha256(part).hexdigest()==value["sha256"]
            restored[role].append(part)
    for role,name,unused,byte in fixtures[1:]:
        complete,fact=E.read_complete(directory/name)
        assert b"".join(restored[role])==complete and fact==facts[role]
    console=E.save(directory/"captured-console.txt",body)
    result=dict(schema="heptatorch.bool-clone.private-identity.priority-emitter-source.v1",
                status="PASS_COMPLETE_TWO_PRIORITY_ORIGINALS_WITH_ORIGINAL_BUDGET",
                actual_CPython=True,actual_file_IO=True,actual_HIA=False,actual_Torch=False,
                complete_original_receipt=receipt,complete_captured_console=console,
                both_priority_payloads_fully_reconstructed=True,console_bytes_limit=E.LIMIT,
                partial_JSON_payload_emitted=False,qualification=False)
    E.save(directory/"report.json",(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == "dtype-preserve-layout-native"
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.dtype-preserve-layout.native-workflow-input.v1"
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
    original=raw.decode("utf-8","strict")
    complete_edits=json.loads("[{\"before\":\"key=lambda row:(len(row[\\\"complete\\\"])-len(row[\\\"index\\\"]),row[\\\"role\\\"])\",\"after\":\"key=lambda row:(0 if row[\\\"role\\\"]==\\\"private-process-identity-diagnostic\\\" else 1 if row[\\\"role\\\"]==\\\"private-complete-reference-inputs\\\" else 2 if row[\\\"role\\\"]==\\\"python-compile-report\\\" else 3,len(row[\\\"complete\\\"])-len(row[\\\"index\\\"]),row[\\\"role\\\"])\"},{\"before\":\"    actual=0\\n\",\"after\":\"    priority_used=sum(len(row[\\\"index\\\"]) for row in entries)\\n    for role in (\\\"private-process-identity-diagnostic\\\",\\\"private-complete-reference-inputs\\\",\\\"python-compile-report\\\"):\\n        for row in entries:\\n            if row[\\\"role\\\"]==role and row[\\\"complete\\\"] is not None:\\n                extra=len(row[\\\"complete\\\"])-len(row[\\\"index\\\"])\\n                if priority_used+extra<=LIMIT:\\n                    assert row[\\\"mode\\\"]==\\\"complete\\\"\\n                    priority_used+=extra\\n    actual=0\\n\"}]")
    derived=original
    for edit in complete_edits:
        assert derived.count(edit["before"])==1
        derived=derived.replace(edit["before"],edit["after"],1)
    reverse=derived
    for edit in reversed(complete_edits):
        assert reverse.count(edit["after"])==1
        reverse=reverse.replace(edit["after"],edit["before"],1)
    assert reverse==original
    exec(compile(derived, str(path), "exec", dont_inherit=True, optimize=0), E.__dict__)
    assert E.LIMIT == 2 * 1024 * 1024
    E.read_complete(ip)
    E.controls(scope)
    priority_controls(E,scope)
    roles = W["console"]["roles"]
    assert type(roles) is list and len(roles) == 435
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
    receipt["complete_emitter_source_derivation"]=dict(original=pin,
        derived_identity=identity(derived.encode("utf-8")),complete_literal_edits=complete_edits)
    receipt["one_shared_console_budget_bytes"] = E.LIMIT
    receipt["execution_mode"] = "three-cold-images-and-two-candidate-public-dtype168-with-metadata-owner-runs"
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
