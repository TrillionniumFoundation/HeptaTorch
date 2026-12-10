#!/usr/bin/env python3
"""Verify preserved numerical gates against the complete frozen v3 failure archive."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tarfile

def sha(raw): return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
    evidence = Path(__file__).resolve().parent
    current = evidence.parent
    archive = evidence / "development-failures-v3-v4.tar.xz"
    manifest = evidence / "development-failures-v3-v4.json"
    assert sha(archive.read_bytes()) == "8f0fbbf15641a9c16f45397222221657de22fd853d9f0df729c3a80776d6af4e"
    assert sha(manifest.read_bytes()) == "5b848414fa83f737ea92dee1e96b6f82ec8860249c3e9fc7e8c99c09039c809a"
    rows = json.loads(manifest.read_bytes())["members"]
    frozen = {}
    with tarfile.open(archive, "r:xz") as stream:
        members = stream.getmembers()
        assert len(members) == len(rows) == 44 and {m.name for m in members} == set(rows)
        for member in members:
            assert member.isfile() and member.mode == 0o644
            raw = stream.extractfile(member).read()
            assert len(raw) == rows[member.name]["bytes"] and sha(raw) == rows[member.name]["sha256"]
            frozen[member.name] = raw
    old_bytes = lambda name: frozen["retained-merge-failure-v3/" + name]
    old = lambda name: old_bytes(name).decode()
    new = lambda name: (current / name).read_text()
    assert new("qualify_main.py") == old("qualify_main.py").replace("1033", "1036").replace(
        '"tanhshrink-lifecycle",0,20', '"tanhshrink-lifecycle",0,23')
    assert new("read_record.py") == old("read_record.py").replace("1033", "1036").replace(
        'report["lifecycle_cases"] == 20', 'report["lifecycle_cases"] == 23').replace(
        '(149, "tanhshrink-lifecycle", "lifecycle-native", 20)',
        '(149, "tanhshrink-lifecycle", "lifecycle-native", 23)')
    probe_bytes = (evidence / "direct_leaf_twice.py").read_bytes()
    assert sha(probe_bytes) == "b5d5e288d9e3f20e02f80ae85f14c6383b1aafc36210320f8d1d764737680b8a"
    probe = probe_bytes.decode()
    direct = probe[probe.index("def exercise("):probe.index("\ndef main():")]
    direct = direct.replace("def exercise(torch, state, native, counters):",
        "def direct_leaf_twice(torch, native, ctx):\n    state, counters = _state, _counters")
    needle = '    dump(output / "lifecycle.json", results)\n    return results'
    expected = old("controls.py").replace(needle,
        '    results.extend(direct_leaf_twice(torch, native, ctx))\n'
        '    need(len(results) == 23, "all original20 plus three direct-leaf repeated-backward controls")\n'
        + needle).replace("\ndef forward_resource(", "\n" + direct + "\n\ndef forward_resource(")
    assert new("controls.py") == expected
    for name in ("cases.py", "oracle-contract.json"):
        assert old_bytes(name) == (current / name).read_bytes()
    records = {}
    for name in ("qualify_main.py", "read_record.py", "controls.py", "cases.py", "oracle-contract.json"):
        records[name] = dict(original_sha256=sha(old_bytes(name)),
                             current_sha256=sha((current / name).read_bytes()))
    report = dict(schema="heptatorch.tanhshrink-f32.gate-preservation-v5.v1",
        status="PASS_SOURCE_GATE_PRESERVATION_ONLY", files=records,
        frozen_archive_sha256=sha(archive.read_bytes()), frozen_archive_members=44,
        original2376_inputs_unchanged=True, original_comparisons_unchanged=True,
        original20_lifecycle_controls_unchanged=True, additional_direct_leaf_cases=3,
        readback_predicates_unchanged_except_declared_function_and_case_counts=True,
        direct_leaf_supplement_sha256=sha(probe_bytes),
        native_or_Torch_executed=False, numerical_qualification_transferred=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], original_cases=2376,
                         original_lifecycle_controls=20, added_controls=3)))

if __name__ == "__main__":
    main()
