from __future__ import annotations
import hashlib, json
from pathlib import Path
import build_helpers
from restore_source_pair import verified_sources
from validate_hia import index_functions, signatures, validate

ROOT = Path(__file__).resolve().parent

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def main():
    if not __debug__:
        raise RuntimeError("assertion checking must be enabled")
    sources, pair_index = verified_sources()
    baseline_raw = sources["baseline-runtime.hepta"]
    candidate_raw = sources["candidate-runtime.hepta"]
    baseline = index_functions(baseline_raw.decode())
    candidate = index_functions(candidate_raw.decode())
    lock = json.loads((ROOT / "source-lock.json").read_bytes())
    assert pin(baseline_raw) == {k: lock["source"][k] for k in ("bytes", "sha256")}
    assert len(baseline) == lock["source"]["functions"]
    originals = {}
    for name, identity in lock["functions"].items():
        raw = (ROOT / "original-functions" / (name + ".hepta")).read_bytes()
        assert pin(raw) == identity and baseline[name].encode() == raw
        originals[name] = raw.decode()
    helpers, replacements, relations = build_helpers.build(originals)
    derived_root = ROOT / "candidate-source-v2"
    for name, body in helpers.items():
        assert (derived_root / "helpers" / (name + ".hepta")).read_bytes() == body.encode()
        assert candidate[name] == body
    for name, body in replacements.items():
        assert (derived_root / "inverses" / (name + ".old.hepta")).read_bytes() == originals[name].encode()
        assert (derived_root / "inverses" / (name + ".new.hepta")).read_bytes() == body.encode()
        assert candidate[name] == body
    assert json.loads((derived_root / "algorithm-whole-body-inverses.json").read_bytes()) == relations
    assert (derived_root / "helpers.hepta").read_bytes() == "\n".join(helpers.values()).encode()
    assert len(candidate) == len(baseline) + len(helpers) and len(helpers) == 16
    assert set(candidate) - set(baseline) == set(helpers)
    assert all(candidate[name] == replacements.get(name, body) for name, body in baseline.items())
    suffix = "\n" + "\n".join(helpers.values())
    text = candidate_raw.decode()
    assert text.endswith(suffix)
    text = text[:-len(suffix)]
    for name, replacement in replacements.items():
        assert text.count(replacement) == 1
        text = text.replace(replacement, originals[name], 1)
    assert text.encode() == baseline_raw
    table = signatures(candidate)
    records = [validate(body, table) for body in [*helpers.values(), *replacements.values()]]
    source_report = json.loads((derived_root / "source-report.json").read_bytes())
    assert source_report["static_hia"]["records"] == records
    assert source_report["source_input"]["sha256"] == pin(baseline_raw)["sha256"]
    assert source_report["source_output"]["sha256"] == pin(candidate_raw)["sha256"]
    assert not source_report["native_executed"] and not source_report["torch_executed"]
    for row in source_report["members"]:
        if row["path"] == "runtime.hepta":
            actual = candidate_raw
        else:
            actual = (derived_root / row["path"]).read_bytes()
        assert pin(actual) == {k: row[k] for k in ("bytes", "sha256")}
    manifest = ROOT / "publication-manifest.json"
    if manifest.exists():
        data = json.loads(manifest.read_bytes())
        for row in data["members"]:
            path = ROOT / row["path"]
            assert path.is_file() and not path.is_symlink()
            assert pin(path.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    print(json.dumps({
        "status": "PASS_COMPLETE_SCAN_DELTA_SOURCE_PACKET",
        "source_input": pin(baseline_raw), "source_output": pin(candidate_raw),
        "input_functions": len(baseline), "output_functions": len(candidate),
        "new_helpers": len(helpers), "replacement_entries": sorted(replacements),
        "checked_hia_functions": len(records), "whole_source_inverse": True,
        "native_executed": False, "torch_executed": False,
    }, sort_keys=True))

if __name__ == "__main__":
    main()
