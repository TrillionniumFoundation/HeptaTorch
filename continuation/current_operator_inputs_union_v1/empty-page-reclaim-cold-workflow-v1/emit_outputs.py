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

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/"


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def emit_priority(E, directory, roles, output, priority):
    assert type(priority) is tuple and len(set(priority)) == len(priority)
    assert all(role in {name for name, _ in roles} for role in priority)
    priority_order = {role: index for index, role in enumerate(priority)}
    entries=[]
    for role,name in roles:
        path=directory/name
        if not path.exists() and not path.is_symlink():
            line=E.packet("MISSING",dict(role=role,path=str(path),complete_file_retained=False))
            entries.append(dict(role=role,mode="missing",fact=None,index=line,complete=None,selected=line))
            continue
        raw,fact=E.read_complete(path)
        index=E.packet("INDEX_ONLY",dict(role=role,fact=fact,
            complete_local_file_retained=True,complete_file_read=True,partial_payload_emitted=False,
            reason="complete file retained; full console payload exceeds the available bounded budget",
            console_bytes_limit=E.LIMIT))
        complete=None
        if raw is not None:
            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
            lines=[E.packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]
            for ordinal,part in enumerate(parts):
                lines.append(E.packet("PART",dict(role=role,index=ordinal,bytes=len(part),
                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))
            complete=b"".join(lines)
        entries.append(dict(role=role,mode="index-only",fact=fact,index=index,
                            complete=complete,selected=index))
    used=sum(len(row["index"]) for row in entries)
    assert used<=E.LIMIT
    # Reserve every full index, then select complete diagnostic originals before size-ranked peers.
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(0 if row["role"] in priority_order else 1,
                          priority_order.get(row["role"], 0),
                          len(row["complete"])-len(row["index"]), row["role"]))
    for row in candidates:
        extra=len(row["complete"])-len(row["index"])
        if used+extra<=E.LIMIT:
            used+=extra
            row["mode"]="complete"
            row["selected"]=row["complete"]
    actual=0
    for row in entries:
        actual+=len(row["selected"])
        assert actual<=E.LIMIT
        assert output.write(row["selected"])==len(row["selected"])
    output.flush()
    assert actual==used
    return dict(schema="heptatorch.public4019-reductions.bounded-full-file-console-index.v1",
        status="COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE",console_bytes_limit=E.LIMIT,
        actual_console_bytes=actual,partial_JSON_payload_emitted=False,
        entries=[dict(role=row["role"],mode=row["mode"],complete_file_fact=row["fact"])
                 for row in entries])

def priority_source_controls(E, scope):
    directory = scope / "emitter-priority-source-controls"
    assert not directory.exists() and not directory.is_symlink()
    directory.mkdir(mode=0o700)
    roles = (("priority-original-report", "priority.json"),
             ("small-a", "small-a.json"), ("small-b", "small-b.json"),
             ("small-c", "small-c.json"))
    data = {"priority-original-report": b"p" * (1 << 20),
            "small-a": b"a" * 450000, "small-b": b"b" * 450000,
            "small-c": b"c" * 450000}
    for role, name in roles:
        E.save(directory / name, data[role])
    legacy_stream, priority_stream = io.BytesIO(), io.BytesIO()
    legacy = E.emit_complete_or_index(directory, roles, legacy_stream)
    current = emit_priority(E, directory, roles, priority_stream, ("priority-original-report",))
    assert legacy["entries"][0]["mode"] == "index-only"
    assert current["entries"][0]["mode"] == "complete"
    controls = [dict(id="legacy-size-order-loses-large-original", passed=True),
                dict(id="complete-original-has-explicit-budget-priority", passed=True)]
    for name, raw, receipt in (("legacy", legacy_stream.getvalue(), legacy),
                               ("priority", priority_stream.getvalue(), current)):
        assert len(raw) == receipt["actual_console_bytes"] <= E.LIMIT
        assert receipt["partial_JSON_payload_emitted"] is False
        assert [row["role"] for row in receipt["entries"]] == [row[0] for row in roles]
        selected, complete, parts = [], {}, {}
        for line in raw.splitlines():
            kind, payload = line.split(b" ", 1)
            value = json.loads(payload)
            role = value["role"]
            if kind == b"OWNED_LEAF-PART":
                parts.setdefault(role, []).append(value)
            else:
                assert kind in (b"OWNED_LEAF-COMPLETE", b"OWNED_LEAF-INDEX_ONLY")
                selected.append(role)
                if kind == b"OWNED_LEAF-COMPLETE":
                    complete[role] = value
                else:
                    assert value["fact"]["identity"] == identity(data[role])
                    assert value["partial_payload_emitted"] is False
        assert selected == [row[0] for row in roles]
        for role, header in complete.items():
            records = parts.get(role, [])
            assert len(records) == header["parts"]
            recovered = []
            for ordinal, part in enumerate(records):
                chunk = base64.b64decode(part["base64"], validate=True)
                assert part["index"] == ordinal and part["bytes"] == len(chunk)
                assert part["sha256"] == hashlib.sha256(chunk).hexdigest()
                recovered.append(chunk)
            whole = b"".join(recovered)
            assert whole == data[role] and identity(whole) == header["identity"]
        if name == "priority":
            assert "priority-original-report" in complete
        controls.append(dict(id=name + "-whole-parts-all-indexes-order-and-budget", passed=True))
    for name, priority in (("duplicate-priority", ("small-a", "small-a")),
                           ("unknown-priority", ("not-a-role",))):
        try:
            emit_priority(E, directory, roles, io.BytesIO(), priority)
        except AssertionError:
            controls.append(dict(id=name, passed=True, expected_rejection=True))
        else:
            raise AssertionError(name + " accepted")
    assert len(controls) == 6
    result = dict(schema="heptatorch.operator-union.emitter-priority-source-controls.v1",
        status="PASS_COMPLETE_FILE_PRIORITY_AND_SHARED_BUDGET_SOURCE_CONTROLS",
        total=6, controls=controls, legacy=legacy, current=current,
        actual_CPython_SOURCE=True, actual_HIA_compilation=False,
        actual_native_application_executed=False, actual_Torch=False,
        numeric_qualification=False, full_PyTorch_qualification=False)
    body = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    pin = E.save(directory / "report.json", body)
    assert E.read_complete(directory / "report.json")[0] == body
    return dict(report=pin, value=result)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    assert os.environ["GITHUB_JOB"] == "operator-inputs-union-cold"
    assert __debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root, scope, ip = Path(a.repository), Path(a.scope), Path(a.input)
    for p in (root, scope):
        assert p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
        assert not any(x.is_symlink() for x in (p, *p.parents))
    assert ip == root / PREFIX / "workflow-input.json"
    raw = ip.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == a.input_sha256
    W = json.loads(raw)
    assert W["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.cold-workflow-input.v1"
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
    priority_controls = priority_source_controls(E, scope)
    roles = W["console"]["roles"]
    assert type(roles) is list and len(roles) == 69
    assert all(type(row) is list and len(row) == 2 and all(type(v) is str for v in row) for row in roles)
    assert len({role for role, name in roles}) == len({name for role, name in roles}) == len(roles)
    assert W["console"]["one_shared_budget_bytes"] == E.LIMIT
    captured = io.BytesIO()
    priority = tuple(["experimental-source-summary","experimental-source-failure","experimental-source-run-stderr","experimental-source-read-stderr","workflow-summary","cold-qualification-summary","workflow-stderr","core-source-stderr","core-read-stderr","cold-process-stderr","cold-a-supervisor-stderr","cold-b-supervisor-stderr","cold-report","staged-apply-report","staged-read-report","union-failure-report","original-operator-failure","core-source-report"])
    assert W["console"]["complete_payload_priority_roles"] == list(priority)
    receipt = emit_priority(E, scope, tuple(roles), captured, priority)
    complete = captured.getvalue()
    assert len(complete) == receipt["actual_console_bytes"] <= E.LIMIT
    assert receipt["partial_JSON_payload_emitted"] is False
    console = E.save(scope / "complete-framed-console.txt", complete)
    assert E.read_complete(scope / "complete-framed-console.txt")[0] == complete
    receipt["complete_saved_console"] = console
    receipt["one_shared_console_budget_bytes"] = E.LIMIT
    receipt["execution_mode"] = "parent-source-experimental-source-and-cold-only"
    receipt["all_unemitted_original_files_retained_in_artifact"] = True
    receipt["complete_payload_priority_roles"] = list(priority)
    receipt["complete_priority_source_controls"] = priority_controls
    E.save(scope / "emission-index.json",
           (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    assert sys.stdout.buffer.write(complete) == len(complete)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
