#!/usr/bin/env python3
"""Compose two exact native Parameter cast repairs into a complete pinned R53 assembly."""
import argparse
import copy
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tarfile
import time
import traceback
import types


HERE = Path(__file__).absolute().parent
REPOSITORY = HERE.parents[2]
UTILITY = "tools/current_runtime/half_parameter_r52_v1/SOURCE.py"
GUARD = "tools/current_runtime/alpha_block_capacity_source_r47_v1/original/"
USES = "tools/current_runtime/integrated_parameter_cast_r53_v1/original/OPERAND_BINDING.py"
HISTORY = "tests/integrated_typed_owner_r53_v1/evidence/historical-r52-parameter/"
TYPED_INDEX = "aed0d8bc1af023a3430fd26e67388806a6f5e1f9947d19b510020a3ace1f88a2"
NAMES = {"normalization_cast_dense_header_r46_v1", "normalization_cast_workspace_valid_r46_v1"}
STATUS = "PASS_INTEGRATED_PARAMETER_CAST_SOURCE_ONLY"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def module(name, path, raw):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def compressed(entry, path, value):
    raw = entry.encode(value)
    data = gzip.compress(raw, mtime=0)
    entry.write(path, data)
    need(gzip.decompress(entry.read(path)) == raw, "complete compressed proof readback")
    return {"compressed": pin(data), "uncompressed": pin(raw)}


def load_components():
    dependency_raw = (HERE / "DEPENDENCIES.json").read_bytes()
    dependencies = json.loads(dependency_raw)
    utility_raw = (REPOSITORY / UTILITY).read_bytes()
    need(pin(utility_raw) == dependencies["files"][UTILITY], "pinned complete source utilities")
    entry = module("_parameter_cast_source_utilities", REPOSITORY / UTILITY, utility_raw)
    bound = {REPOSITORY / name: entry.read(REPOSITORY / name) for name in dependencies["files"]}
    need(all(pin(raw) == dependencies["files"][path.relative_to(REPOSITORY).as_posix()]
             for path, raw in bound.items()), "all frozen original dependencies")
    need(bound[REPOSITORY / UTILITY] == utility_raw, "stable regular source utilities")
    bound[HERE / "DEPENDENCIES.json"] = dependency_raw
    bound[HERE / "apply.py"] = entry.read(HERE / "apply.py")
    bound[HERE / "BASE_INDEX.json"] = entry.read(HERE / "BASE_INDEX.json")
    need(pin(bound[HERE / "BASE_INDEX.json"]) == dependencies["base_index"]
         and dependencies["base_index"]["sha256"] == TYPED_INDEX, "fixed original typed source index")
    spec_raw = entry.read(HERE / "PATCH_SPEC.json")
    need(pin(spec_raw) == dependencies["patch"], "whole two-function recipe")
    bound[HERE / "PATCH_SPEC.json"] = spec_raw
    spec = entry.parse(spec_raw)
    need(spec["schema"] == "heptatorch.integrated-parameter-cast.patch.r53.v1"
         and {row["name"] for row in spec["functions"]} == NAMES and len(spec["functions"]) == 2,
         "exact complete Parameter cast function set")
    original = bound[REPOSITORY / HISTORY / "COMPLETE_RECORDS.tar.xz"]
    history_index = entry.parse(bound[REPOSITORY / HISTORY / "MANIFEST.json"])
    need(pin(original) == spec["historical_archive"] == history_index["archive"], "complete original historical archive")
    bodies = {}
    with tarfile.open(fileobj=io.BytesIO(original), mode="r:xz") as archive:
        for row in spec["functions"]:
            values = []
            for side in ("before", "after"):
                record = row[side]
                need(record["path"] == "functions/" + row["name"] + "." + side + ".hepta",
                     "exact relative complete function path")
                path = HERE / record["path"]
                raw = entry.read(path)
                need(pin(raw) == {key: record[key] for key in ("bytes", "sha256")}, "complete function identity")
                member = record["historical_member"]
                need(pin(raw) == history_index["files"][member]
                     and archive.extractfile(member).read() == raw, "exact published v3 function bytes")
                need(raw.startswith(("fn " + row["name"] + "(").encode()) and raw.endswith(b"\nend\n"),
                     "whole named HIA function")
                bound[path] = raw
                values.append(raw)
            bodies[row["name"]] = tuple(values)
    return entry, dependencies, dependency_raw, bound, spec, spec_raw, bodies


def replacements():
    """Return complete pinned preimages/postimages without assuming a physical owner."""
    entry, _, _, bound, spec, _, bodies = load_components()
    need(all(entry.read(path) == raw for path, raw in bound.items()), "stable whole function inputs")
    return spec, bodies


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--base-index", type=Path, default=HERE / "BASE_INDEX.json")
    parser.add_argument("--base-index-sha256", default=TYPED_INDEX)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info >= (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and not sys.flags.optimize, "use Python 3.12+ -I -S -B")
    entry, dependencies, dependency_raw, bound, spec, spec_raw, bodies = load_components()
    base, index_path, output = (entry.clean(p) for p in (args.base_assembly, args.base_index, args.output))
    need(base.is_dir() and not output.exists() and base != output and base not in output.parents
         and output not in base.parents and REPOSITORY not in output.parents, "fresh separate output")
    need(re.fullmatch("[0-9a-f]{64}", args.base_index_sha256), "explicit complete R53 input index SHA256")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.integrated-parameter-cast.source.r53.v1", "status": "PREPARING",
              "started_ns": time.time_ns(), "compiler_executed": False, "linker_executed": False,
              "native_executed": False, "actual_native": None, "actual_cold": None,
              "runtime_qualified": False, "historical_native_results_inherited": False,
              "full_pytorch_rewrite_complete": False}
    try:
        index_raw = entry.read(index_path)
        need(pin(index_raw)["sha256"] == args.base_index_sha256, "complete caller-selected R53 index")
        index = entry.parse(index_raw)
        need(index["schema"] == "heptatorch.integrated-compat.source110.r53.v1"
             and index["status"] == "PASS_INTEGRATED_SOURCE_ONLY" and index["actual_source"] is True
             and index["unit_count"] == 64 and index["limits"] == entry.LIMITS, "complete R53 source contract")
        bound[index_path] = index_raw
        before = entry.snapshot(base)
        entry.check_external_index(index_raw, before)
        builder = entry.load_builder(before[entry.BUILDER], base / entry.BUILDER)

        def reader(root, files):
            def read(path, expected=None):
                name = path.relative_to(root).as_posix()
                need(name in files, "fully indexed physical source input")
                raw = entry.read(path)
                need(raw == files[name] and (expected is None or pin(raw)["sha256"] == expected),
                     "complete source bytes and manifest identity")
                return raw
            return read

        manifest = entry.parse(before[entry.MANIFEST])
        runtime, old_units, old_summary = builder.check_sources(manifest, base / entry.PREFIX, reader(base, before))
        old = builder.parse_source(runtime)
        after = dict(before)
        owners = {}
        for name, (preimage, postimage) in bodies.items():
            need(old["definitions"][name] == preimage, "exact whole current Parameter function preimage")
            found = [entry.PREFIX + unit["path"] for unit, _, parsed in old_units if name in parsed["definitions"]]
            need(len(found) == 1, "one actual current physical owner for each function")
            owners[name] = found[0]
            for path in (entry.RUNTIME, found[0]):
                after[path] = entry.replace(after[path], preimage, postimage)
        final = builder.parse_source(after[entry.RUNTIME])
        need(final["signatures"] == old["signatures"]
             and set(final["definitions"]) == set(old["definitions"]), "all complete runtime ABIs preserved")
        changed = {name for name in old["definitions"] if old["definitions"][name] != final["definitions"][name]}
        need(changed == NAMES and all(final[key] == old[key] + value for key, value in spec["delta"].items()),
             "exact two-function change and original instruction/block deltas")
        edges = {name: {"added": sorted(final["calls"][name] - old["calls"][name]),
                        "removed": sorted(old["calls"][name] - final["calls"][name])}
                 for name in old["calls"] if final["calls"][name] != old["calls"][name]}
        need(edges == spec["call_edge_delta"], "all declared call-edge changes")
        additions = {}
        for owner in sorted(set(owners.values())):
            raw = after[owner]
            declared = {m.group(1).decode() for m in re.finditer(rb"^fn (\w+)\(", raw, re.M)}
            called = {m.group(1).decode() for m in re.finditer(rb'\{"function"\s*:\s*"([^"]+)"\}', raw)}
            declarations = b""
            for name in sorted(called - declared):
                header = final["definitions"][name].split(b"\n", 1)[0]
                declarations += re.sub(rb"entry\(\w+\)$", b"external()", header) + b"\n"
            if declarations:
                anchor = re.search(rb"^exports\([^\n]+\)\n", raw, re.M).group(0)
                after[owner] = entry.replace(raw, anchor, anchor + declarations)
                additions[owner] = declarations
        updated = copy.deepcopy(manifest)
        updated.pop("expected_native_sha256", None)
        updated["name"] = "integrated_parameter_cast_r53_v1"
        counts = {key: final[key] for key in ("functions", "blocks", "instructions")}
        updated["runtime"].update(sha256=pin(after[entry.RUNTIME])["sha256"], **counts)
        for unit in updated["units"]:
            name = entry.PREFIX + unit["path"]
            if name in owners.values():
                unit["sha256"] = pin(after[name])["sha256"]
                unit.pop("expected_object_sha256", None)
        after[entry.MANIFEST] = entry.encode(updated)
        inverse = dict(after)
        inverse[entry.MANIFEST] = before[entry.MANIFEST]
        for owner, declarations in additions.items():
            anchor = re.search(rb"^exports\([^\n]+\)\n", before[owner], re.M).group(0)
            inverse[owner] = entry.replace(inverse[owner], anchor + declarations, anchor)
        for name, (preimage, postimage) in reversed(list(bodies.items())):
            for path in (entry.RUNTIME, owners[name]):
                inverse[path] = entry.replace(inverse[path], postimage, preimage)
        need(inverse == before, "full 110-file inverse including physical imports and raw manifest")
        changed_files = sorted(name for name in before if before[name] != after[name])
        need(changed_files == sorted({entry.RUNTIME, entry.MANIFEST, *owners.values()}),
             "only exact physical HIA functions, required imports and manifest change")
        candidate = output / "candidate"
        for name, raw in after.items():
            entry.write(candidate / name, raw)
        checked_runtime, units, summary = builder.check_sources(updated, candidate / entry.PREFIX, reader(candidate, after))
        need(checked_runtime == after[entry.RUNTIME] and len(units) == 64, "all original source and import checks")
        guard = module("_parameter_cast_ssa", REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py",
                       bound[REPOSITORY / GUARD / "NATIVE_SSA_CAPACITY_GUARD.py"])
        unique = module("_parameter_cast_unique", REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py",
                        bound[REPOSITORY / GUARD / "SSA_DECLARATION_UNIQUENESS.py"])
        ssa = guard.verify(builder, checked_runtime, units, bound[REPOSITORY / GUARD / "SSA_CHECK.original.py"],
                           bound[REPOSITORY / GUARD / "SSA_PROFILE.json"])
        uniqueness = unique.scan(builder, checked_runtime, units)
        uses = module("_parameter_cast_operand_binding", REPOSITORY / USES, bound[REPOSITORY / USES])
        binding_controls = uses.controls()
        binding = uses.scan(builder, checked_runtime, units)
        need(binding["status"] == "PASS_COMPLETE_OPERAND_BINDING", "all block-local operands and CFG/call signatures")
        need(ssa["status"] == "PASS_ORIGINAL_NATIVE_SSA_CAPACITY"
             and uniqueness["status"] == "PASS_COMPLETE_DECLARATION_UNIQUENESS", "original SSA and declaration checks")
        binding_pin = compressed(entry, output / "OPERAND_BINDING.json.gz", binding)
        entry.write(output / "OPERAND_BINDING_CONTROLS.json", binding_controls)
        ssa_pin = compressed(entry, output / "SSA_CAPACITY.json.gz", ssa)
        unique_pin = compressed(entry, output / "SSA_UNIQUENESS.json.gz", uniqueness)
        function_proof = compressed(entry, output / "FUNCTION_PROOF.json.gz", {
            name: {"before": pin(raw), "after": pin(final["definitions"][name])}
            for name, raw in old["definitions"].items()})
        temporary = output / "source-check-temporary"
        temporary.mkdir()
        entry.tempfile.tempdir = str(temporary)
        process, checked, archive = entry.check_only(candidate, output)
        result = copy.deepcopy(index)
        result.update(files=entry.index(after), source=updated["runtime"], parent_index=pin(index_raw),
                      extension="integrated_parameter_cast_r53_v1", dependency_index=pin(dependency_raw),
                      actual_native=None, actual_cold=None, runtime_qualified=False, full_pytorch_rewrite_complete=False)
        entry.write(output / "SOURCE_INDEX.json", result)
        entry.write(output / "BEFORE_INDEX.json", {"files": entry.index(before), "source_index": pin(index_raw)})
        entry.write(output / "BASE_INDEX.original.json", index_raw)
        entry.write(output / "BASE_MANIFEST.json", before[entry.MANIFEST])
        need(entry.snapshot(base) == before and entry.snapshot(candidate) == after
             and all(entry.read(path) == raw for path, raw in bound.items()), "all source, client and recipe inputs unchanged")
        report.update(status=STATUS, assembly=str(candidate), parent_assembly=str(base), parent_index=pin(index_raw),
                      source_index=pin(entry.read(output / "SOURCE_INDEX.json")), implementation=pin(bound[HERE / "apply.py"]),
                      patch_spec=pin(spec_raw), dependency_index=pin(dependency_raw), limits=entry.LIMITS,
                      all110_exact_inverse=True, all110_files_rechecked=True, all64_original14_passed=True,
                      all_native_ssa_passed=True, all_declarations_unique=True, maximum_ssa_slot=ssa["maximum_highest_slot"],
                      all_operand_bindings_passed=True, complete_operand_proof=binding_pin,
                      changed_functions=sorted(changed), unchanged_functions=len(old["definitions"]) - len(changed),
                      physical_owners=owners, changed_files=changed_files, imported_declarations={k: v.decode() for k, v in additions.items()},
                      aggregate_abi_unchanged=True, call_edge_delta=edges, clients_changed=0, counts=counts,
                      source_check_process=process, complete_check_archive=archive["archive"], ssa_proof=ssa_pin,
                      uniqueness_proof=unique_pin, function_proof=function_proof, before_module_summary=old_summary,
                      after_module_summary=summary)
    except BaseException as error:
        report.update(status="FAIL_INTEGRATED_PARAMETER_CAST_SOURCE", error={"type": type(error).__name__,
                      "message": str(error), "traceback": traceback.format_exc()})
    report["finished_ns"] = time.time_ns()
    entry.write(output / "REPORT.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "assembly", "source_index", "physical_owners", "error")}, sort_keys=True))
    return 0 if report["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
