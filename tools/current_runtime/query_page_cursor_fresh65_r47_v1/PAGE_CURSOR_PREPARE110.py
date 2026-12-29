#!/usr/bin/env python3
"""Create and fully check the 110-file page-cursor candidate; never start native tools."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import time
import types

TARGET = "native_f32_graph_external_owner_r46_v1"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
UNIT = "tools/current_runtime/source/units/scan3920v1_27.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
OWNERS = "tools/current_runtime/source/units/owners.hepta"
FOLDERS = {"source82": "source82", "canonical_client14": "canonical-client14", "client14": "client14"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--request-sha256", required=True)
    args = parser.parse_args()
    request_raw = args.request.read_bytes()
    if hashlib.sha256(request_raw).hexdigest() != args.request_sha256:
        raise ValueError("request identity mismatch")
    request = json.loads(request_raw)
    support_raw = Path(request["support"]["path"]).read_bytes()
    if len(support_raw) != request["support"]["bytes"] or hashlib.sha256(support_raw).hexdigest() != request["support"]["sha256"]:
        raise ValueError("frozen SSA utility module mismatch")
    support = types.ModuleType("frozen_source_custody_utilities")
    support.__dict__["__file__"] = request["support"]["path"]
    exec(compile(support_raw, request["support"]["path"], "exec"), support.__dict__)
    require, pin, sha = support.require, support.pin, support.sha
    parse_json, json_bytes, read_exact = support.parse_json, support.json_bytes, support.read_exact
    require(parse_json(request_raw) == request, "duplicate request JSON key")
    require(request["schema"] == "heptatorch.r47.page-cursor.prepare110.request.v1", "request schema")
    require(not request["allow_native_execution"] and not request["allow_compilation"], "no native authority")
    require(request["source_index"] is not None, "current full source index must be bound")
    output = Path(request["output"])
    require(output.is_absolute() and not output.exists(), "create-only output required")
    output.mkdir()
    started = time.monotonic()
    inputs = {str(args.request): {"raw": request_raw, "record": {"path": str(args.request), **pin(request_raw)}}}
    report = {"schema": "heptatorch.r47.page-cursor.prepare110.report.v1", "status": "RUNNING",
              "compiled": False, "native_executed": False, "model_executed": False,
              "full_SOURCE_admission": None, "full3043_qualification": None,
              "full_pytorch_rewrite_complete": False}
    def bind(record):
        raw = read_exact(record["path"], record)
        require(record["path"] not in inputs or inputs[record["path"]]["raw"] == raw, "input changed")
        inputs[record["path"]] = {"raw": raw, "record": record}
        return raw
    def rel(name):
        p = PurePosixPath(name)
        require(name and not p.is_absolute() and str(p) == name and ".." not in p.parts and "\\" not in name,
                "invalid relative source path")
        return Path(*p.parts)
    def create(path, raw):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        require(path.read_bytes() == raw, "create-only readback mismatch")
        return {"path": str(path), **pin(raw)}
    def save():
        path = output / "REPORT.json.tmp"
        path.write_bytes(json_bytes(report))
        path.replace(output / "REPORT.json")
    def replace(raw, old, new, label):
        changed = support.exact_once(raw, old, new, label)
        require(changed.count(new) == 1 and changed.replace(new, old, 1) == raw, "exact inverse mismatch")
        return changed
    try:
        require(Path(request["controller"]["path"]).resolve() == Path(__file__).resolve(), "controller path")
        bind(request["controller"])
        require(bind(request["support"]) == support_raw, "support input changed")
        parent_raw = bind(request["source_index"])
        index = parse_json(parent_raw)
        require(index["limits"] == request["original_14_limits"] and index["unit_count"] == 64, "original limits/units")
        require((index["functions"], index["blocks"], index["instructions"], index["external_calls"]) ==
                (4461, 44269, 211637, 26485), "original complete runtime totals")
        parents = {}
        for group, count in (("source82", 82), ("canonical_client14", 14), ("client14", 14)):
            require(len(index[group]) == count, "full source population changed")
            parents[group] = {}
            root = None
            for name, record in sorted(index[group].items()):
                part = rel(name)
                path = Path(record["path"])
                candidate_root = path
                for _ in part.parts:
                    candidate_root = candidate_root.parent
                require(candidate_root / part == path, "source relative key mismatch")
                if root is None:
                    root = candidate_root
                require(root == candidate_root, "inconsistent source group root")
                parents[group][name] = bind(record)
            report[group + "_parent_root"] = str(root)
        require(sum(map(len, parents.values())) == 110, "all110 files required")
        before, after = bind(request["before"]), bind(request["after"])
        derivation = parse_json(bind(request["derivation"]))
        require(len(derivation["edits"]) == 12, "twelve edits required")
        check = before
        for edit in derivation["edits"]:
            check = replace(check, edit["before"].encode(), edit["after"].encode(), edit["label"])
        require(check == after, "full forward derivation differs")
        for edit in reversed(derivation["edits"]):
            check = replace(check, edit["after"].encode(), edit["before"].encode(), edit["label"])
        require(check == before, "full reverse derivation differs")
        scope = parse_json(bind(request["scope"]))
        for name, scope_key in ((RUNTIME, "baseline_runtime"), (UNIT, "baseline_core_unit")):
            require(pin(parents["source82"][name]) ==
                    {key: scope[scope_key][key] for key in ("bytes", "sha256")}, "HIA basis mismatch")
        require(sha(parents["source82"][OWNERS]) ==
                "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806", "unchanged owners required")
        builder_raw = parents["source82"][BUILDER]
        require(pin(builder_raw) == request["builder"], "original builder identity")
        builder = types.ModuleType("unchanged_complete_source_checker")
        builder.__dict__["__file__"] = index["source82"][BUILDER]["path"]
        exec(compile(builder_raw, builder.__dict__["__file__"], "exec"), builder.__dict__)
        require(builder.LIMITS == request["original_14_limits"], "builder limits changed")
        old_manifest_raw = parents["source82"][MANIFEST]
        old_manifest = parse_json(old_manifest_raw)
        require("expected_native_sha256" not in old_manifest and
                all("expected_object_sha256" not in unit for unit in old_manifest["units"]),
                "new source cannot inherit object/image expectations")
        def old_bind(path, expected):
            key = str(path)
            require(key in inputs and sha(inputs[key]["raw"]) == expected, "checker input outside pinned source")
            return inputs[key]["raw"]
        _, old_units, old_summary = builder.check_sources(
            old_manifest, Path(index["source82"][MANIFEST]["path"]).parent, old_bind)
        require(len(old_units) == 64, "all64 original units required")
        def metrics(raw):
            parsed = builder.parse_source(raw, unit=True)
            calls = []
            imported = 0
            for name, body in parsed["definitions"].items():
                for match in builder.CALL.finditer(body):
                    callee = match[1].decode()
                    imported += callee in parsed["imports"]
                    if callee == TARGET:
                        calls.append({"caller": name, "body_offset": match.start()})
            definition = parsed["definitions"].get(TARGET)
            return {"source": pin(raw), "functions": parsed["functions"], "signatures": len(parsed["signatures"]),
                    "imports": len(parsed["imports"]), "blocks": parsed["blocks"], "instructions": parsed["instructions"],
                    "imported_call_occurrences": imported,
                    "target_definition": None if definition is None else {"offset": raw.index(definition), **pin(definition)},
                    "target_import": TARGET in parsed["imports"], "target_export": TARGET in parsed["exports"],
                    "target_calls": calls, "target_literal_occurrences": raw.count(TARGET.encode())}
        rows = []
        found = []
        for entry, raw, _ in old_units:
            item = metrics(raw)
            require(raw.count(before) == int(item["target_definition"] is not None), "unmapped body occurrence")
            require(raw.count(after) == 0, "candidate body already in parent")
            if item["target_definition"] is not None:
                require(item["target_definition"]["sha256"] == sha(before), "different original target body")
                found.append(entry["name"])
            rows.append({"unit": entry["name"], "path": entry["path"], "before": item})
        require(found == ["scan3920v1_27"], "unique target partition required")
        require(sum(row["before"]["imported_call_occurrences"] for row in rows) == 26485, "all64 original imported calls")
        candidate = {group: dict(files) for group, files in parents.items()}
        source = candidate["source82"]
        source[RUNTIME] = replace(source[RUNTIME], before, after, "aggregate full function")
        source[UNIT] = replace(source[UNIT], before, after, "partition full function")
        require(len(source[RUNTIME]) == 15692695 and len(source[UNIT]) == 699213, "exact +807 byte delta")
        manifest_edits = [
            (old_manifest["runtime"]["sha256"].encode(), sha(source[RUNTIME]).encode()),
            (next(u["sha256"] for u in old_manifest["units"] if u["name"] == "scan3920v1_27").encode(),
             sha(source[UNIT]).encode()),
            (b'"blocks": 44269', b'"blocks": 44272')]
        manifest_raw = old_manifest_raw
        for old, new in manifest_edits:
            manifest_raw = replace(manifest_raw, old, new, "manifest identity/count")
        restored = manifest_raw
        for old, new in reversed(manifest_edits):
            restored = replace(restored, new, old, "manifest inverse")
        require(restored == old_manifest_raw, "full manifest inverse")
        expected = parse_json(old_manifest_raw)
        expected["runtime"]["sha256"] = sha(source[RUNTIME])
        expected["runtime"]["blocks"] = 44272
        for entry in expected["units"]:
            if entry["name"] == "scan3920v1_27":
                entry["sha256"] = sha(source[UNIT])
        manifest = parse_json(manifest_raw)
        require(manifest == expected, "unexpected manifest change")
        source[MANIFEST] = manifest_raw
        changed = {group: sorted(name for name, raw in files.items() if raw != parents[group][name])
                   for group, files in candidate.items()}
        require(changed == {"source82": sorted([RUNTIME, UNIT, MANIFEST]), "canonical_client14": [], "client14": []},
                "unexpected source/client change")
        destination = output / "candidate"
        groups = {}
        for group, files in candidate.items():
            groups[group] = {}
            for name, raw in sorted(files.items()):
                groups[group][name] = create(destination / FOLDERS[group] / rel(name), raw)
        def new_bind(path, expected_sha):
            relative_path = path.relative_to(destination / "source82")
            raw = path.read_bytes()
            require(raw == source[relative_path.as_posix()] and sha(raw) == expected_sha, "candidate source checker identity")
            return raw
        _, new_units, new_summary = builder.check_sources(
            manifest, destination / "source82/tools/current_runtime/source", new_bind)
        require(len(new_units) == 64 and
                (new_summary["functions"], new_summary["blocks"], new_summary["instructions"],
                 new_summary["complete_core_bodies_matched"]) == (4461, 44272, 211637, 4461),
                "complete new source population")
        for row, (entry, raw, _) in zip(rows, new_units):
            require(row["unit"] == entry["name"], "unit order changed")
            row["after"] = metrics(raw)
            require(row["before"]["signatures"] == row["after"]["signatures"] and
                    row["before"]["imports"] == row["after"]["imports"], "added declarations")
            if entry["name"] != "scan3920v1_27":
                require(row["before"] == row["after"], "unrelated unit changed")
        unit27 = next(row for row in rows if row["unit"] == "scan3920v1_27")
        require(unit27["after"]["signatures"] == 256 and
                unit27["after"]["instructions"] == unit27["before"]["instructions"] and
                unit27["after"]["blocks"] == unit27["before"]["blocks"] + 3, "unit27 fixed source constraints")
        require(sum(row["after"]["imported_call_occurrences"] for row in rows) == 26487, "all64 candidate imported calls")
        new_index = dict(index)
        new_index.update(groups)
        for key in list(new_index):
            if key.startswith("actual_") or "qualification" in key or key.endswith("_admission"):
                new_index[key] = None
        if "client_diagnostic_controls" in new_index:
            new_index["client_diagnostic_controls"] = None
        new_index.update(schema="r47.page-cursor-on-current110.index.v1",
                         parent_index=request["source_index"], functions=4461, blocks=44272,
                         instructions=211637, external_calls=26487,
                         external_calls_definition="all64 imported call occurrences, including both support units",
                         unit_count=64, limits=request["original_14_limits"], native=None, compiler=None,
                         actual_structure=True, actual_source=False, full_SOURCE_admission=None, full3043_qualification=None,
                         warning_scope="Source-only create-only page-cursor candidate. Cold/image/stack/machine/model/SOURCE/Owner/native evidence must bind this actual new index. No prior native qualification is transferred.")
        index_record = create(output / "STATIC_SOURCE_INDEX.json", json_bytes(new_index))
        custody = {"schema": "heptatorch.r47.page-cursor.complete110-custody.v1",
                   "parent_index": request["source_index"], "candidate_index": index_record,
                   "all_110_entries": [], "complete_64_unit_occurrences": rows,
                   "target_original": pin(before), "target_candidate": pin(after),
                   "full_runtime_inverse": True, "full_unit_inverse": True, "full_manifest_inverse": True,
                   "twelve_edit_inverse": True, "source_changed": changed,
                   "all_owner_and_entry_sources_unchanged": True,
                   "original_summary": old_summary, "candidate_summary": new_summary}
        for group, files in candidate.items():
            for name, raw in sorted(files.items()):
                custody["all_110_entries"].append({"group": group, "name": name,
                    "parent": index[group][name], "candidate": groups[group][name],
                    "byte_identical": raw == parents[group][name]})
        require(len(custody["all_110_entries"]) == 110, "all110 custody records")
        custody_record = create(output / "COMPLETE_SOURCE_CUSTODY.json", json_bytes(custody))
        for path, item in inputs.items():
            require(read_exact(path, item["record"]) == item["raw"], "parent/control bytes changed after preparation")
        for group, records in groups.items():
            for name, record in records.items():
                require(read_exact(record["path"], record) == candidate[group][name], "candidate bytes changed")
        report.update(status="PASS_SOURCE_PREPARATION_ONLY", elapsed_seconds=time.monotonic() - started,
                      source_index=index_record, complete_custody=custody_record,
                      original_summary=old_summary, candidate_summary=new_summary,
                      original_14_limits=request["original_14_limits"], unit27=unit27,
                      all110_files_read_and_copied=True, all64_units_fully_checked=True,
                      all4461_function_bodies_matched=True, source_changed=changed,
                      all_inputs_unchanged=True, all_candidate_files_exact=True,
                      inputs={path: pin(item["raw"]) for path, item in sorted(inputs.items())})
        save()
        print(json.dumps({"status": report["status"], "source_index": index_record,
                          "functions": 4461, "blocks": 44272, "instructions": 211637,
                          "compiled": False, "native_executed": False}))
        return 0
    except Exception as error:
        report.update(status="FAIL_SOURCE_PREPARATION", elapsed_seconds=time.monotonic() - started,
                      error_type=type(error).__name__, error=str(error))
        save()
        print(json.dumps({"status": report["status"], "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
