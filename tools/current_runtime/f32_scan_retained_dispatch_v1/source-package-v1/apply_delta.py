from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import build_helpers
from validate_hia import index_functions, signatures, validate


ROOT = Path(__file__).resolve().parent
BASELINE_SHA = "5d20dc25564dd08ccd9dd12d3e05d5ebc98b8c9bf93abbe16e991fbb483c79c8"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return {"bytes": len(raw), "sha256": digest(raw)}


def save(root, relative, raw):
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(raw)
    return {"path": relative, **pin(raw)}


def main():
    if not __debug__:
        raise RuntimeError("assertion checking must be enabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    assert digest(raw) == args.source_sha256, "input full source SHA mismatch"
    text = raw.decode("utf-8")
    assert text.endswith("\n")
    functions = index_functions(text)
    lock_raw = (ROOT / "source-lock.json").read_bytes()
    lock = json.loads(lock_raw)
    originals = {}
    for name, identity in lock["functions"].items():
        original_raw = (ROOT / "original-functions" / (name + ".hepta")).read_bytes()
        assert pin(original_raw) == identity, name
        assert functions[name].encode("utf-8") == original_raw, ("integration original body mismatch", name)
        originals[name] = original_raw.decode("utf-8")
    helpers, replacements, relations = build_helpers.build(originals)
    assert not set(helpers).intersection(functions), "helper collision"
    candidate = text
    for name, body in replacements.items():
        assert candidate.count(originals[name]) == 1, name
        candidate = candidate.replace(originals[name], body, 1)
    suffix = "\n" + "\n".join(helpers.values())
    candidate += suffix
    new_functions = index_functions(candidate)
    assert len(new_functions) == len(functions) + 2
    assert set(new_functions) - set(functions) == set(helpers)
    for name, body in functions.items():
        assert new_functions[name] == replacements.get(name, body), ("unexpected existing function edit", name)
    restored = candidate[:-len(suffix)]
    assert candidate.endswith(suffix)
    for name, body in replacements.items():
        assert restored.count(body) == 1
        restored = restored.replace(body, originals[name], 1)
    assert restored.encode("utf-8") == raw, "complete source inverse mismatch"
    table = signatures(new_functions)
    new_records = [validate(body, table) for body in [*helpers.values(), *replacements.values()]]
    standalone = {name: body for name, body in functions.items() if name not in replacements and name.startswith(("scanad3845_", "cumsumad3845_", "cumprodad3845_"))}
    assert standalone and all(new_functions[n] == b for n, b in standalone.items())
    assert not args.output.exists(), "output must be a fresh directory"
    args.output.mkdir(parents=True)
    members = []
    for name, body in helpers.items():
        members.append(save(args.output, "helpers/" + name + ".hepta", body.encode()))
    entry_inverses = []
    for name, body in replacements.items():
        original_pin = save(args.output, "inverses/" + name + ".old.hepta", originals[name].encode())
        replacement_pin = save(args.output, "inverses/" + name + ".new.hepta", body.encode())
        members.extend([original_pin, replacement_pin])
        entry_inverses.append({"function": name, "old": original_pin, "new": replacement_pin})
    relation_bytes = (json.dumps(relations, sort_keys=True, indent=2) + "\n").encode()
    members.append(save(args.output, "whole-body-inverses.json", relation_bytes))
    members.append(save(args.output, "helpers.hepta", "\n".join(helpers.values()).encode()))
    candidate_raw = candidate.encode()
    candidate_pin = save(args.output, "runtime.hepta", candidate_raw)
    members.append(candidate_pin)
    report = {
        "schema": "heptatorch.scan-retained.f32.source-candidate.v1",
        "status": "PASS_SOURCE_GENERATION_AND_COMPLETE_INVERSE",
        "native_executed": False,
        "torch_executed": False,
        "native_qualification": "PENDING_NEW_COLD_BUILD_AND_ORIGINAL_REGRESSIONS",
        "source_input": {"path": str(args.source), **pin(raw), "functions": len(functions)},
        "source_output": {**candidate_pin, "functions": len(new_functions)},
        "upstream_baseline_source_sha256": BASELINE_SHA,
        "same_as_reviewed_full_baseline": digest(raw) == BASELINE_SHA,
        "source_lock": pin(lock_raw),
        "existing_functions_changed": sorted(replacements),
        "new_functions": list(helpers),
        "new_functions_count": len(helpers),
        "whole_source_inverse": True,
        "whole_body_algorithm_inverses": len(relations),
        "standalone_scan_family_unchanged_except_explicit_binding_adapter": {"count": len(standalone), "functions": sorted(standalone)},
        "resource_limits_unchanged": True,
        "allocations_added_to_classification": 0,
        "entry_inverses": entry_inverses,
        "static_hia": {"functions": len(new_records), "records": new_records},
        "members": members,
    }
    report_raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    save(args.output, "source-report.json", report_raw)
    print(json.dumps({
        "status": report["status"], "input_functions": len(functions),
        "output_functions": len(new_functions), "helpers": len(helpers),
        "candidate": candidate_pin, "report": pin(report_raw),
        "native_executed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
