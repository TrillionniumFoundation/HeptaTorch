#!/usr/bin/env python3
"""Restore and cold-build the exact HIA descriptor-page cursor increment."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

REPOSITORY = Path(__file__).resolve().parents[3]
ENTRY = "tools/current_runtime/r50.py"
ENTRY_SHA = "d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"
BASE_INDEX_SHA = "ee4e6ec5c8f9f25045d30e43ad3f3a6b79bdf70c9768867240b4130c7a00a717"
BASE_RUNTIME_SHA = "43f021a8e770ce7741d5e7a473975915ef4b2e539cc3a31d4a46b4244fa3083a"
BASE_UNIT_SHA = "69a08e2d4a65b55d6acdbd50bf64ae34d24f48bbd4c092372433bdb19c230e24"
EXPECTED_NATIVE = {"bytes": 16769024, "sha256": "7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505"}
DRAFT = "tools/current_runtime/query_page_cursor_whole_ssa_r47_v1/source-draft"
DRAFT_PINS = {
    "PAGE_CURSOR_FUNCTION.before.hepta": "3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7",
    "PAGE_CURSOR_FUNCTION.after.hepta": "ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6",
    "PAGE_CURSOR_EXACT_DERIVATION.json": "72855db109c4fff62f16fdc7500f5af6e306d03036ed7e195ad662ef6d37dcbf",
}
SOURCE = "source82/tools/current_runtime/source/"
RUNTIME, UNIT, MANIFEST = (SOURCE + "runtime.hepta", SOURCE + "units/scan3920v1_27.hepta", SOURCE + "manifest.json")
TARGET = "native_f32_graph_external_owner_r46_v1"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def module_from_bytes(name, path, raw):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def replace_once(raw, old, new, label):
    require(old != new and raw.count(old) == 1, "ambiguous original: " + label)
    result = raw.replace(old, new, 1)
    require(result.count(new) == 1 and result.replace(new, old, 1) == raw, "nonreversible edit: " + label)
    return result

def apply_increment(parent, draft, entry):
    before = draft["PAGE_CURSOR_FUNCTION.before.hepta"]
    after = draft["PAGE_CURSOR_FUNCTION.after.hepta"]
    derivation = entry.parse(draft["PAGE_CURSOR_EXACT_DERIVATION.json"])
    require(len(derivation["edits"]) == 12, "all twelve original HIA edits required")
    result = before
    for edit in derivation["edits"]:
        result = replace_once(result, edit["before"].encode(), edit["after"].encode(), edit["label"])
    require(result == after, "complete forward HIA derivation differs")
    for edit in reversed(derivation["edits"]):
        result = replace_once(result, edit["after"].encode(), edit["before"].encode(), edit["label"])
    require(result == before, "complete inverse HIA derivation differs")
    require(digest(parent[RUNTIME]) == BASE_RUNTIME_SHA, "combined47 runtime identity")
    require(digest(parent[UNIT]) == BASE_UNIT_SHA, "combined47 unit27 identity")
    changed = dict(parent)
    for name in (RUNTIME, UNIT):
        changed[name] = replace_once(parent[name], before, after, name)
        require(len(changed[name]) - len(parent[name]) == 807, "original +807 byte HIA delta")
    original = entry.parse(parent[MANIFEST])
    require("expected_native_sha256" not in original
            and all("expected_object_sha256" not in unit for unit in original["units"]),
            "changed source must not inherit predecessor object expectations")
    owner = next(unit for unit in original["units"] if unit["name"] == "scan3920v1_27")
    edits = [(original["runtime"]["sha256"].encode(), digest(changed[RUNTIME]).encode()),
             (owner["sha256"].encode(), digest(changed[UNIT]).encode()),
             (b'"blocks": 44269', b'"blocks": 44272')]
    manifest_raw = parent[MANIFEST]
    for old, new in edits:
        manifest_raw = replace_once(manifest_raw, old, new, "manifest")
    inverse = manifest_raw
    for old, new in reversed(edits):
        inverse = replace_once(inverse, new, old, "manifest inverse")
    require(inverse == parent[MANIFEST], "complete manifest inverse differs")
    expected = entry.parse(parent[MANIFEST])
    expected["runtime"]["sha256"] = digest(changed[RUNTIME])
    expected["runtime"]["blocks"] = 44272
    for unit in expected["units"]:
        if unit["name"] == "scan3920v1_27":
            unit["sha256"] = digest(changed[UNIT])
    require(entry.parse(manifest_raw) == expected, "unexpected manifest modification")
    changed[MANIFEST] = manifest_raw
    require(sorted(name for name in parent if parent[name] != changed[name]) == sorted((RUNTIME, UNIT, MANIFEST)),
            "unexpected source or client change")
    return changed

def check_source(candidate, parent, payloads, entry):
    builder_path = candidate / "source82/tools/current_runtime/build.py"
    builder_raw = entry.read_regular(builder_path)
    require(digest(builder_raw) == entry.BUILDER_SHA256, "original builder identity")
    builder = module_from_bytes("page_cursor_original_source_checker", builder_path, builder_raw)
    require(builder.LIMITS == entry.LIMITS, "all fourteen original limits required")
    source_root = candidate / "source82/tools/current_runtime/source"
    def checked_read(path, expected_sha):
        name = path.relative_to(candidate).as_posix()
        raw = entry.read_regular(path)
        require(raw == payloads[name] and digest(raw) == expected_sha, "candidate source identity: " + name)
        return raw
    _, units, summary = builder.check_sources(entry.parse(payloads[MANIFEST]), source_root, checked_read)
    require(len(units) == 64, "all64 physical source units required")
    require((summary["functions"], summary["blocks"], summary["instructions"],
             summary["complete_core_bodies_matched"]) == (4461, 44272, 211637, 4461),
            "complete source totals changed")
    unit_rows, definitions, calls = [], [], 0
    for unit, raw, _ in units:
        parsed = builder.parse_source(raw, unit=True)
        imported_calls = sum(match[1].decode() in parsed["imports"]
                             for body in parsed["definitions"].values()
                             for match in builder.CALL.finditer(body))
        calls += imported_calls
        if TARGET in parsed["definitions"]:
            definitions.append(unit["name"])
        name = (source_root / unit["path"]).relative_to(candidate).as_posix()
        original = builder.parse_source(parent[name], unit=True)
        require(parsed["signatures"] == original["signatures"]
                and parsed["imports"] == original["imports"], "native signatures changed")
        unit_rows.append({"name": unit["name"], "source": entry.identity(raw),
                          "functions": parsed["functions"], "blocks": parsed["blocks"],
                          "instructions": parsed["instructions"], "signatures": len(parsed["signatures"]),
                          "imported_call_occurrences": imported_calls})
    require(definitions == ["scan3920v1_27"] and calls == 26487,
            "unique target owner and all64 imported calls")
    unit27 = next(row for row in unit_rows if row["name"] == "scan3920v1_27")
    require(unit27["signatures"] == 256 and unit27["instructions"] == 8112,
            "unit27 original signature and instruction bounds")
    return summary, unit_rows

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--package", type=Path, default=REPOSITORY / "runtime/combined47_native_r47")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    args = parser.parse_args(argv)
    report = {"schema": "heptatorch.page-cursor.portable.r53.v1", "status": "PREPARING",
              "processes": [], "original_cgroup_qualification": False,
              "full_SOURCE_admission": False, "machine_readback_qualified": False,
              "runtime_qualified": False, "full3043_qualification": False,
              "full_pytorch_rewrite_complete": False}
    output = None
    try:
        require(sys.version_info >= (3, 12) and not sys.flags.optimize,
                "use Python 3.12 or newer with assertions enabled")
        require(bool(args.compiler) == bool(args.linker), "supply both compiler and linker")
        require(not args.source_only or not args.compiler, "native tool arguments require a native build")
        entry_path = REPOSITORY / ENTRY
        entry_raw = entry_path.read_bytes()
        require(digest(entry_raw) == ENTRY_SHA, "original portable loader identity")
        entry = module_from_bytes("page_cursor_original_entry", entry_path, entry_raw)
        require(entry.read_regular(entry_path) == entry_raw, "portable loader changed during import")
        package, target = entry.clean(args.package), entry.clean(args.output)
        require(not target.exists() and target != package and package not in target.parents,
                "output must be fresh and outside the original package")
        index, index_raw, archive_raw, parent = entry.load_package(package)
        require(digest(index_raw) == BASE_INDEX_SHA, "exact combined47 portable source index required")
        draft = {name: entry.read_regular(REPOSITORY / DRAFT / name) for name in DRAFT_PINS}
        require(all(digest(raw) == DRAFT_PINS[name] for name, raw in draft.items()), "original HIA draft identity")
        payloads = apply_increment(parent, draft, entry)
        target.mkdir(parents=True, exist_ok=False)
        output = target
        candidate = target / "candidate"
        for name, raw in sorted(payloads.items()):
            path = candidate / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
        summary, units = check_source(candidate, parent, payloads, entry)
        new_index = {"schema": "heptatorch.page-cursor.source110.r53.v1",
                     "parent_index": entry.identity(index_raw), "native_expected": EXPECTED_NATIVE,
                     "files": {name: entry.identity(raw) for name, raw in sorted(payloads.items())},
                     "limits": entry.LIMITS, "units": 64}
        entry.write_json(target / "SOURCE_INDEX.json", new_index)
        custody = {"schema": "heptatorch.page-cursor.custody110.r53.v1",
                   "files": [{"path": name, "before": entry.identity(parent[name]),
                              "after": entry.identity(raw), "byte_identical": raw == parent[name]}
                             for name, raw in sorted(payloads.items())],
                   "original_twelve_edits_reversible": True, "whole_manifest_reversible": True,
                   "original_loader": entry.identity(entry_raw), "all64_units": units}
        entry.write_json(target / "CUSTODY.json", custody)
        report.update(status="PASS_SOURCE_PREPARATION_ONLY", assembly=str(candidate),
                      source_index=entry.identity(entry.read_regular(target / "SOURCE_INDEX.json")),
                      source_files=len(payloads), source_summary=summary,
                      source_changed=sorted((RUNTIME, UNIT, MANIFEST)),
                      unchanged_files=107, unchanged_client_files=28, original_limits=entry.LIMITS,
                      custody=entry.identity(entry.read_regular(target / "CUSTODY.json")))
        if not args.source_only:
            require(sys.platform == "linux", "native build requires Linux")
            compiler, linker = args.compiler, args.linker
            if compiler is None:
                restore = REPOSITORY / "tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py"
                entry.run_stage([sys.executable, "-I", "-S", "-B", str(restore),
                                 "--repository", str(REPOSITORY), "--output", str(output / "toolchain")],
                                "restore-tools", output, report)
                compiler, linker = (output / "toolchain/stack-module-compiler",
                                    output / "toolchain/stack-linker-session")
            builder = candidate / "source82/tools/current_runtime/build.py"
            source = candidate / "source82/tools/current_runtime/source"
            native = output / "native"
            entry.run_stage([sys.executable, "-I", "-S", "-B", str(builder),
                             "--source-root", str(source), "--manifest", str(source / "manifest.json"),
                             "--compiler", str(entry.clean(compiler)), "--linker", str(entry.clean(linker)),
                             "--output", str(native)], "cold-build", output, report)
            build_raw = entry.read_regular(native / "build.json")
            build = entry.parse(build_raw)
            require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["limits"] == entry.LIMITS
                    and build["objects_reused"] is False and build["all_inputs_unchanged"] is True,
                    "original native build contract")
            require(len(build["units"]) == 64 and len(build["processes"]) == 65
                    and build["processes"][-1]["name"] == "link"
                    and all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                            and p["stderr_bytes"] == 0 for p in build["processes"]),
                    "complete 64 compiler children and linker required")
            image = entry.identity(entry.read_regular(native / "heptatorch"))
            require(image == EXPECTED_NATIVE == {"bytes": build["native_bytes"],
                                                 "sha256": build["native_sha256"]},
                    "fresh native image differs from exact page-cursor endpoint")
            report.update(status="PASS_NATIVE_BUILD_ONLY", native={"path": str(native / "heptatorch"), **image},
                          build_record=entry.identity(build_raw), compiler_processes=64, linker_processes=1,
                          image_headroom_bytes=entry.LIMITS["image_bytes"] - image["bytes"])
        for name, raw in payloads.items():
            require(entry.read_regular(candidate / name) == raw, "complete candidate changed: " + name)
        require(entry.read_regular(package / "SOURCE_INDEX.json") == index_raw
                and entry.read_regular(package / "SOURCE.tar.xz") == archive_raw, "original package changed")
        require(entry.read_regular(entry_path) == entry_raw
                and all(entry.read_regular(REPOSITORY / DRAFT / name) == raw for name, raw in draft.items()),
                "original derivation or entry changed")
        report["all_inputs_and_110_outputs_rechecked"] = True
        entry.write_json(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "assembly": str(candidate),
                          "native": report.get("native"), "report": str(output / "REPORT.json")}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
        if output is not None:
            (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"status": "FAIL", "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
