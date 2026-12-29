#!/usr/bin/env python3
"""Bind an explicit C32 rank-N transport probe to a fresh complete110 copy."""
import argparse
import ast
import hashlib
import json
from pathlib import Path


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)
    assert path.read_bytes() == raw
    return {"path": str(path), **pin(raw)}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-index", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    ixraw = a.source_index.read_bytes()
    assert pin(ixraw)["sha256"] == "92dc75644bf19746563a2ea2dc49db66f9481c3e7cbd99cb5f0ca4b64f2d5cc1"
    original = json.loads(ixraw)
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    ix = {**original, "schema": "r47.complex32-native-integration.rankn-client-probe.v1",
          "parent_index": {"path": str(a.source_index), **pin(ixraw)},
          "highrank_C32_qualification": None}
    changes = []
    for group, directory, count in (("source82", "source82", 82), ("client14", "client14", 14), ("canonical_client14", "canonical-client14", 14)):
        assert len(original[group]) == count
        ix[group] = {}
        for name, row in original[group].items():
            raw = Path(row["path"]).read_bytes()
            assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
            if group != "source82" and name == "heptatorch/_rankn.py":
                old = raw
                before = b"    if requires_grad and dtype.value not in (0, 4, 5, 6):\n"
                after = b"    if requires_grad and dtype.value not in (0, 4, 5, 6, 13):\n"
                assert raw.count(before) == 1
                raw = raw.replace(before, after, 1)
                assert raw.replace(after, before, 1) == old
                ast.parse(raw)
                changes.append({"group": group, "member": name, "before": pin(old), "after": pin(raw),
                                "whole_before_utf8": old.decode(), "whole_after_utf8": raw.decode()})
            ix[group][name] = put(out / "candidate" / directory / name, raw)
    assert len(changes) == 2
    ip = put(out / "STATIC_SOURCE_INDEX.json", enc(ix))
    put(out / "WHOLE_CLIENT_INVERSE.json", enc(changes))
    report = {"status": "PASS_COMPLETE110_C32_RANKN_CLIENT_PROBE_ASSEMBLY_ONLY", "source_index": ip,
              "changed_clients": [{k: r[k] for k in ("group", "member", "before", "after")} for r in changes],
              "native_rebuild_required": False, "source82_unchanged": True, "highrank_C32_qualification": None}
    put(out / "REPORT.json", enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
