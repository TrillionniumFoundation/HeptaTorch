#!/usr/bin/env python3
"""Prepare new reference sources from the retained successful 60002 entry pattern."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIGIN = ROOT / "native_narrow60002_reference_actual_v1/recovered-v1/payload/frozen-sources"
DEST = HERE / "package/repository"
OLD_PACKAGE = "tests/rankn_narrow_copy60002_v1"
PACKAGE = "tests/rankn_select_backward60003_v2_reference"
OLD_CI = "tools/ci/narrow_copy60002_reference_v1"
CI = "tools/ci/select_backward60003_reference_v1"


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def adapt(text):
    for before, after in ((OLD_PACKAGE, PACKAGE), (OLD_CI, CI),
        ("narrow-copy60002", "select-backward60003"),
        ("narrow_copy60002", "select_backward60003"),
        ("narrow60002", "select60003"), ("NARROW_COPY72", "SELECT_BACKWARD72"),
        ("narrow_copy72", "select_backward72"), ("actual-torch-narrow-copy", "actual-torch-select-backward")):
        text = text.replace(before, after)
    return text


def main():
    assert not DEST.exists()
    DEST.mkdir(parents=True)
    contract = json.loads((ORIGIN / OLD_CI / "source-lock.json").read_text())
    provenance = {}
    for relative, wanted in contract["files"].items():
        raw = (ORIGIN / relative).read_bytes()
        assert fact(raw) == wanted, relative
        if relative.startswith(OLD_PACKAGE + "/") or relative.startswith(OLD_CI + "/"):
            if relative.endswith("source-lock.json"):
                continue
            new_relative = relative.replace(OLD_PACKAGE, PACKAGE).replace(OLD_CI, CI)
            data = adapt(raw.decode()).encode()
            kind = "operation-specific successor; reviewed edits follow"
        else:
            new_relative, data = relative, raw
            kind = "unchanged original reference custody dependency"
        path = DEST / new_relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        provenance[new_relative] = dict(origin_path=relative, origin=fact(raw), disposition=kind)
    workflow = ORIGIN / ".github/workflows/narrow-copy60002-reference.yml"
    new_workflow = DEST / ".github/workflows/select-backward60003-reference.yml"
    new_workflow.parent.mkdir(parents=True)
    new_workflow.write_text(adapt(workflow.read_text()))
    provenance[str(new_workflow.relative_to(DEST))] = dict(origin_path=str(workflow.relative_to(ORIGIN)),
        origin=fact(workflow.read_bytes()), disposition="reference-only workflow successor; manual trigger")
    cases = ROOT / "native_select_backward60003_v2a/qualification/cases.py"
    (DEST / PACKAGE / "cases.py").write_bytes(cases.read_bytes())
    provenance[PACKAGE + "/cases.py"] = dict(origin_path=str(cases.relative_to(ROOT)),
        origin=fact(cases.read_bytes()), disposition="exact unchanged original fixed 72 recipes")
    raw_inventory = (HERE / "evidence/original-production-inventory.json").read_bytes()
    inventory = json.loads(raw_inventory)
    native_lock = {
        "schema": "heptatorch.select60003.retained-production-evidence.v1",
        "source_roots": inventory["source_roots"], "files": inventory["files"],
        "original_inventory": fact(raw_inventory),
        "file_count": inventory["file_count"], "total_bytes": inventory["total_bytes"],
        "production_source": {"bytes": 7221013,
            "sha256": "2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a",
            "git_blob_sha1": "38a7e59f7a75c5156671cbfaf83975263ad55078"},
        "production_native": {"bytes": 8818688,
            "sha256": "1ddde164ac2c28ee65739310c8998741b03655017c8e98c5df2f744cbfcc397f",
            "git_blob_sha1": "d923f481c6f7a6b90714442b8a15060964e07e86"},
        "qualification_lock_sha256": "12e6a51cb42d952df5f3714796a31394e3477b241bdaa78d6dc69e4527f6310a",
        "population_sha256": "c1ddb519623ab073d01c3b41fb5c8f26de3175312b50c204a0b1baa7963446fa",
        "scope": "Only original production v2/v2a bytes; admission launches no original process.",
        "official_reference": None, "strict_official_comparison": None,
    }
    (DEST / PACKAGE / "native-evidence-lock.json").write_text(json.dumps(native_lock, indent=2, sort_keys=True) + "\n")
    provenance[PACKAGE + "/native-evidence-lock.json"] = dict(origin_path="evidence/original-production-inventory.json",
        origin=fact(raw_inventory), disposition="complete fixed original production byte inventory")
    (HERE / "evidence/reference-template-provenance.json").write_text(json.dumps({
        "schema": "heptatorch.select60003.reference-template-provenance.v1",
        "template_head": "72224c58193bfc350f70bbee1e6922d6da620bcd", "template_run_id": "49572840056",
        "files": provenance, "qualification_transferred": False,
        "native_executed": False, "Torch_executed": False,
    }, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status="PREPARED_NEW_SOURCE_NAMESPACE_ONLY", paths=len(provenance))))


if __name__ == "__main__":
    main()
