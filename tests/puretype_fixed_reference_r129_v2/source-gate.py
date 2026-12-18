#!/usr/bin/env python3
"""Check all collector sources and the complete inverse; execute neither Torch nor HIA."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import stat

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and stat.S_IMODE(a.st_mode) == 0o644,
         "ordinary single-link 0644 source: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(all(getattr(a, key) == getattr(b, key) for key in
             ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")),
         "complete source stable during read")
    return raw

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.source.resolve(strict=True)
    raw = read(root / "source-index.json")
    need(pin(raw)["sha256"] == args.source_index_sha256, "explicit whole collector lock")
    index = json.loads(raw)
    need(index["schema"] == "heptatorch.complete-scalartype.reference-source.r129.v2",
         "new separate collection source contract")
    need({p.name for p in root.iterdir()} == set(index["files"]) | {"source-index.json"},
         "all and only original declared collector files")
    files = {}
    for name, expected in index["files"].items():
        need("/" not in name and "\\" not in name and name not in (".", ".."), "flat source names")
        files[name] = read(root / name)
        need(pin(files[name]) == expected, "whole source bytes: " + name)
        if name.endswith(".py"):
            ast.parse(files[name], filename=str(root / name))
    inverse = json.loads(files["whole-source-inverse.json"])
    inverse_results = {}
    for name, spec in inverse["files"].items():
        candidate = files[name]
        need(pin(candidate) == spec["derived"], "explicit derived source")
        recovered = candidate
        for edit in reversed(spec["hunks"]):
            before, after = edit["old"].encode(), edit["new"].encode()
            at = edit["derived_offset"]
            need(recovered[at:at + len(after)] == after, "exact changed whole-line interval")
            recovered = recovered[:at] + before + recovered[at + len(after):]
        need(recovered == files[spec["basis_file"]] and pin(recovered) == spec["original"],
             "entire original source recovered exactly")
        inverse_results[name] = dict(whole_inverse=True, original=pin(recovered),
                                     derived=pin(candidate), hunks=len(spec["hunks"]),
                                     unchanged_lines=spec["unchanged_lines"])
    plan = json.loads(files["type-plan.json"])
    lock = json.loads(files["official-sources.json"])
    for name, spec in lock["local_files"].items():
        need(pin(files[name]) == spec["pin"], "entire official C++ source, not a source excerpt")
        git_blob = hashlib.sha1(b"blob " + str(len(files[name])).encode() + b"\0" + files[name]).hexdigest()
        need(git_blob == spec["git_blob"], "official immutable Git blob")
    header = files["official-ScalarType-headeronly.h"].decode()
    macro = header.split("#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)", 1)[1].split("\n\n", 1)[0]
    enums = [(m.group(1), int(m.group(2))) for m in re.finditer(
        r"_\([^\n]*,\s*(\w+)\)\s*/\*\s*(\d+)\s*\*/", macro)]
    need(enums == [(row["cpp"], row["value"]) for row in plan["types"]]
         and [value for _, value in enums] == list(range(47)), "whole ordered enum")
    names = {cpp: (primary, alias) for cpp, primary, alias in re.findall(
        r'case c10::ScalarType::(\w+):\n(?:\s*//[^\n]*\n)*\s*return \{"([^"]*)", "([^"]*)"\};',
        files["official-ScalarType.cpp"].decode())}
    need(all(names[row["cpp"]] == (row["python"], row["legacy"]) for row in plan["types"]),
         "whole primary/legacy name mapping")
    arguments = []
    for row in plan["types"]:
        for name in [row["python"]] + ([row["legacy"]] if row["legacy"] else []):
            arguments.append(dict(argument=name, kind="dtype", scalar_type=row["value"]))
    arguments += [dict(argument=name, kind="builtin", scalar_type=value)
                  for name, value in [("bool", 11), ("int", 4), ("float", 7), ("complex", 10)]]
    need(arguments == plan["public_arguments"] and len(arguments) == 61,
         "all public dtype names plus exactly four accepted Python scalar type classes")
    need(plan["operations"] == ["can_cast", "promote_types"]
         and plan["canonical_pair_count"] == 2209
         and plan["native_schema_pair_count"] == 2304
         and plan["native_enum_values"] == list(range(48))
         and plan["native_enum_count"] == 48
         and plan["undefined_enum_value"] == 47 and plan["num_options_sentinel"] == 48
         and plan["public_pair_count"] == 3721, "entire directed Cartesian products")
    bridge = json.loads(files["official-source-bridge.json"])
    need(bridge["target_commit"] == lock["upstream_commit"]
         and bridge["reference_wheel_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and bridge["files_count"] == len(bridge["files"]) == 25
         and bridge["whole_named_sources_byte_identical"] is True
         and bridge["whole_commits_equivalent"] is False
         and bridge["whole_binary_equivalent"] is False,
         "explicit named-source bridge, not whole-commit or whole-binary equivalence")
    by_path = {row["path"]: row for row in bridge["files"]}
    need(len(by_path) == 25, "unique complete official source paths")
    for spec in lock["local_files"].values():
        row = by_path[spec["path"]]
        need({key: row[key] for key in ("bytes", "sha256")} == spec["pin"]
             and row["target_git_blob"] == row["reference_git_blob"] == spec["git_blob"]
             and row["byte_identical"] is True, "local official implementation belongs to both commits")
    for name, raw_file in files.items():
        need(read(root / name) == raw_file, "unchanged complete source after admission")
    need(read(root / "source-index.json") == raw, "whole lock unchanged")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.complete-scalartype.collector-source-admission.r129.v2",
                  status="PASS_COMPLETE_SOURCE_AND_WHOLE_INVERSES_ONLY", source_index=pin(raw),
                  files=index["files"], whole_inverses=inverse_results, enum_count=47,
                  public_dtype_names=57, public_arguments=61, calls_planned=16554,
                  native_enum_count=48, native_enum_pairs_per_operator=2304,
                  undefined_enum_value=47, num_options_sentinel=48,
                  unsupported_native_enum_values_executed=False,
                  full_contract_qualified=False, native_executed=False, Torch_executed=False,
                  all_inputs_unchanged=True)
    data = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    (output / "report.json").write_bytes(data)
    print(json.dumps(dict(status=report["status"], report=pin(data),
                         output=str(output / "report.json")), sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
