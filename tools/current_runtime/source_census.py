#!/usr/bin/env python3
"""Recount a complete physical HIA assembly without transferring qualification.

The original builder validates every HIA unit, ABI, provider and dependency.
Calls are counted by occurrence against each physical unit's imports. A local
call is not imported even if another partition imports the same function.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import types

BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
GROUPS = {"source82": 82, "client14": 14, "canonical_client14": 14}
BUILD_RELATIVE = "tools/current_runtime/build.py"
SOURCE_RELATIVE = "tools/current_runtime/source"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def regular(path):
    path = Path(os.path.abspath(path))
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            "symlinked path: " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular file required: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, k) == getattr(after, k) == getattr(current, k)
                for k in fields), "input changed during read: " + str(path))
    return raw


def relative(name):
    require(isinstance(name, str) and name and "\\" not in name and "\0" not in name,
            "invalid relative path")
    path = PurePosixPath(name)
    require(not path.is_absolute() and str(path) == name and ".." not in path.parts,
            "unnormalized relative path: " + name)
    return path


def call_counts(parsed, call_pattern):
    """Count repeated calls in the context of this physical unit."""
    imported, local, functions = collections.Counter(), collections.Counter(), {}
    for name, body in parsed["definitions"].items():
        external_targets, local_targets = collections.Counter(), collections.Counter()
        for match in call_pattern.findall(body):
            target = match.decode("ascii")
            require(target in parsed["signatures"], "undeclared call: " + target)
            if target in parsed["imports"]:
                external_targets[target] += 1
            else:
                require(target in parsed["definitions"], "missing local body: " + target)
                local_targets[target] += 1
        imported.update(external_targets)
        local.update(local_targets)
        functions[name] = {
            "imported_occurrences": sum(external_targets.values()),
            "local_occurrences": sum(local_targets.values()),
            "imported_targets": dict(sorted(external_targets.items())),
            "local_targets": dict(sorted(local_targets.items())),
        }
    return {"imported_occurrences": sum(imported.values()),
            "local_occurrences": sum(local.values()),
            "imported_targets": dict(sorted(imported.items())),
            "local_targets": dict(sorted(local.items())), "functions": functions}


def census(assembly, index_path, output, correct_imported_call_count=False):
    assembly, index_path, output = (Path(os.path.abspath(p))
                                    for p in (assembly, index_path, output))
    require(not output.exists() and output != assembly and assembly not in output.parents,
            "output must be fresh and outside the assembly")
    require(not any(p.is_symlink() for p in (output, *output.parents)), "symlinked output")
    started = time.monotonic()
    index_raw = regular(index_path)
    index = json.loads(index_raw, object_pairs_hook=unique)
    payloads, locations = {}, {}
    for group, count in GROUPS.items():
        members = index[group]
        require(isinstance(members, dict) and len(members) == count,
                "incomplete source/client group: " + group)
        directory = assembly / group
        if group == "canonical_client14" and not directory.exists():
            directory = assembly / "canonical-client14"
        require(directory.is_dir() and not directory.is_symlink(),
                "missing ordinary assembly directory: " + group)
        actual = set()
        for path in directory.rglob("*"):
            require(not path.is_symlink(), "symlink in assembly: " + str(path))
            if path.is_file():
                actual.add(path.relative_to(directory).as_posix())
            else:
                require(path.is_dir(), "special file in assembly: " + str(path))
        require(actual == set(members), "physical member set differs: " + group)
        for name, pin in members.items():
            path = directory / relative(name)
            raw = regular(path)
            require(type(pin["bytes"]) is int and identity(raw) ==
                    {key: pin[key] for key in ("bytes", "sha256")},
                    "complete file identity differs: " + str(path))
            payloads[path] = raw
            locations[group + "/" + name] = {"path": str(path), **identity(raw)}

    builder_path = assembly / "source82" / BUILD_RELATIVE
    builder_raw = payloads[builder_path]
    require(identity(builder_raw)["sha256"] == BUILDER_SHA256, "original builder differs")
    builder = types.ModuleType("_physical_source_census_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    require(index["limits"] == builder.LIMITS, "original fourteen limits differ")
    source_root = assembly / "source82" / SOURCE_RELATIVE
    manifest_raw = payloads[source_root / "manifest.json"]
    manifest = json.loads(manifest_raw, object_pairs_hook=unique)

    def bind(path, expected=None):
        require(path in payloads, "unindexed source read: " + str(path))
        raw = payloads[path]
        require(expected is None or identity(raw)["sha256"] == expected,
                "manifest source identity differs: " + str(path))
        return raw

    runtime, units, source_summary = builder.check_sources(manifest, source_root, bind)
    require(len(units) == index["unit_count"] == 64, "original 64 units required")
    for key in ("functions", "blocks", "instructions"):
        require(type(index[key]) is int and index[key] == source_summary[key],
                "source index count differs: " + key)
    counts, totals = {}, collections.Counter()
    for entry, raw, parsed in units:
        row = call_counts(parsed, builder.CALL)
        row.update(source=identity(raw), defined_functions=parsed["functions"],
                   signatures=len(parsed["signatures"]), blocks=parsed["blocks"],
                   instructions=parsed["instructions"], support=entry["name"] in builder.SUPPORT)
        counts[entry["name"]] = row
        for key in ("imported_occurrences", "local_occurrences", "defined_functions",
                    "blocks", "instructions"):
            totals[key] += row[key]

    recorded, counted = index["external_calls"], totals["imported_occurrences"]
    require(type(recorded) is int and recorded >= 0, "invalid recorded imported-call count")
    require(recorded == counted or correct_imported_call_count,
            f"imported-call count differs: recorded {recorded}, physical {counted}")
    corrected = json.loads(index_raw, object_pairs_hook=unique)
    corrected["external_calls"] = counted
    for key in index:
        if key != "external_calls":
            require(corrected[key] == index[key], "unrelated source-index field changed")
    corrected_raw = encode(corrected)
    for path, raw in payloads.items():
        require(regular(path) == raw, "bound source/client changed: " + str(path))
    require(regular(index_path) == index_raw, "original source index changed")
    report = {
        "schema": "heptatorch.physical-source-census.v1",
        "status": "PASS_COMPLETE_PHYSICAL_SOURCE_CENSUS",
        "scope": "Complete source identity, partition/ABI/DAG and imported-call census",
        "full_SOURCE_admission": None, "semantic_populations_executed": False,
        "compiler_executed": False, "native_executed": False,
        "original_source_index": {"path": str(index_path), **identity(index_raw)},
        "corrected_source_index": identity(corrected_raw),
        "correction": {"field": "external_calls", "before": recorded, "after": counted,
                       "source_or_client_bytes_changed": False},
        "builder": identity(builder_raw), "runtime": identity(runtime),
        "manifest": identity(manifest_raw), "all110_files": locations,
        "all110_inputs_unchanged": True, "original_limits": builder.LIMITS,
        "source_summary": source_summary, "all64_totals_including_support": dict(totals),
        "units": counts, "elapsed_seconds": time.monotonic() - started,
    }
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in (("ORIGINAL_SOURCE_INDEX.json", index_raw),
                      ("CORRECTED_SOURCE_INDEX.json", corrected_raw),
                      ("CENSUS.json", encode(report))):
        with (output / name).open("xb") as stream:
            stream.write(raw)
        require(regular(output / name) == raw, "census output differs: " + name)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--correct-imported-call-count", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = census(args.assembly, args.index, args.output, args.correct_imported_call_count)
        print(json.dumps({"status": report["status"], "correction": report["correction"],
                          "all64_totals_including_support": report["all64_totals_including_support"],
                          "elapsed_seconds": report["elapsed_seconds"],
                          "output": str(args.output)}, sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error),
                          "type": type(error).__name__}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
