#!/usr/bin/env python3
"""Verify the frozen F64 selection delta restores every byte of its peer parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(raw):
    starts = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    result = {}
    for index, match in enumerate(starts):
        name = match[1].decode("ascii")
        end = starts[index + 1].start() if index + 1 < len(starts) else len(raw)
        require(name not in result, "duplicate runtime definition: " + name)
        body = raw[match.start():end]
        require(b"external()" not in body.split(b"\n", 1)[0], "external runtime definition")
        result[name] = body
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.source_root.resolve(strict=True)
    home = Path(__file__).resolve().parent
    inputs = {}

    def read(path):
        require(path.is_file() and not path.is_symlink(), "regular file required: " + str(path))
        raw = path.read_bytes()
        require(path not in inputs or inputs[path] == raw, "input changed: " + str(path))
        inputs[path] = raw
        return raw

    delta = json.loads(read(home / "whole-function-delta.json"))
    compact = json.loads(read(home / "delta.json"))
    layout = json.loads(read(home / "inverse-layout.json"))
    base_manifest_raw = read(home / "base-manifest.json")
    target_manifest_raw = read(home / "target-manifest.json")
    base_manifest, target_manifest = map(json.loads, (base_manifest_raw, target_manifest_raw))
    require(read(source / "manifest.json") == target_manifest_raw, "candidate manifest differs")
    runtime = read(source / target_manifest["runtime"]["path"])
    require(sha(runtime) == delta["target_source_sha256"] == target_manifest["runtime"]["sha256"],
            "candidate runtime differs")
    current = definitions(runtime)
    restored = dict(current)
    changed, added = [], []
    for item in delta["functions"]:
        name = item["name"]
        after = item["after"].encode("utf-8")
        require(sha(after) == item["after_sha256"] == compact["functions"][name]["sha256"],
                "after-body hash differs: " + name)
        require(current[name] == after == read(home / "functions" / (name + ".hepta")),
                "candidate body differs: " + name)
        before = item["before"]
        if before is None:
            require(item["before_sha256"] is None and compact["functions"][name]["parent_sha256"] is None,
                    "added function has parent hash")
            del restored[name]
            added.append(name)
        else:
            original = before.encode("utf-8")
            require(sha(original) == item["before_sha256"] == compact["functions"][name]["parent_sha256"],
                    "before-body hash differs: " + name)
            restored[name] = original
            changed.append(name)
    order = layout["runtime_order"]
    require(len(order) == len(set(order)) and set(order) == set(restored), "inverse runtime census differs")
    restored_runtime = layout["runtime_header"].encode("utf-8") + b"".join(restored[name] for name in order)
    require(sha(restored_runtime) == delta["base_source_sha256"] == compact["parent_source_sha256"]
            == base_manifest["runtime"]["sha256"], "full runtime inverse differs")
    require(sha(base_manifest_raw) == compact["parent_manifest_sha256"], "parent manifest differs")
    require(len(current) == 3901 and len(restored) == 3889 and len(added) == 12 and len(changed) == 13,
            "frozen function counts differ")

    target_units = {row["name"]: row for row in target_manifest["units"]}
    base_units = {row["name"]: row for row in base_manifest["units"]}
    require(set(target_units) - set(base_units) == set(layout["delete_units"])
            and set(base_units) <= set(target_units), "inverse unit census differs")
    for name, row in target_units.items():
        require(sha(read(source / row["path"])) == row["sha256"], "candidate unit differs: " + name)
    units = []
    for name, row in base_units.items():
        reconstruction = layout["reconstruct_units"].get(name)
        if reconstruction is None:
            raw = read(source / target_units[name]["path"])
        else:
            require(reconstruction["path"] == row["path"], "inverse unit path differs")
            raw = reconstruction["prologue"].encode("utf-8") + b"".join(
                restored[item] for item in reconstruction["definitions"])
        require(sha(raw) == row["sha256"], "complete unit inverse differs: " + name)
        units.append({"name": name, "sha256": sha(raw), "reconstructed": reconstruction is not None})

    alias = compact["exact_getw_body_localization"]
    original_alias = current[alias["name"]].replace(
        ("fn " + alias["name"] + "(").encode("ascii"), b"fn getw(", 1)
    require(original_alias == restored["getw"] and sha(original_alias) == alias["parent_body_sha256"],
            "localized accessor differs from the exact parent body")
    for name, digest in compact["moved_unchanged"].items():
        require(sha(current[name]) == digest and current[name] == restored[name],
                "moved function changed: " + name)
    for path, raw in inputs.items():
        require(path.read_bytes() == raw, "input changed during inverse validation: " + str(path))
    result = {
        "schema": "heptatorch.f64-selection-complete-byte-inverse.v1",
        "status": "PASS_COMPLETE_BYTE_INVERSE",
        "base_source_sha256": sha(restored_runtime),
        "target_source_sha256": sha(runtime),
        "base_manifest_sha256": sha(base_manifest_raw),
        "target_manifest_sha256": sha(target_manifest_raw),
        "restored_function_count": len(restored),
        "restored_unit_count": len(units),
        "restored_changed_functions": changed,
        "removed_added_functions": added,
        "removed_units": layout["delete_units"],
        "units": units,
        "exact_getw_body_localization": True,
        "moved_functions_unchanged": True,
        "inputs_unchanged": True,
        "source_root": str(source),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "restored_function_count", "restored_unit_count")}))


if __name__ == "__main__":
    main()
